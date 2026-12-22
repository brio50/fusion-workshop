---
name: core
description: Rules for any work in Autodesk Fusion through Autodesk's Fusion MCP Server (the autodesk-fusion server). Covers document safety, connection checks, how a fusion-workshop design is organised (key sizes as user parameters, fully constrained sketches, one component per part, joints and patterns), script conventions, checks, and Fusion API facts and pitfalls. Read it before any Fusion work and before following any other fusion-workshop skill.
---

# Working in Fusion

The user-facing spec is the plugin's `docs/` (rendered at the plugin's homepage). Where this skill and the docs disagree, the docs win; say so and fix this skill.

Every fact carries its source:
- **[API docs]:** Autodesk's Fusion API documentation, read through the server's `apiDocumentation` query.
- **[tools]:** the server's own tool descriptions.
- **[Autodesk Help]:** Autodesk's help pages.
- **[observed]:** seen in Fusion 2707.1.38 on the date given, and not documented. Re-check after a Fusion update.

## Ground rules

### The user controls documents and spending
- Never save a document unless the user asks.
- Never close one with unsaved changes without the user's explicit OK.
- Never open a document unless the user asks.
- Never use `purchase` or `editImage`: `editImage` spends the user's monthly AI allowance **[tools]**.

### Report only what was checked
- Read the whole script output.
- Look at screenshots before describing a result.
- Say plainly what wasn't run or checked.
- Never catch an exception to hide it.

## Connecting

### The server
- The plugin's `.mcp.json` declares `autodesk-fusion` at `${FUSION_MCP_URL:-http://127.0.0.1:27182/mcp}`.
- The default is Fusion's own address **[Autodesk Help]**.
- A project that needs another address sets `FUSION_MCP_URL` in the `env` block of its `.claude/settings.json`. Not yet tested: an earlier Claude Code (2026-12-19) ignored that block for `.mcp.json`.

### When a call fails to connect
Ask the user to check three things:
1. Fusion is open.
2. Preferences → General → API → "Fusion MCP Server" is on.
3. A document is open.

### Settings every changing script checks first
- **Z up:** `app.preferences.generalPreferences.defaultModelingOrientation == adsk.core.DefaultModelingOrientations.ZUpModelingOrientation`. If not, stop with the menu path **[observed 2026-12-19]**.
- **No command dialog open:** a script that changes the design fails while one is open **[tools]**. Check with `fusion_mcp_read` `activeCommand`.

## The MCP tools

The tool list can change between Fusion versions. If a call is rejected, read the current tool descriptions before retrying.

### `fusion_mcp_execute`
- **`script`:**
  - Python by default. It needs `def run(_context: str):`, and `print()` output comes back **[tools]**.
  - Output is capped at 1 MiB. On failure, text printed before the error still returns, with `success: false` **[tools]**.
  - Use `readOnly: true` for every inspection. It's enforced, it works while a dialog is open, and it forbids `executeTextCommand` **[tools]**.
- **`document`:**
  - `open` needs a `fileId` from `fusion_mcp_read` `document`/`search`.
  - `close` closes the active document. With unsaved changes it needs `userConfirmedCloseWithoutSave` or `userConfirmedSaveAndClose`, chosen by the user.
  - `save` saves the active document **[tools]**.
- **Never without the user asking:** `purchase`, `editImage`.

### `fusion_mcp_read`
- **`screenshot`:** takes `direction`, `width`, `height` and `transparentBackground` **[tools]**. Any direction other than `current` moves the user's camera.
- **`apiDocumentation`:**
  - `searchPattern` is a regex; `apiCategory` and `filter` narrow it **[tools]**.
  - Broad searches return only a few matches, so anchor the pattern and set `filter` **[observed 2026-12-19]**.
- **`document`:**
  - `open` **lists** the open documents and opens nothing **[tools]**. Each entry has `name`, `isActive`, `isModified`, `isSaved`, and for saved documents an `id` **[observed]**.
  - `search` finds cloud files; `recent` lists recent ones **[tools]**.
