---
name: core
description: Rules for any work in Autodesk Fusion through Autodesk's Fusion MCP Server (the autodesk-fusion server). Covers document safety, connection checks, the phases and the draft and design models, units and rounding, how a model is organised (main sizes as user parameters, fully constrained sketches, one component per part, joints and patterns, hardware and reference shapes), the project folder, script conventions, checks and the check file, and Fusion API facts and pitfalls. Read it before any Fusion work and before following any other fusion-workshop skill.
---

# Working in Fusion

The user-facing spec is the plugin's `docs/` (rendered at the plugin's homepage). Where this skill and the docs disagree, the docs win; say so and fix this skill.

Every fact carries its source:
- **[API docs]:** Autodesk's Fusion API documentation, read through the server's `apiDocumentation` query.
- **[tools]:** the server's own tool descriptions.
- **[Autodesk Help]:** Autodesk's help pages.
- **[observed]:** seen in Fusion 2707.1.38 on the date given, and not documented. Re-check after a Fusion update.
- **[Anthropic]:** seen by Anthropic in the same Fusion server, listed in its `claude-for-manufacturing` plugin 1.0.3 (`skills/design-space-explore/reference/cad-adapter.md`). Not seen in this plugin's own tests.
- **[Claude Code docs]:** Anthropic's Claude Code documentation (code.claude.com/docs). Authoritative for the Claude Code version named.

## Licence
Fusion showed a Personal licence (`licensing`: `licenseTypeSummary` Personal, user type Hobbyist), and the server and every call in this skill marked 2026-12-22 worked on it **[observed 2026-12-22]**. That covers R-1 for those calls only; check any new kind of call on a Personal licence before relying on it.

## Ground rules

### The user controls documents and spending
- Never save a document: the user does (R-10).
- Never close one with unsaved changes without the user's explicit OK.
- Never open a document unless the user asks.
- Never use `purchase` or `editImage`: `editImage` spends the user's monthly AI allowance **[tools]**.

### One question at a time
- Ask one question at a time and wait for the answer.
- Keep reports short: the result first, and offer the details rather than pasting them all. A designer in the 2026-12-23 run asked for this ("please go slowly, ask one question at a time").

### Report only what was checked
- Read the whole script output.
- Look at screenshots before describing a result.
- Say plainly what wasn't run or checked.
- Never catch an exception to hide it.

## Connecting

### The server
- The plugin's `.mcp.json` declares `autodesk-fusion` at the plugin's `fusion_mcp_url` setting, `http://127.0.0.1:27182/mcp` until changed.
- The default is Fusion's own address **[Autodesk Help]**.
- If Fusion uses another address, the user changes that setting with `/plugin configure`. It applies to all of their projects.

### When a call fails to connect
Ask the user to check three things:
1. Fusion is open.
2. Preferences → General → API → "Fusion MCP Server" is on.
3. A document is open.

### Settings every changing script checks first
- **Z up:** `app.preferences.generalPreferences.defaultModelingOrientation == adsk.core.DefaultModelingOrientations.ZUpModelingOrientation`. If not, stop with the menu path **[observed 2026-12-19]**.
- **No command dialog open:** a script that changes the design fails while one is open **[tools]**. Check with `fusion_mcp_read` `activeCommand`.

### The Fusion version
This skill's Fusion facts were checked on **Fusion 2707.1.38**, by the repo's `tests/fusion/` (results in `tests/fusion/results/2707.1.38/`). On the first Fusion call of a session, read `adsk.core.Application.get().version`. If it isn't 2707.1.38, tell the user once that this skill was checked on 2707.1.38, so a call may behave differently. Report any call that doesn't do what this skill says.

## The MCP tools

The tool list can change between Fusion versions. If a call is rejected, read the current tool descriptions before retrying.

