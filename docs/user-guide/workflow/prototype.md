---
title: Prototype
parent: Workflow
grand_parent: User Guide
nav_order: 2
redirect_from: /workflow/prototype.html
---

# Prototype

The designer runs this once the draft model is right, or says "keep this one":

```text
/fusion-workshop:prototype
```

Claude can also move it here itself when the draft model is ready, but only the designer saves it.

## Input
A draft model, still unsaved. Once saved, it's the design model: the one Claude changes carefully.

## The Designer Does
- Saves it in Fusion when Claude asks, under the name Claude suggests or another. It's now the design model, version 1.
- Asks for changes, such as "add a stretcher" or "add a shelf", or changes a size directly in Fusion (Modify → Change Parameters).
- Saves in Fusion after each change worth keeping.

## Claude Does
- Reads the model's units and says which they are, so they can be changed before the save (see [Setup](../setup.md#units-and-rounding)).
- Before the draft model becomes the design model, checks it the same way as after every change (below). If it fails, it goes back to [Concept](concept.md) to fix.
- Marks it as the design model and asks the designer to save it. Claude never saves.
- Edits it step by step instead of rebuilding it, and shows the designer any edits they made in Fusion before replacing them.
- After every change, checks that:
  - the model rebuilt without errors;
  - every parameter changes the model without breaking it: Claude tries each one, and Fusion undoes the tries;
  - every sketch is fully constrained;
  - every part is tied to the layout;
  - the piece fits its size limits;
  - each requirement in the brief holds.

  The full list of what is checked is R-15 in the Developer Guide's [Requirements](../../developer-guide/requirements.md).
- Writes each check to `prototype/<model name>-check.md`, replacing the last one, with a 3D view of the model beside it, `prototype/<model name>-3d.html`. It opens in any web browser, offline, and can be turned, zoomed and panned (by mouse, the buttons or the arrow keys), set to a standard view, switched between shaded, hidden line and wireframe, and between perspective and orthographic, and each component can be shown or hidden. The check also says where to change the sizes. If the 3D view can't be written, Claude says why and puts the screenshots it looked at there instead. If the project uses git, its history shows how each change checked out.

[Open the example project's 3D view](https://brio50.github.io/fusion-workshop-sofa-base/prototype/reid-sofa-base-3d.html), or select the picture:

[![The example project's 3D view: the walnut base under a see-through sofa, with the components list and the view controls](../../assets/images/reid-sofa-3d-viewer.png){: .light-only }![The example project's 3D view: the walnut base under a see-through sofa, with the components list and the view controls](../../assets/images/reid-sofa-3d-viewer-dark.png){: .dark-only }](https://brio50.github.io/fusion-workshop-sofa-base/prototype/reid-sofa-base-3d.html)

## Editing in Fusion
Prototype is the phase for changing the model by hand: Claude edits step by step, and shows the designer's own edits before replacing any. The safest change is a parameter (Modify → Change Parameters), because the rest of the piece follows.

- **Parameters:** the main sizes are Fusion parameters. Every other size is a formula of them, such as `width - 2 * inset`, or a fixed detail such as a 1/2" overhang. Change a parameter and everything follows.
- **Repeated parts:** four identical legs are one part used four times, so a change to one changes all four, and the parts list says "Leg ×4".
- **The layout:** every part is tied to the layout, so it moves when the sizes change.
- **Hardware:** screws, inserts and brackets are components named "Hardware: ...", such as "Hardware: 1/4-20 insert", so the parts list counts them. They are left out of the size limits, so a bolt can reach into what it holds.
- **Materials:** each part has a Fusion material, such as Walnut, which sets its weight and, for most woods, its colour. Fusion has no colour for some, such as Maple; Claude gives those the look of the nearest wood and says which.
- **Reference shapes:** things the piece is built around but that aren't part of it, such as the sofa a base sits under, are components named "Reference: ...", such as "Reference: Sofa". They are see-through, tied to the layout like any part, and left out of the parts list and the size limits.

Edits made directly in Fusion should keep sketches fully constrained and parts tied to the layout; Claude's check reports any that aren't. The details are in the Developer Guide's Model Rules: [sketches](../../developer-guide/model-rules.md#sketches), [repeated parts](../../developer-guide/model-rules.md#repeated-parts) and [materials](../../developer-guide/model-rules.md#materials).

## Output
A design model, saved and ready for the shop, and its latest check in `prototype/`.
