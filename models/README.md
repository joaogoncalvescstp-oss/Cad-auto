# Surface model

`surface.onnx` tells CAD Auto what each part of an aerial photo is: street, other
pavement, building, tree or grass. It runs in the browser; the photo isn't sent
anywhere for it.

- **Model**: SegFormer fine-tuned on OpenEarthMap, by `odil111`, MIT license:
  <https://huggingface.co/odil111/segformer-fine-tuned-on-openearthmap>.
  Converted to ONNX with 16-bit weights by `tools/build_surface_model.py`.
- **Training data**: [OpenEarthMap](https://zenodo.org/records/7223446). Its images
  come from several sources, each with its own license.
  Check with the city before relying on the model for official work.
- **Runtime**: [ONNX Runtime Web](https://github.com/microsoft/onnxruntime) 1.31.1
  (MIT), loaded from unpkg the first time a trace runs.