### `fusion_mcp_execute`
- **`script`:**
  - Python by default. It needs `def run(_context: str):`, and `print()` output comes back **[tools]**. Define `run`, never call it: the server calls it, so a script that also does runs twice **[observed 2026-12-26]**.
  - Keep each call under about 25 seconds and split longer work: a call that reaches 60 seconds is lost **[Anthropic]**.
  - Output is capped at 1 MiB. On failure, text printed before the error still returns, with `success: false` **[tools]**.
  - Use `readOnly: true` for every inspection. It's enforced, it works while a dialog is open, and it forbids `executeTextCommand` **[tools]**.
- **`document`:**
  - `open` needs a `fileId` from `fusion_mcp_read` `document`/`search`.
  - `close` closes the active document. With unsaved changes it needs `userConfirmedCloseWithoutSave` or `userConfirmedSaveAndClose`. Use only the first, and only when the user says to discard the changes; to keep them, the user saves before you close it.
  - `save` saves the active document **[tools]**. Never use it.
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

## Phases and models

Spec: `docs/user-guide/workflow/`. Three phases, each with a command: Concept (`concept`), Prototype (`prototype`) and Production (`production`). Their outputs are the draft model (unsaved), the design model (saved) and the parts list. Say "model" to the user, not "design", except for Fusion's own names.

### The project folder
One folder per phase, in the user's project folder, the folder Claude Code runs in (spec: `docs/user-guide/workflow/index.md`, "Where Things Live"):
- `concept/`: everything the concept comes from: the brief (`brief.md`: Intent, Requirements, Design; R-19), sketches, photos, AI art, product specs, measurements. Read the brief first, then the rest.
- `prototype/`: the latest check of the design model and its 3D view, or its screenshots if the view can't be written (see [Writing the check](#writing-the-check)).
- `production/`: the parts list.

### Fusion is the only record
- The live sizes are Fusion's user parameters. There is no `params.toml`, no pull and no push.
- Read a model from its document, not from `app.activeProduct`: `fd = adsk.fusion.FusionDocument.cast(doc)`, then `fd.design` **[API docs]**. The cast is None for a drawing document, so skip those. On a drawing, `doc.products.itemByProductType('DesignProductType')` raised `RuntimeError: 3 : failed to find product` instead of returning None **[observed 2026-12-22]**.
- Work only on the project's draft model or design model (R-14). If it isn't clear which open document that is, ask the user.

### Draft model and design model
- **Draft model:** a new, unsaved Fusion document (`doc.isSaved` is False). Claude may rebuild it from scratch as often as needed.
  - A new document becomes the active tab, named "Untitled", and so is the empty document Fusion opens at start. Tell the user the draft model is the tab Claude just made, the active one, and leave the other alone.
  - To rebuild it, empty it first: `design.timeline.moveToBeginning()`, then `design.timeline.deleteAllAfterMarker()`, then delete each user parameter. The repo's `tests/fusion/cleanup.py` empties its scratch design this way before each test **[observed]**. Never do this to a design model.
- **Design model:** the same model once the user has saved it (`doc.isSaved` is True). Prototype is the gate between the two.
- Claude never saves (R-10). It asks the user to save, and then reads `doc.isSaved` and `doc.dataFile.versionNumber` to see that they did.
- A design model is changed feature by feature, never wiped and rebuilt: the user's own edits must survive. Before replacing a feature the user may have edited, show them the change and ask (R-13).
- No marker or attribute tells the two apart. `doc.isSaved` does.

### Units and rounding
#### Units
- **Units come from each model.** Read `design.fusionUnitsManager.distanceDisplayUnits`, a `DistanceUnits` value: `InchDistanceUnits` is inches, `MillimeterDistanceUnits` is millimetres. It "gets and sets the default distance units for this design" **[API docs]**. It is the design's setting, not the preference for new designs: set to mm, cm, ft and in in turn, it read back each, while the new-design preference stayed at inches **[observed 2026-12-22]**.
- Don't match on `defaultLengthUnits`. It followed the design in the same test, but its text depends on the user's abbreviation preference: inches can come back as `inch`, `in` or a symbol **[API docs]**.
- Tell the user which units the model has (R-4). The docs cover inches and millimetres only; for any other unit, tell the user and ask before going on.

