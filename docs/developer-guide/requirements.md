---
title: Requirements
parent: Developer Guide
nav_order: 1
redirect_from: /reference/requirements.html
---

# Requirements

What the first release must do: the plugin's own requirements, not those in a project's brief. Requirements (R-#) say what the plugin **shall** do; objectives (O-#) what it **should** do, where possible. A release is checked against this list; anything not on it isn't promised. Verification names the tests in `tests/fusion/` that cover each one (see [CONTRIBUTING.md](https://github.com/brio50/fusion-workshop/blob/main/CONTRIBUTING.md)); "none yet" means nothing tests it so far.

| Id | Description | Verification |
|---|---|---|
| R-1 | The plugin shall work with a Personal Fusion licence, using no feature that licence lacks. | All tests ran on a Personal licence |
| R-2 | The plugin shall need nothing installed besides Fusion and Claude Code; git is optional. | None yet |
| R-3 | Claude shall stop with plain instructions when Fusion isn't ready. | None yet |
| R-4 | Claude shall use each model's own units, and round the sizes it enters and reports, the parts list included, up to the next step of the `rounding` setting for those units. Sizes the model works out from others shall stay exact in Fusion. | `test_units`: the units read. `test_rounding`: rounding |
| R-5 | A project shall be one Fusion design, with one component per part. Shapes the piece is built around but isn't made of shall be components named "Reference: ...": see-through, tied to the layout, and left out of the parts list and the size limits. | `test_parts_*`: reference shapes left out |
| R-6 | The main sizes and the size limits shall be Fusion user parameters; every other size shall be a formula of them or a fixed value. | None yet |
| R-7 | Every sketch shall be fully constrained. | `test_layout_*`: one unconstrained sketch, reported |
| R-8 | Every part shall be tied to the layout; none shall be placed at fixed coordinates. | `test_layout_*`: 25 checks of the layout test |
| R-9 | Changing any user parameter shall change the model and rebuild it without errors, and changing it back shall restore the model. A count shall work down to one. A size limit need not change the model. | `test_drive_*`: parameters that do and don't drive the model, and one that breaks it. `test_layout_*`: moving the layout |
| R-10 | Claude shall never save a design, and shall never close or open one without asking. | None yet |
| R-11 | Claude shall never buy anything or spend the user's Autodesk AI allowance. | None yet |
| R-12 | A draft model shall become the design model only after it passes the check (R-15) and the user saves it. The move starts with `/fusion-workshop:prototype`, the user saying so, or Claude itself; Claude may run that command. | None yet |
| R-13 | Claude shall change the design model step by step, and show the user's own edits in Fusion before replacing them. | None yet |
| R-14 | Claude shall change only the project's draft model or design model. | None yet |
| R-15 | After every change to the design model, and before a draft model becomes the design model, Claude shall check for rebuild errors, parameters that break R-9, sketches that aren't fully constrained, parts not tied to the layout, a piece that exceeds its size limits, and requirements in the brief (R-19) that don't hold, and report any it finds. Each check of the design model shall be written to `prototype/<model name>-check.md`, with a 3D view of the model that opens in a web browser, or the screenshots Claude looked at if the view can't be written. | `test_layout_*`: rebuild errors, constraints and layout. `test_drive_*`: parameters, and that trying them leaves the model as it was. `test_viewer`: the 3D view. Size limits, the brief and the check file: none yet |
| R-16 | `/fusion-workshop:production` shall write a parts list to `production/<model name>-parts.csv`, measured from the saved design model: each part's name, count and finished size (thickness × width × length, the length along the grain), plus hardware counts. Inch sizes are fractions (3/4, 1-1/2); metric sizes are millimetres. Hardware is the components named "Hardware: ...". Components named "Reference: ..." are left out. The length is the direction the board was extruded. | `test_grain_*`: measuring each board. `test_parts_*`: the rows, counts, sizes and units |
| R-17 | The parts list shall name the Fusion version it was made from. | `test_parts_*`: the source row |
| R-18 | If the model fails the check (R-15), the parts list shall be written only if the user says so, and shall start with what failed. | `test_parts_*`: the check rows. Asking the user: none yet |
| R-19 | The Concept phase shall work from `concept/brief.md`, with three headings: Intent, Requirements (a nested list: requirements that "shall" hold and objectives that "should", numbered as a hierarchy such as R-1 with R-1.1 under it, then the unknowns) and Design (the drivers). With no brief, Claude shall offer to write it with the user by asking questions. | None yet |
| R-20 | Claude shall give each part a physical material from Fusion's Material Library: the wood named in the brief, or Wood if none is, and Steel or Brass for hardware. A wood that Fusion shows as plain grey, such as Maple, shall also get the nearest wood's look. Reference shapes keep a colour only. | `test_material_*`: the material, its colour and its weight. Choosing the wood from the brief: none yet |
| R-21 | After every change, Claude shall confirm that no bodies or sketches appeared or disappeared other than those the change was meant to add or remove. If any did, it shall stop and tell the user. | None yet |
