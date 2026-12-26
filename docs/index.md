---
title: Home
nav_order: 1
---

A Claude Code plugin for woodworking in Autodesk Fusion. The designer describes a piece; Claude models it in Fusion and writes a parts list for the shop.

## How It Works

{::nomarkdown}
<div class="workflow" role="img" aria-label="How it works: an idea goes through Concept, Prototype and Production to a parts list">
{% include_relative assets/images/workflow.drawio.svg %}
</div>
{:/}

What the designer does and what Claude does at each phase: [Concept](user-guide/workflow/concept.md), [Prototype](user-guide/workflow/prototype.md) and [Production](user-guide/workflow/production.md).

## What the Designer Gets
- **A draft model to refine,** drafted from the designer's size limits and a sketch or picture.
- **A design model that resizes.** Changing one of its parameters updates the whole piece.
- **A parts list** for production, as a CSV file in the model's units.

## What the Designer Needs
- Autodesk Fusion for desktop. A Personal licence is enough.
- Claude Code.
- Git is optional.

The first step is [Setup](user-guide/setup.md). The [User Guide](user-guide/index.md) covers designing a piece; the [Developer Guide](developer-guide/index.md) covers how the plugin works inside.

## Example
[fusion-workshop-sofa-base](https://github.com/brio50/fusion-workshop-sofa-base): a walnut leg base for an 86" sofa. In [Prototype](user-guide/workflow/prototype.md), Claude writes a 3D view of the model with each check, so the designer can look the piece over in a browser, even offline, before asking for the parts list. [Open this example's 3D view](https://brio50.github.io/fusion-workshop-sofa-base/prototype/reid-sofa-base-3d.html), or select the picture:

[![The example project's 3D view: the walnut base under a see-through sofa, with the components list and the view controls](assets/images/reid-sofa-3d-viewer.png){: .light-only }![The example project's 3D view: the walnut base under a see-through sofa, with the components list and the view controls](assets/images/reid-sofa-3d-viewer-dark.png){: .dark-only }](https://brio50.github.io/fusion-workshop-sofa-base/prototype/reid-sofa-base-3d.html)
