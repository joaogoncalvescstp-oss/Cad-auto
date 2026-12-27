#!/usr/bin/env python3
"""Build models/surface.onnx, the land-cover model the aerial trace runs in the browser.

Source (MIT): https://huggingface.co/odil111/segformer-fine-tuned-on-openearthmap
              segformer_sem_seg_2024-05-16--14-40-45/segformer_sem_seg_checkpoint_epoch35.pt
Needs: pip install torch "transformers==4.46.3" onnx numpy
Usage: python3 tools/build_surface_model.py checkpoint.pt models/surface.onnx

Input  x: 1x3x1000x1000 RGB 0..1.  Output y: 1x9x250x250 class scores
(0 none, 1 bare, 2 grass, 3 paved, 4 road, 5 tree, 6 water, 7 crops, 8 building).
"""
import os, sys, tempfile
import numpy as np, onnx, torch
from onnx import TensorProto as T, helper as oh, numpy_helper as nh
from transformers import SegformerConfig, SegformerForSemanticSegmentation


class Net(torch.nn.Module):
    """Same math, faster decoder: the 1x1 fuse layer is applied to each stage before upsampling."""

    def __init__(self, m):
        super().__init__()
        self.enc, d = m.segformer.encoder, m.decode_head
        W = d.linear_fuse.weight[:, :, 0, 0]
        self.lin = torch.nn.ModuleList()
        for i, c in enumerate(d.linear_c):          # stages are concatenated deepest first
            k = 3 - i
            w = W[:, k * 768:(k + 1) * 768]
            l = torch.nn.Linear(c.proj.in_features, 768)
            l.weight.data, l.bias.data = w @ c.proj.weight, w @ c.proj.bias
            self.lin.append(l)
        self.bn, self.cls = d.batch_norm, d.classifier

    def forward(self, x):
        t = None
        for h, l in zip(self.enc(x, output_hidden_states=True, return_dict=False)[1], self.lin):
            b, c, H, W = h.shape
            y = l(h.flatten(2).transpose(1, 2)).transpose(1, 2).reshape(b, 768, H, W)
            if H != 250:
                y = torch.nn.functional.interpolate(y, size=(250, 250), mode="bilinear", align_corners=False)
            t = y if t is None else t + y
        return self.cls(torch.relu(self.bn(t)))


def main(src, dst):
    sd = torch.load(src, weights_only=True, map_location="cpu")["model_state_dict"]
    m = SegformerForSemanticSegmentation(SegformerConfig(
        hidden_sizes=[64, 128, 320, 512], depths=[3, 4, 6, 3], num_attention_heads=[1, 2, 5, 8],
        decoder_hidden_size=768, num_labels=9))
    m.load_state_dict(sd)
    m.eval()
    net = Net(m).eval()
    x = torch.rand(1, 3, 1000, 1000)
    with torch.no_grad():
        print("max difference from the original:", float((net(x) - m(x).logits).abs().max()))
    with tempfile.TemporaryDirectory() as tmp:
        a = os.path.join(tmp, "a.onnx")
        torch.onnx.export(net, x, a, input_names=["x"], output_names=["y"], opset_version=17, dynamo=False)
        g = onnx.load(a)
    new, casts = [], []
    for t in g.graph.initializer:                   # weights are stored as 16-bit
        if t.data_type == T.FLOAT and np.prod(t.dims) > 2000:
            new.append(nh.from_array(nh.to_array(t).astype(np.float16), t.name + "_h"))
            casts.append(oh.make_node("Cast", [t.name + "_h"], [t.name], to=T.FLOAT))
        else:
            new.append(t)
    nodes = casts + list(g.graph.node)
    del g.graph.initializer[:], g.graph.node[:]
    g.graph.initializer.extend(new)
    g.graph.node.extend(nodes)
    onnx.checker.check_model(g)
    onnx.save(g, dst)
    print(dst, round(os.path.getsize(dst) / 1e6, 1), "MB")


if __name__ == "__main__":
    main(*sys.argv[1:3])