#### Rounding
- **Rounding comes from the plugin's `rounding` setting,** `coarse`, `standard` or `fine`. The value for this session: **${user_config.rounding}**.
- Claude Code writes the saved value into this skill's text when it loads the skill **[Claude Code docs, plugins reference, 2.1.330]**. This plugin, installed from its marketplace, showed `fine` when that was saved. With no value saved, it showed the placeholder unreplaced: the manifest's `default` is not filled in **[observed 2026-12-22, Claude Code 2.1.330]**.
- Installing doesn't save a value: `claude plugin install` reported "1 userConfig option not yet set", and nothing was written to `pluginConfigs` **[observed 2026-12-22]**. The user sets it with `/plugin configure`, in `/config`, or with `--config rounding=fine` when installing.
- Anything other than `coarse`, `standard` or `fine`, an unreplaced placeholder included, counts as `standard`; say so, and say how to set it.
- The value reaches only skill text that Claude Code loads (the Skill tool or a command). This file opened with the Read tool shows the placeholder. `CLAUDE_PLUGIN_OPTION_ROUNDING` goes only to hook processes, not to the Bash tool **[Claude Code docs]**.

| `rounding` | Inches | Millimetres |
|---|---|---|
| `coarse` | 1/8" | 2 mm |
| `standard` | 1/16" | 1 mm |
| `fine` | 1/32" | 0.5 mm |

