---
name: production
description: Production phase of fusion-workshop. Writes a parts list, a CSV file in the project's production/ folder, measured from the saved design model, with each part's name, count and finished size plus hardware counts. Use when the user asks for the parts list.
---

# Production

Spec: `docs/user-guide/workflow/production.md`. Read the `core` skill first; its rules apply to everything here. Command: `/fusion-workshop:production`. Input: a design model, saved. Output: a parts list in `production/`. This phase reads the model and changes nothing in Fusion (use `readOnly: true`).

## Steps

1. **Find the design model** and check `doc.isSaved` is True. If not, ask the user to save in Fusion first: the list is read from the saved version. Never save for them. Report `doc.dataFile.versionNumber`.
2. **Run the check** from the `core` skill. If it fails, show the user what failed and write the parts list only if they say so. The list then holds one `check` row per failure (see below).
3. **Measure the parts from the model,** never from memory or from earlier messages, so the list always matches it.
4. **Round** each size to the `rounding` setting for the model's units (see `core`), and write it the shop way: inch sizes as fractions with a dash between the whole inches and the fraction (`3/4`, `1-1/2`, `17-1/2`, whole inches as `18`), never decimals; metric sizes as millimetres (`20`, or `19.5` with `fine`). Sizes round up, never down (see `core`). Counts are exact.
5. **Write `production/<model name>-parts.csv`** in the user's project folder, creating `production/` if needed. The model name is `doc.dataFile.name`, the saved file's name **[API docs]**. Fusion runs MCP scripts with a working directory of `/`, so build the CSV text in the script, print it, and write the file with the Write tool, or pass an absolute path to the script. Don't overwrite a file without telling the user.
6. **Report** the file's path and its rows.

## What the file holds

- One header row, then one row per part or hardware item, in a stable order.
- Columns: `kind` (`part`, `hardware`, `check` or `source`), `name`, `count`, `thickness`, `width`, `length`, `units`. Hardware rows leave the sizes blank.
- A part is a component with bodies; its count is the number of its occurrences in the model. Left and right parts are separate components, so separate rows. A repeated part is one row: "Leg", count 4.
- Finished size: thickness × width × length, the length along the grain. The grain is the direction the board was extruded: a board's sketch is its cross-section, thickness by width, extruded along its length (see `core`). Read the length from the extrusion that made the body, and the thickness and width from its profile, the smaller side being the thickness; see [Measuring a board](#measuring-a-board). If a part has no extrusion you can read (the user modelled it another way), list it, tell the user, and ask which side runs with the grain; never guess from the longest side. Until then its sizes and `units` stay blank.
- Hardware counts: components whose names start with `Hardware:`, such as `Hardware: 1/4-20 insert`. The row's name is the text after the prefix.
- Components whose names start with `Reference:` are left out, with everything inside them.
- If the user chose to write the list despite a failing check: one row per failure, `kind` `check`, with what failed in `name`, placed straight after the header so it is seen first.
- Last, one row with `kind` `source`, the Fusion version the list was made from in `name` (`adsk.core.Application.get().version` **[API docs]**, which returned `2707.1.38` **[observed 2026-12-22]**), and the model's version number in `count`, so the list can be traced (R-17).
- The reference code is `parts_list()`, `shop_size()` and `csv_text()` in `tests/fusion/common.py`. `test_parts_build.py` and `test_parts_check.py` check it against hand-worked rows, in inches and millimetres, `coarse`, `standard` and `fine`: parts, a subassembly, a part with no extrusion, hardware, a nested reference shape, the `check` and `source` rows, and centimetres refused. All 8 cases passed in Fusion 2707.1.38 **[observed 2026-12-23]**.

## Measuring a board

Tested in Fusion 2707.1.38 by the repo's `tests/fusion/test_grain_*.py`; all 10 cases passed on 2026-12-22 **[observed 2026-12-22]**. The calls are in the API docs **[API docs]**, and the reference code is `measure_board()` in `tests/fusion/common.py`.

1. **Find the extrusion that made the body:** the `comp.features.extrudeFeatures` entry whose `operation` is `NewBodyFeatureOperation` and whose `bodies` holds the body. Later chamfers (the user's own) and cuts don't change which one it is.
2. **The grain** is the normal of the extrusion's first start face: `adsk.core.Plane.cast(f.startFaces.item(0).geometry).normal`. Start faces lie on the sketch plane; for a symmetric extrusion they are the faces on the plane's positive side **[API docs]**. A two-sided extrusion had start faces too. If `startFaces` is None, or no extrusion made the body, there is no extrusion you can read.
3. **Measure the body** with `app.measureManager.getOrientedBoundingBox(body, grain, edge)`, where `edge` is the direction of the longest straight edge of that start face. A round profile has no straight edge; any direction across the grain will do there, such as `grain.crossProduct(x_axis)`. The box's `length` is the length; the smaller of `width` and `height` is the thickness, the larger the width. The sizes are in centimetres.

Results:

| Board | Modelled as | Read as (T × W × L) |
|---|---|---|
| Rail | 3/4 × 3-1/2 profile, extruded 30 | 3/4 × 3-1/2 × 30 |
| Drawer front | 3/4 × 6 profile, symmetric 18 | 3/4 × 6 × 18 |
| Short, wide board | 3/4 × 10 profile, extruded 6 | 3/4 × 10 × 6 |
| Profile turned 30° in its sketch | 3/4 × 4 profile, extruded 12 | 3/4 × 4 × 12 |
| Two-sided extrusion | 3/4 × 2 profile, 4 one way and 6 the other | 3/4 × 2 × 10 |
| Rail after a 1/8" chamfer on every edge | as the rail | 3/4 × 3-1/2 × 30 |
| Shelf with a dado cut across it | 3/4 × 10 profile, extruded 30 | 3/4 × 10 × 30 |
| Dowel | 1" circle, extruded 36 | 1 × 1 × 36 |
| Turned knob | revolved | no extrusion: ask |

The short, wide board is why the longest side can't stand in for the grain: it reads 6 long and 10 wide.

**A board sketched on its face** (a 12 × 20 panel sketch extruded 3/4) reads 12 × 20 × 3/4: the length is the extrusion, as the docs say, even then.

## Not yet

A cut list, drawings and assembly steps are not in the first release. If asked, say so.