- **Others:** `activeCommand`, `projects`, `licensing` **[tools]**.

### Output quirk
Lines that began or ended with a quote came back mangled **[observed 2026-12-19]**. Print plain `key=value | key=value` lines.

## How a design is organised

Spec: `docs/modeling/`. This section is how to do it through the API.

### Fusion is the source of truth
- The live sizes are Fusion's user parameters.
- `params.toml` records them (pull) and can send them (push). It never silently wins.
- A project design is changed feature by feature, never wiped and rebuilt: the user's own edits must survive. Before replacing a feature the user may have edited, show the user the change and ask.

### Markers
- **Project:** a document attribute, group `fusion-workshop`, name `project`. Only that document is the project.
- **Prototype:** the same group with name `prototype`, for unsaved variants.
- Work with `doc.attributes.add(group, name, value)` and `itemByName(group, name)` **[API docs]**. The marker survives save, close, reopen and rename **[observed 2026-12-19]**.
- If more than one open document has the project marker, stop and ask.
- Read a design from its document, not from `app.activeProduct`: `adsk.fusion.Design.cast(doc.products.itemByProductType('DesignProductType'))` **[API docs]**.

### The design
- Parametric, with Hybrid intent: `design.designType = ParametricDesignType`, then `design.designIntent = DesignIntentTypes.HybridDesignIntentType` **[API docs]**. New documents were already Hybrid **[observed 2026-12-20]**; set it anyway.
- Hybrid holds components and modeling in one design; Part can't hold components, and Assembly can't model **[API docs: Programming for Design Intent]**.

### Key sizes (drivers)
- A handful, at most 8 until the docs settle the limit.
- Add each with `design.userParameters.add(name, ValueInput.createByString(expr), units, comment)`. Put the source in the comment **[API docs]**. A count is unitless: `units=''`.
- Every other size is an expression of the drivers, set on the dimension or feature input, or a plain fixed value.

### Sketches: always fully constrained
The recipe below was tested on 2026-12-20 **[observed]**. `Sketch.isFullyConstrained` must be True after every sketch.
1. **Anchor:** project the component's origin with `sk.project(comp.originConstructionPoint).item(0)`. Off-origin geometry hangs from a construction line drawn from that point, with an H/V constraint and a driver-expression length.
2. **Lines, not helpers:** draw with `sketchLines.addByTwoPoints`, chaining end points. `addTwoPointRectangle` adds no constraints **[observed 2026-12-20]**.
3. **Constraints before dimensions:** make each line horizontal or vertical by its direction in sketch space. Centre a rectangle by `addMidPoint(centre, diagonal)` on a construction diagonal.
4. **Dimensions are expressions:** `addDistanceDimension(p1, p2, AlignedDimensionOrientation, textPoint)`, then `dim.parameter.expression = 'width - 2 * inset'`.
5. Convert model points with `sk.modelToSketchSpace` before drawing.

```python
P = adsk.core.Point3D.create

def hv(sk, line):
    a, b = line.startSketchPoint.geometry, line.endSketchPoint.geometry
    gc = sk.geometricConstraints
    return gc.addHorizontal(line) if abs(b.x - a.x) > abs(b.y - a.y) else gc.addVertical(line)

def dim(sk, line, expr):
    a, b = line.startSketchPoint, line.endSketchPoint
    text = P((a.geometry.x + b.geometry.x) / 2 + 1, (a.geometry.y + b.geometry.y) / 2 + 1, 0)
    d = sk.sketchDimensions.addDistanceDimension(
        a, b, adsk.fusion.DimensionOrientations.AlignedDimensionOrientation, text)
    d.parameter.expression = expr
    return d
```