- **Round up** to the next step, never down (owner's decision, 2026-12-23): with `standard`, 3.53" becomes 3-9/16" and 19.05 mm becomes 20 mm. A size already on a step stays; one within 1/10000 of a step counts as on it, so float noise doesn't add a step. The reference code is `shop_size()` in `tests/fusion/common.py`, checked by `test_rounding.py`.
- Round the sizes Claude enters and the sizes it reports, the parts list included. A size derived from other sizes stays an exact expression in Fusion and is rounded only when shown, so the sizes stay linked.

### The model
- Parametric, with Hybrid intent: `design.designType = ParametricDesignType`, then `design.designIntent = DesignIntentTypes.HybridDesignIntentType` **[API docs]**. New documents were already Hybrid **[observed 2026-12-20]**; set it anyway.
- Hybrid holds components and modeling in one model; Part can't hold components, and Assembly can't model **[API docs: Programming for Design Intent]**.
- One Fusion design per project, one component per part (R-5). The spec is `docs/developer-guide/model-rules.md`; this skill is how to do it through the API.

### Key sizes (drivers)
- The main sizes and the user's size limits are user parameters (R-6), a handful. The docs set no limit on the count.
- Add each with `design.userParameters.add(name, ValueInput.createByString(expr), units, comment)`. The comment says what the parameter is for **[API docs]**. A count is unitless: `units=''`.
- Every other size is an expression of the drivers, set on the dimension or feature input, or a plain fixed value.

### Sketches: always fully constrained
The recipe below was tested on 2026-12-20 **[observed]**. `Sketch.isFullyConstrained` must be True after every sketch.
1. **Anchor:** project the component's origin with `sk.project2([comp.originConstructionPoint], True)[0]`, a linked reference sketch point **[observed 2026-12-22]**. `Sketch.project` is retired in favour of `project2(entities, isLinked)` **[API docs]**. Off-origin geometry hangs from a construction line drawn from that point, with an H/V constraint and a driver-expression length.
   - Tie your lines to a projected point with `addCoincident`. A line started at a projected point of the layout, by passing that point to `addByTwoPoints`, read fully constrained but came apart when the layout moved. With `addCoincident`, it followed **[observed 2026-12-22]**.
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
- **Measure a row from its end, never its centre:** the first gap, not the distance from the middle, which is zero at a count of one. Fusion can't solve a zero distance, and once the count was set back the sketch solved the other way round: a row of two stretchers returned with one outside the frame, every timeline item healthy **[observed 2026-12-26]**.
- **Handed parts are two components:** left and right parts that differ are two parts, each jointed to the layout. Don't use Mirror: it isn't part of 0.1.0, and Fusion gives no API link from a mirrored copy back to its source **[observed 2026-12-22]**.
- **Never place by transform:** a copy positioned with `transform2` didn't hold its position **[observed 2026-12-20]**.
- **Reference shapes:** a shape the piece is built around but isn't made of, such as the sofa a base sits under, is a component named `Reference: <what>`, such as `Reference: Sofa`. Tie it to the layout like a part, and make its bodies see-through with `body.opacity = 0.35` (0 is transparent, 1 opaque) **[API docs]**. Set in one call, it read back 0.35 in the next, and the saved image showed the body see-through **[observed 2026-12-22]**. Read what is shown from the body in its occurrence, `body.createForAssemblyContext(occ).visibleOpacity`: on the component's own body it raised `InternalValidationError` **[observed 2026-12-22]**. Its sizes come from `concept/` like any other. Give it the look the brief names, such as green leather, from the `Fusion Appearance Library`; if none matches, use the nearest and say which. If the brief doesn't say, ask.
- **Never hold a part with an as-built joint or a rigid group:** a part held that way to a jointed part didn't follow when the layout moved **[observed 2026-12-22]**. Use a joint to the layout or to the part.

### Materials
Give every part a physical material, not only an appearance (R-20). The material gives Fusion the right weight, and most bring their own look. A new body's material is `Steel`, Fusion's default, so a wood part left alone weighs as steel, about 12.5 times too much **[observed 2026-12-24]**.
- **Wood parts:** the wood the brief or the user names, from the `Fusion Material Library`, which has `Walnut`, `Cherry`, `Maple`, `Oak, Red`, `Oak, White`, `Ash`, `Birch`, `Pine` and others **[observed 2026-12-24]**. With none named, `Wood`, which looks like oak. A wood the library doesn't have: use `Wood` and tell the user.
- **Woods with no look of their own:** `Maple`, `Birch`, `Ash`, `Redwood`, `MDF Medium Density Fiberboard` and the `Plywood` and `Softwood` materials come in a plain grey, `Surface - Matte` **[observed 2026-12-26]**. Keep the material, for its weight, and set the nearest wood from the `Fusion Appearance Library` on top of it: `Bamboo Light - Semigloss` for maple, birch and ash (pale, no knots), `Pine` for the softwoods, or `Oak`, `Cherry`, `Mahogany` or `Walnut`. Tell the user which.
- **Hardware** (`Hardware: ...`): `Steel` or `Brass`, as the brief or the user says; `Steel` if neither does.
- **Reference shapes** keep an appearance only, see-through as above; they aren't in the parts list, so their weight doesn't matter.
- **Set it on each body, then clear an appearance set earlier, only if there is one:**
  ```python
  mats = app.materialLibraries.itemByName('Fusion Material Library').materials
  body.material = mats.itemByName('Walnut')
  if body.appearanceSourceType != adsk.core.AppearanceSourceTypes.MaterialAppearanceSource:
      body.appearance = None     # removes the appearance set earlier, so the material's own shows [API docs]
  # Only for a wood with no look of its own, such as Maple:
  # body.appearance = app.materialLibraries.itemByName('Fusion Appearance Library').appearances.itemByName('Bamboo Light - Semigloss')
  ```
  Clearing without that check, on a part with nothing to clear, shows the user a warning: "This appearance cannot be deleted because it is linked with an applied Physical Material". Setting the material, clearing an appearance set earlier, and setting one on top showed none **[observed 2026-12-26]**. An appearance set on the body earlier stayed on top of the new material until cleared, though the weight followed the material **[observed 2026-12-24]**. Fusion's API docs say such an appearance reports `appearanceSourceType` `OverrideAppearanceSource`; Fusion 2707.1.38 reported `BodyAppearanceSource`, and `MaterialAppearanceSource` once cleared **[observed 2026-12-24]**. `test_material_*.py` checks each case: material, appearance and its source, and the density from Fusion's own mass and volume; all 27 checks passed **[observed 2026-12-26]**.

### Timeline order
Steps go in this order, each named for what it does ("Stretcher pattern", not "Pattern17"):
1. drivers;
2. layout sketch (construction only, centred on the origin);
3. parts;
4. copies and patterns;
5. hardware;
6. reference shapes.

## Writing scripts

### Rules
- No dialogs: `ui.messageBox` blocks the MCP call. Print a compact report.
- Print the report first, then raise if a check failed. Let exceptions propagate.
- The API works in centimetres **[API docs]**. Convert at the boundary, or pass expressions with units ("3/4 in").
- Standard library only: the code runs in Fusion's bundled Python.
- No fallbacks for other Fusion versions. Look a call up with `apiDocumentation` rather than wrapping it in `try`.
- Fusion runs MCP scripts from a string, with no `__file__` and a working directory of `/` **[observed 2026-12-19]**. Pass paths in explicitly.
- Read positions and bounding boxes in a separate read-only call after a change. In the same script, a new occurrence's `boundingBox` read as zeros, and a before-and-after comparison came out wrong **[observed 2026-12-22]**.
- A script that raises is undone: a user parameter and a part added before the error were gone afterwards **[observed 2026-12-24]**. After a failure, fix the script and run it again; there is nothing to clean up.
- **List the bodies and sketches before and after each change,** in separate read-only calls, by component (R-21). Anything new or missing that the change didn't mean: stop, tell the user what it is, and ask them to restart Fusion before going on. Fusion can keep an earlier script and run it again with every later call until it restarts; read-only calls then fail with "cannot modify" **[Anthropic]**.
- `root.allJoints` is a `JointVector`, and `project2` returns a vector too: use `len()` and `[i]`, not `.count` or `.item()` **[observed 2026-12-24]**.
- The Fusion version is `adsk.core.Application.get().version` **[API docs]**. It returned `2707.1.38` **[observed 2026-12-22]**.

## Checking a model

Spec: R-15. Run it after every change to the design model, and before a draft model becomes the design model. If it fails before that step, the model goes back to Concept to be fixed.

### What it checks
- **Rebuild:** report every timeline item whose `healthState` isn't `HealthyFeatureHealthState`, with its `errorOrWarningMessage` **[tools]**.
- **Parameters:** report every user parameter that breaks the rebuild, doesn't restore the model when set back, or changes nothing (R-9). See [The parameter test](#the-parameter-test).
- **Constraints:** report every sketch in every component that isn't fully constrained (R-7).
- **Layout:** report every occurrence not tied to the layout, meaning one placed at fixed coordinates (R-8). See [The layout test](#the-layout-test).
- **Size limits:** the bounding box of the parts must sit inside the size limits the user gave. Hardware and `Reference:` components are left out: a bolt may reach into the sofa it holds (owner's decision, 2026-12-23: "4\" for wood, not hardware"). A limit the user didn't give isn't checked: report it as NOT RUN, never invent one.
- **The brief's requirements:** each requirement in `concept/brief.md` (R-19), high- and low-level (R-1, R-1.1, …), by its id. Report every item, the high-level ones included, each judged on its own words; a high-level one was once left out because it had sub-items: PASS or FAIL, measured from the model, or NOT CHECKED with the reason (for example, it depends on an unknown). Never mark one as passed from memory.
- **Screenshots:** take them from the directions that show the change, and look at them. They aren't part of R-15, but "report only what was checked" applies. They are for you: save them in the session's scratchpad, not in `prototype/`, unless the 3D view can't be written (see [Writing the check](#writing-the-check)).

Report what failed and what wasn't checked. Report nothing as passed that wasn't run.

### Writing the check
Write every check of a design model to the user's project folder (R-15); a draft model's checks are only reported. In Prototype, write the first once the user has saved, so the model has a name.
- `prototype/<model name>-check.md`, `<model name>` being `doc.dataFile.name` **[API docs]**. Replace the last one; tell the user the first time. It gives the date, the model's version number (`doc.dataFile.versionNumber`), the Fusion version, then each check with PASS, FAIL or NOT RUN and what failed, then one line saying the sizes are changed in Fusion under Modify → Change Parameters, then a link to the 3D view, or to the screenshots if there is none.
- **The 3D view, first:** `prototype/<model name>-3d.html`, one file that opens in any web browser, offline, on any system. The user can turn, zoom and pan it (by mouse, the buttons or the arrow keys), pick a view, switch between shaded, shaded with edges, hidden line and wireframe, and between perspective and orthographic, and show or hide each component. `viewer.py`, in this skill's folder, writes it from inside Fusion with the standard library only, filling in the page `viewer.html` beside it, with `viewer.css` and `viewer.js` put inline. It draws every visible body as Fusion meshes it, in the model's units, coloured by its appearance (wood textures by a table of approximate colours), reference shapes see-through. It changes nothing, so run it read-only, with this skill's folder and the project's `prototype/` folder as absolute paths, and the design model's name (`doc.dataFile.name`). It finds that model among the open documents, so another document may be active:
  ```python
  def run(_context: str):
      f = '<this skill folder>/viewer.py'
      ns = {'__name__': 'fusion_workshop_viewer', '__file__': f}
      exec(compile(open(f).read(), f, 'exec'), ns)
      ns['main']('<project folder>/prototype/', '<model name>')
  ```
  It prints one line: the path, bytes, bodies and triangles. Report them. It refuses a name that isn't open as a saved model, a name open more than once (ask the user which), units other than inches or millimetres, and a model with no visible body. `test_viewer.py` checks it in Fusion: kinds, positions against Fusion's bounding boxes in inches and millimetres, a hidden part left out, the page's data read back, and that it refuses the active unsaved document and a name that isn't open; all 12 checks passed **[observed 2026-12-24]**. Run on `reid-sofa-base` with another document active, it drew that model, the same data as the page written on 2026-12-23 **[observed 2026-12-24]**. You can't see the page drawn, so describe the model from your screenshots, not from the page.
- **Screenshots, only if the 3D view fails:** say why it failed, then save them beside the check as `prototype/<model name>-<direction>.png`, such as `-iso-top-right.png`. Save each from a read-only script: set the camera, then `app.activeViewport.saveAsImageFile(path, width, height)`, with an absolute path because scripts run from `/` **[API docs]**. Setting `camera.viewOrientation` and `isFitView`, then `vp.camera = cam`, worked in a read-only script and saved the expected view **[observed 2026-12-22]**. Look at each file with the Read tool before describing it.
- Remove last time's 3D view or screenshots that this check didn't replace.

### The parameter test
Change each user parameter a little, read the model, and put it back; then raise, so Fusion undoes everything. The reference code is `try_parameters()` in the repo's `tests/fusion/common.py`.
1. Record every body's volume, centre of mass and box, by component. The centre of mass shows a hole that moved inside its part. Go by component, not occurrence: a pattern that shrinks and grows again names its copies anew.
2. For each parameter, add 1 mm or 1 degree; for a count, add one, then take one away, but not below one. Record which components changed and which timeline items aren't healthy. Reading in the same script is the exception here, because the undo leaves nothing to read later: jointed and patterned copies did show their new positions **[observed 2026-12-26]**. If a parameter seems to change nothing, check what uses it before reporting that.
3. Set the exact original expression back and compare within a small tolerance, 0.0001 cm. Don't compare rounded numbers: a door edge at 1/16" came back the same and still rounded two ways **[observed 2026-12-26]**. A model that didn't come back is a failure even when every item is healthy.
4. Print the report, then `raise Exception('undo on purpose')`. The call comes back as failed; that is meant.
5. In a separate read-only call, confirm that every expression, the timeline's health and the bodies are as before. If not, stop and tell the user.

- A parameter that changes nothing fails, unless its comment says it is a size limit: then report it as a limit only.
- The document reads as modified afterwards, though nothing in it changed **[observed 2026-12-26]**. If it had no unsaved changes before, tell the user there is nothing to save. Read `doc.isModified` before this test, for the check file.
- The first run on a real model, 19 parameters and 90 timeline items, took about 2 seconds, and found the row fault above **[observed 2026-12-26]**. `test_drive_*.py` check the test itself.

### The layout test
The layout is the root component's sketches. An occurrence is tied when any of these holds. Repeat the test until nothing changes, because a part can be tied through another part. The reference code is `tied_occurrences()` in the repo's `tests/fusion/common.py`.
1. **A joint:** go through `root.allJoints`, the design's joints in root context **[API docs]**, not `occ.joints`. `occ.joints` raised "object does not belong to the occurrence's component" for a part inside a subassembly jointed from the root, and lists no suppressed joints **[observed 2026-12-22]**. For each joint with a healthy `timelineObject.healthState`, each end is tied when the other end is on the layout or on a tied part.
   - `occurrenceOne` pairs with the other end `geometryOrOriginTwo`, and `occurrenceTwo` with `geometryOrOriginOne`.
   - The other end is on the layout when it is a `JointGeometry`, or a `JointOrigin` whose `geometry` is one, and its `entityOne` is a sketch entity with `parentSketch.parentComponent == root`.
2. **A pattern:** it is in a healthy rectangular or circular pattern whose input is tied. `patternElements[i].occurrences` lists the members, and element 0 holds the input occurrence **[API docs; element 0 observed 2026-12-22]**.
3. **A projection:** a sketch in its component has an entity with `isReference` True whose `referencedEntity` lies on a layout sketch, as a linked `project2` of layout geometry does. The part follows only if its sketch is constrained to that projection. One that isn't is still reported: its sketch isn't fully constrained, and once the layout moves its feature loses the profile **[observed 2026-12-22]**.
4. **A subassembly:** it is inside a tied occurrence (`occ.assemblyContext`). A part inside a subassembly at fixed coordinates is still tied by its own joint to the layout **[observed 2026-12-22]**.

Anything else is not tied: placed by transform, grounded, held by a suppressed joint, held only by an **as-built joint** or a **rigid group**, or a mirrored copy. Mirrors aren't part of 0.1.0: report a mirrored copy as not tied, and suggest a second part jointed to the layout. A part with a rigid as-built joint to a tied part, and a part in a rigid group with a tied part, both stayed put when the layout moved, even after `computeAll` and a full timeline replay **[observed 2026-12-22]**.

Test a joint's health, never `Joint.isSuppressed`. Setting `Joint.isSuppressed = True` read back True in the same script but False in the next one. A joint suppressed with `joint.timelineObject.isSuppressed = True` stayed suppressed, but `Joint.isSuppressed` still read False and the health read `SuppressedFeatureHealthState` **[observed 2026-12-22]**.

The repo's `tests/fusion/test_layout_*.py` check this against what really happens: they build one part per case, move the whole layout, and compare which parts moved with the test. On 2026-12-22 all 25 checks passed. The cases were joints to layout points, a joint to a jointed part, a joint to a joint origin, rectangular and circular patterns, a mirrored copy (reported as not tied), projected sketches with and without constraints, a part at fixed coordinates, a suppressed joint, as-built joints, rigid groups, and parts inside subassemblies **[observed 2026-12-22]**.

### Document state
- Report `doc.isSaved`, `doc.isModified` and `doc.dataFile.versionNumber`. `dataFile` is None until the first save **[observed]**.
- With every document closed, Fusion opens an empty Untitled one; leave it **[observed 2026-12-19]**.
