---
title: Home
nav_order: 1
---

# fusion-workshop

A Claude Code plugin for woodworking in Autodesk Fusion. The designer describes a piece; Claude models it in Fusion and writes a parts list for the shop.

## How it works

![How it works: an idea goes through Concept, Prototype and Production to a parts list](assets/images/workflow.drawio.svg)

What the designer does and what Claude does at each phase: [Concept](workflow/concept.md), [Prototype](workflow/prototype.md) and [Production](workflow/production.md).

## What the designer gets
- **A draft model to refine,** drafted from the designer's size limits and a sketch or picture.
- **A design model that resizes.** Changing one of its parameters updates the whole piece.
- **A parts list** for production, as a CSV file in the model's units.

## What the designer needs
- Autodesk Fusion for desktop. A Personal licence is enough.
- Claude Code.
- Git is optional.

The first step is [Setup](setup.md).

## Example
[fusion-workshop-sofa-base](https://github.com/brio50/fusion-workshop-sofa-base): a walnut leg base for an 86" sofa. Its 3D view opens live in the browser:

[![The example project's 3D view: the walnut base under a see-through sofa, with the components list and the view controls](assets/images/reid-sofa-3d-viewer.png)](https://brio50.github.io/fusion-workshop-sofa-base/prototype/reid-sofa-base-3d.html)
