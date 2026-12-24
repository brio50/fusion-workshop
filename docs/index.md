---
title: Home
nav_order: 1
---

# fusion-workshop

A Claude Code plugin for woodworking in Autodesk Fusion. You describe a piece; Claude models it in Fusion and gives you a parts list for the shop.

> **Status: planning.** These pages describe the plugin before it's built.

## How it works

![How it works: an idea goes through Concept, Prototype and Production to a parts list](assets/images/workflow.drawio.svg)

What you do and what Claude does at each stage: [Concept](workflow/concept.md), [Prototype](workflow/prototype.md) and [Production](workflow/production.md).

## What you get
- **A draft model to refine,** drafted from your size limits and a sketch or picture.
- **A design model you can resize.** Change one of its parameters and the whole piece updates.
- **A parts list** for production, as a CSV file in your model's units.

## What you need
- Autodesk Fusion for desktop. A Personal licence is enough.
- Claude Code.
- Git is optional.

Start with [Setup](setup.md).

## Example
[fusion-workshop-sofa-base](https://github.com/brio50/fusion-workshop-sofa-base): a walnut leg base for an 86" sofa.
