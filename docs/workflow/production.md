---
title: Production
parent: Workflow
nav_order: 3
---

# Production

The designer runs `/fusion-workshop:production`, or asks for the parts list.

## Input
A design model, saved.

## The designer does
- Saves in Fusion first: the parts list is read from the saved version.
- Asks for the parts list.

## Claude does
Writes a parts list to `production/<model name>-parts.csv`, measured from the design model so it always matches it:
- each part's name, count and finished size: thickness × width × length, with the length along the grain, the direction the board was extruded;
- the hardware, with counts: the components named "Hardware: ...", such as "Hardware: 1/4-20 insert".

Reference shapes, the components named "Reference: ...", are left out.

Sizes are in the model's units, rounded up by the `rounding` setting (see [Setup](../setup.md#units-and-rounding)). Inch sizes are shop fractions, such as 3/4 and 1-1/2; metric sizes are millimetres. The list names the Fusion version it was made from.

If the model fails its check, Claude shows what failed and writes the list only if the designer says so. The list then starts with what failed.

## Not yet
A cut list, drawings and assembly steps are shown dashed on [Home](../index.md): they may come in a later release. The first release makes only the parts list.

## Output
A parts list, in `production/`. If it falls short, or a change is needed, the model goes back to [Prototype](prototype.md), then Production runs again.
