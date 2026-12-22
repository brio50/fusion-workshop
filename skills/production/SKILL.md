---
name: production
description: Production stage of fusion-workshop. Writes a parts list, a CSV file in shop/, measured from the saved design model, with each part's name, count and finished size plus hardware counts. Use when the user asks for the parts list.
---

# Production

Spec: `docs/workflow/production.md`. Read the `core` skill first; its rules apply to everything here. Command: `/fusion-workshop:production`. Input: a design model, saved. Output: a parts list in `shop/`. This stage reads the model and changes nothing in Fusion (use `readOnly: true`).

## Steps

1. **Find the design model** and check `doc.isSaved` is True. If not, ask the user to save in Fusion first: the list is read from the saved version. Never save for them. Report `doc.dataFile.versionNumber`.
2. **Run the check** from the `core` skill. If it fails, show the user what failed and write the parts list only if they say so. The list then holds one `check` row per failure (see below).
3. **Measure the parts from the model,** never from memory or from earlier messages, so the list always matches it.
4. **Round** each size to the `rounding` setting for the model's units (see `core`), and write it the shop way: inch sizes as fractions with a dash between the whole inches and the fraction (`3/4`, `1-1/2`, `17-1/2`, whole inches as `18`), never decimals; metric sizes as millimetres (`19`, or `18.5` with `fine`). Counts are exact.
5. **Write `shop/<model name>-parts.csv`** in the user's project folder, creating `shop/` if needed. Fusion runs MCP scripts with a working directory of `/`, so build the CSV text in the script, print it, and write the file with the Write tool, or pass an absolute path to the script. Don't overwrite a file without telling the user.
6. **Report** the file's path and its rows.

## What the file holds

- One header row, then one row per part or hardware item, in a stable order.
- Columns: `kind` (`part`, `hardware`, `check` or `source`), `name`, `count`, `thickness`, `width`, `length`, `units`. Hardware rows leave the sizes blank.
- A part is a component with bodies; its count is the number of its occurrences in the model. Left and right (mirrored) parts are separate rows. A repeated part is one row: "Leg", count 4.
- Finished size: thickness × width × length, the length along the grain. The grain is the direction the board was extruded: a board's sketch is its cross-section, thickness by width, extruded along its length (see `core`). Read the length from the extrusion that made the body, and the thickness and width from its profile, the smaller side being the thickness **[method not verified in Fusion]**. If a part has no extrusion you can read (the user modelled it another way), list it, tell the user, and ask which side runs with the grain; never guess from the longest side.
- Hardware counts: components whose names start with `Hardware:`, such as `Hardware: 1/4-20 insert`. The row's name is the text after the prefix.
- If the user chose to write the list despite a failing check: one row per failure, `kind` `check`, with what failed in `name`, placed straight after the header so it is seen first.
- Last, one row with `kind` `source`, the Fusion version the list was made from in `name` (`adsk.core.Application.get().version`, **[API docs, not verified in this session]**), and the model's version number in `count`, so the list can be traced (R17).

## Not yet

A cut list, drawings and assembly steps are not in the first release. If asked, say so.