A board's sketch is its cross-section (thickness × width), extruded along its length, which is the grain. Use `setSymmetricExtent(ValueInput, True)` or `setDistanceExtent(False, ValueInput)` with driver expressions **[API docs]**.

### Parts and placement
- **One component per part:** `root.occurrences.addNewComponent(Matrix3D.create())`, name it, then model inside it.
- **Copies by joints:** `addExistingComponent(comp, Matrix3D.create())`, then a rigid joint from the part's origin to a layout point:
  ```python
  occ.isGroundToParent = False          # joints fail while grounded [observed 2026-12-20]
  g1 = adsk.fusion.JointGeometry.createByPoint(comp.originConstructionPoint.createForAssemblyContext(occ))
  g2 = adsk.fusion.JointGeometry.createByPoint(layout_corner_sketch_point)
  ji = root.joints.createInput(g1, g2); ji.setAsRigidJointMotion(); root.joints.add(ji)
  ```
- **Rows by pattern:** `rectangularPatternFeatures.createInput(ObjectCollection_of_occurrences, axis, ValueInput('count_driver'), ValueInput('spacing_expr'), SpacingPatternDistanceType)`. **Always set `pi.quantityTwo = ValueInput.createByString('1')`.** It defaults to the first quantity and stacks duplicates **[observed 2026-12-20]**.
- **Mirrors only for handed parts:** mirroring an occurrence creates a new component, such as `Rail(Mirror)` **[observed 2026-12-20]**.
- **Never place by transform:** a copy positioned with `transform2` didn't hold its position **[observed 2026-12-20]**.

### Edges by rule
- Pick chamfer and fillet edges by a named rule relative to the part. For example, `top_long` means the edges of the top face that run along the grain. The rule picked the same edges after size changes **[observed 2026-12-20]**.
- Chamfer: `chamferFeatures.createInput2()`, then `chamferEdgeSets.addEqualDistanceChamferEdgeSet(edges, ValueInput, isTangentChain)`.
- Fillet: `fi.edgeSetInputs.addConstantRadiusEdgeSet(edges, radius, isTangentChain)`. The older `FilletFeatureInput.addConstantRadiusEdgeSet` is retired **[API docs]**.

### Timeline order
Steps go in this order, each named for what it does ("Stretcher pattern", not "Pattern17"):
1. drivers;
2. layout sketch (construction only, centred on the origin);
3. parts;
4. copies, patterns and mirrors;
5. joinery;
6. edges;
7. hardware.

## Writing scripts

### Rules
- No dialogs: `ui.messageBox` blocks the MCP call. Print a compact report.
- Print the report first, then raise if a check failed. Let exceptions propagate.
- The API works in centimetres **[API docs]**. Convert at the boundary, or pass expressions with units ("3/4 in").
- Standard library only: the code runs in Fusion's bundled Python, which reads TOML with `tomllib` **[observed 2026-12-20]**.
- No fallbacks for other Fusion versions. Look a call up with `apiDocumentation` rather than wrapping it in `try`.
- Fusion runs MCP scripts from a string, with no `__file__` and a working directory of `/` **[observed 2026-12-19]**. Pass paths in explicitly.

## Checking a design

### After every change
- **Timeline health:** report every item whose `healthState` isn't `HealthyFeatureHealthState`, with its `errorOrWarningMessage` **[tools]**.
- **Constraints:** report every sketch in every component that isn't fully constrained.
- **Fit:** the root bounding box must sit inside the envelope.
- **Bill of materials:** count bodies by component, and again by shape (sorted bounding-box sizes and volume). Report any disagreement. Volume matched exact values to 5e-14 relative **[observed 2026-12-19]**.
- **Screenshots:** take them from the directions that show the change, and look at them.

### Document state
- Report `doc.isSaved`, `doc.isModified` and `doc.dataFile.versionNumber`. `dataFile` is None until the first save **[observed]**.
- With every document closed, Fusion opens an empty Untitled one; leave it **[observed 2026-12-19]**.
