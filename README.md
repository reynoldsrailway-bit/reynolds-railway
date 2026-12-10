# Reynolds Railway

Streetcar corridor study for Winston-Salem, NC (Wake Forest University Engineering capstone, EGR 314, Fall 2026).

This repository holds Appendix B of Design Report 2: the ArcGIS Pro notebook code and the reference map package used for the corridor constraint analysis.

## Appendix B: ArcGIS Notebook Code and Reference File

| File | What it does |
|---|---|
| `appendix-b/code/01_intersecting_flood.py` | Flags each `network_lines` segment that intersects a FEMA flood hazard line (`FloodZone_AE` = 1 or 0). |
| `appendix-b/code/02_proximity_historic.py` | Flags each segment within 500 ft of a historic resource in `Historical Layers Negative` (`Hist_Negative` = 1 or 0). |
| `appendix-b/code/03_scaling_tdi.py` | Joins the statewide Transportation Disadvantage Index to each segment and rescales it to a 0 to 1 score (`TDI_Norm`). |
| `appendix-b/reference-file/AppendixBReferenceFile.mpkx` | ArcGIS Pro map package with the street and rail network (`ws_railstreets.gdb`), the flood hazard lines, and links to the TDI and historic-resource feature services. |

## How to use

1. Open `AppendixBReferenceFile.mpkx` in ArcGIS Pro (double-click, or **Insert > Add Map** / drag it into a project).
2. Open a Python notebook in the same project with the map active.
3. Run the scripts in order. Each one adds a field to `network_lines` and writes values inside an edit session.

The scripts use `arcpy`, which ships with ArcGIS Pro.
