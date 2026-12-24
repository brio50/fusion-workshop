---
title: Prototype
parent: Workflow
nav_order: 2
---

# Prototype

Run `/fusion-workshop:prototype` when you like the draft model, or say "keep this one". Claude can also move it here itself when the draft model is ready, but only you save it.

## Input
A draft model, still unsaved. Once you've saved it, it's your design model: the one Claude changes carefully.

## You do
- Save it in Fusion when Claude asks. It's now your design model, version 1.
- Ask for changes, such as "add a stretcher" or "add a shelf", or change a size yourself in Fusion (Modify → Change Parameters).
- Save in Fusion whenever you're happy with a change.

## Claude does
- Reads the model's units and tells you which they are, so you can change them before you save (see [Setup](../setup.md#units-and-rounding)).
- Before the draft model becomes your design model, checks it the same way as after every change (below). If it fails, it goes back to [Concept](concept.md) to fix.
- Marks it as your design model and asks you to save it. Claude never saves for you.
- Edits it step by step instead of rebuilding it, and shows you any edits you made in Fusion yourself before replacing them.
- After every change, checks that:
  - the model rebuilt without errors;
  - every sketch is fully constrained;
  - every part is tied to the layout;
  - the piece fits your size limits;
  - each requirement in your brief holds.
- Writes each check to `prototype/<model name>-check.md`, replacing the last one, with a 3D view of the model beside it, `prototype/<model name>-3d.html`. Open it in any web browser, offline: turn, zoom and pan it, pick a view, and switch between shaded, hidden line and wireframe, and between perspective and orthographic. If the 3D view can't be written, Claude says why and puts the screenshots it looked at there instead. If your project uses git, its history shows how each change checked out.

## How your model handles changes
- **Parameters:** the main sizes are Fusion parameters. Every other size is a formula of them, such as `width - 2 * inset`, or a fixed detail such as a 1/2" overhang. Change a parameter and everything follows.
- **Repeated parts:** four identical legs are one part used four times, so a change to one changes all four, and the parts list says "Leg ×4".
- **The layout:** every part is tied to the layout, so it moves when the sizes change.
- **Hardware:** screws, inserts and brackets are components named "Hardware: ...", such as "Hardware: 1/4-20 insert", so the parts list counts them.
- **Reference shapes:** things the piece is built around but you don't make, such as the sofa a base sits under, are components named "Reference: ...", such as "Reference: Sofa". They are see-through, tied to the layout like any part, and left out of the parts list and the size limits.

If you edit in Fusion yourself, keep sketches fully constrained and parts tied to the layout; Claude's check tells you if one isn't. The details are in [Model rules](../reference/model-rules.md).

## Output
A design model, saved and ready for the shop, and its latest check in `prototype/`. Go to [Production](production.md).
