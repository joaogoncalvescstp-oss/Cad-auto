# 🛰️ Draft From Aerial

Select an area on the aerial map and CAD Auto drafts the linework inside it
(curbs, buildings, centerlines, walks, rails, fences and more) onto the **City
of Saint Paul CAD layers**, then shows it in the CAD view and exports a DXF.

## Steps

1. **🛰 Aerial**: pan/zoom to the site.
2. **▭** (left tools), then drag a box on the map. **⛶** uses the whole visible map
   instead. Press `Esc` to cancel.
3. In the side panel, tick the [layers](#city-of-saint-paul-layers) to draft.
   Click a row to choose where it comes from and which city code it goes on:
   - **Auto-trace from aerial image** (curbs, sidewalk edges,
     driveways, alleys, parking lots and private walks): CAD Auto reads
     the aerial photo itself and traces the lines. See below.
   - **Ramsey County GIS**: the county's own street centerlines, building
     footprints, canopies and railroads. Falls back to OpenStreetMap outside the
     county or when the server doesn't answer.
   - **OpenStreetMap**: works out of the box. Buildings and streets are well
     covered; the rest only where somebody mapped it. The log lists the rows
     that had nothing.
   - **ArcGIS layer URL**: paste a GIS layer URL, e.g.
     `https://…/arcgis/rest/services/<Service>/MapServer/3`. This is the way to
     use a city or other agency layer. The URL is remembered.
4. Choose the output **Coordinates**:
   - **Ramsey County (US ft)**: the same county coordinates as FBK Checker
     and the survey data.
   - **Local (ft)**: the SW corner of the box is 0,0 (the panel shows its
     Ramsey coordinates).
5. **✏ Draft CAD lines**: the lines appear on the aerial in high-contrast colors
   and in **📐 CAD** in the city's own layer colors and linetypes.
6. **↓ Export DXF**: an R12 DXF with one polyline per line on its city layer,
   plus `AREA` (yellow box, not a city layer; delete it when done).

## City of Saint Paul layers

Codes, layer names, colors and linetypes come from the city's December 2026
code kit (`StPaul_Civil3D_CodeList_2026.xlsx`), the same list as FBK Checker.

| Row | Code | CAD layer | Default source |
|-----|------|-----------|----------------|
| Curb | RBCB | `V-ROAD-CURB-BOC` | auto-trace |
| Sidewalk edges | RWLK | `V-SWLK` | auto-trace, both edges |
| Driveway edges | RDRA | `V-DRIV-ASPH` | auto-trace |
| Alley edges | RBIT | `V-ROAD-ASPH-EDGE` | auto-trace |
| Parking lots, paved areas | RBIT | `V-ROAD-ASPH-EDGE` | auto-trace |
| Private walks, steps, patios | RWLK | `V-SWLK` | auto-trace |
| Road centerline | RBCL | `V-ROAD-CNTR` | Ramsey County GIS |
| Sidewalk centerline (off by default) | RWCL | `V-ROAD-EGSW` | OpenStreetMap |
| Buildings | BLD | `V-BLDG-OTLN` | Ramsey County GIS |
| Canopies (roof, carport) | BCAN | `V-BLDG-OVHD` | Ramsey County GIS |
| Railroad rails | RR | `V-RAIL-TRAK` | Ramsey County GIS track centerline, offset to both rails |
| Fences | TFNC | `V-SITE-FENC-LINE` | OpenStreetMap |
| Walls | TTW | `V-WALL-TOP` | OpenStreetMap |
| Guard rail | RGR | `V-ROAD-GRAL` | OpenStreetMap |
| Hedges | THDG | `V-VEGE-HDGE` | OpenStreetMap |
| Tree rows | TRL | `V-VEGE-TREE` | OpenStreetMap |
| Water edge | TWE | `V-WATR-EDGE` | OpenStreetMap |
| Overhead electric | UOHE | `V-UTIL-ELEC-OVHD` | OpenStreetMap |

- **City code and layer** in a row moves it to any of the city's line codes, for
  example the curb to `RCFL` (`V-ROAD-CURB-FL`).
- **＋ Add GIS layer** adds a row for any other line code from an ArcGIS layer
  URL, such as water main or storm sewer.
- The row setup is remembered in this browser.
- The city's text and shape linetypes (fence, tree line, hedge, utilities) need
  the template's own files, so the DXF gives those layers `CONTINUOUS`. Insert the
  DXF into a drawing made from the city template and the template's layer
  settings apply.
- To update the list, regenerate `SP_LINES` in `index.html` from the new kit.

## Auto-trace from aerial image

How the curbs and sidewalks are found:

1. It downloads the aerial for the box (0.5 ft/px; coarser for boxes
   over about 1,000 ft) from the first [aerial source](#aerial-sources) whose pixels the
   browser may read. The Ramsey County server doesn't allow that, so without a
   Nearmap key tracing normally uses Esri, even when the map shows the county
   photo. The log names the source that was used.
2. It takes the street centerlines from Ramsey County GIS (OpenStreetMap outside
   the county) and follows each street between two intersections.
3. Along each street, every 2 ft, it fits a cross-section: street, curb,
   boulevard, sidewalk, yard. Grass and soil are told from pavement by tint, which
   still works in tree shade.
4. It drafts the curb as a straight line (or the street's curve) through all the
   cross-sections, so parked cars, trees and driveways don't bend it. A long,
   clear departure such as a bump-out or turn lane is kept.
5. The sidewalk is the light band beyond the curb. Both edges are drawn at the
   width measured in the photo. Streets without a sidewalk get none.
6. At intersections the two curbs are joined with a corner arc fitted to the
   photo.
7. A [surface model](../models/README.md) reads the photo and marks street, other
   pavement, buildings, trees and grass. It places the corner arcs, throws out
   curbs and sidewalks that lie on grass or woods, and finds the remaining pavement.
8. **Alleys** are found as straight strips along or square to the nearby streets.
   Both edges are fitted and drawn unbroken past garage slabs and trees, up to the
   street or the next alley, with the mouths left open. Curved lanes are outlined
   instead.
9. **Parking lots** (paved areas over about 28 ft wide) are drafted as one outline
   each, left open where they meet a street, alley, sidewalk, driveway or building.
   Ramsey County building footprints keep flat roofs from being read as pavement.
   Bites from tree crowns are filled, so an edge under trees is an estimate.
10. What is left is outlined as driveways and private walks, straightened and
    squared to the street. Edges hidden by trees or too ragged to trust are left
    out, so these have gaps.

The surface model is a 50 MB download, normally once per browser. It uses the
graphics card when the browser allows it, otherwise the processor, where a
660 ft box takes about 20 seconds or more and a bigger one up to four times that.
If it can't load, curbs, sidewalks and driveway aprons are still traced from color,
and the log says so.

Settings:

- **Pavement tolerance** (0.5–2): raise it if the curb line cuts into
  the street; lower it if it lands out in the boulevard.
- **Max curb offset from centerline**: 45 ft by default. Raise it for wide
  arterials, lower it to stop the trace leaking into lots.
- **Use the surface model**: untick for a faster trace of curbs, sidewalks and
  driveway aprons only.
- **Show detected pavement**: tints everything read as pavement.

It produces a draft, not survey-grade linework. Review it against the aerial.
Check these by hand:

- **Downtown**: where buildings and their shadows hide the curb, the street is
  skipped and the log says how many.
- **Alley and lot edges under trees**: carried through as an estimate.
- **Park roads and frontage roads**: often incomplete, and their curbs can be wrong.
- **Lots along busy streets or cut up by islands**: an edge may be missing or cut a corner.
- **Sports fields, pools and tracks**: may get stray pavement lines.
- **Corner arcs**, and streets paved right up to the buildings.
- **Driveways**: some are missed, mostly shaded ones or those under trees.

## Aerial sources

The same source system as FBK Checker. In **3 · Output**, the 🛰 button under
**Aerial** shows the source in use; click it to change the order:

| Setting | Tried in this order |
|---------|---------------------|
| Auto (default) | Nearmap (when a key is set) → Ramsey County 2024 → Esri → USGS NAIP |
| Nearmap only | Nearmap |
| Ramsey County 2024 | Ramsey County → Esri → USGS NAIP |
| Esri World Imagery | Esri → USGS NAIP |

- A source that doesn't load falls through to the next one. The county is
  skipped outside its coverage.
- **Nearmap**: paste the API key, or the whole
  `https://api.nearmap.com/wms/v1/latest/apikey/<APIKEY>` URL, and pick a layer.
  The key is kept in this browser only, separately from FBK Checker, so paste it
  here once too. If a layer is refused, reopen the dialog and use the link to
  check which layer names the key allows.
- Curb auto-trace follows the same order.

## Details

- Lines are clipped to the box. Buildings and canopies that touch the box are
  kept whole.
- ArcGIS layers are queried with JSONP (`callback=`), so the server does not
  need CORS. Results are paged when the server sets `exceededTransferLimit`.
- The coordinate transform is FBK Checker's calibrated Ramsey County Lambert
  Conformal Conic. It's only meaningful for sites in or near Ramsey County.
