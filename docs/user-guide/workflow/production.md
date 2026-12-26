---
title: Production
parent: Workflow
grand_parent: User Guide
nav_order: 3
redirect_from: /workflow/production.html
---

# Production

The designer runs this, or asks for the parts list:

```text
/fusion-workshop:production
```

## Input
A design model, saved.

## The Designer Does
- Saves in Fusion first: the parts list is read from the saved version.
- Asks for the parts list.

## Claude Does
Writes a parts list to `production/<model name>-parts.csv`, measured from the design model so it always matches it:
- each part's name, count and finished size: thickness × width × length, with the length along the grain, the direction the board was extruded;
- the hardware, with counts: the components named "Hardware: ...", such as "Hardware: 1/4-20 insert".

Reference shapes, the components named "Reference: ...", are left out.

Sizes are in the model's units, rounded up by the `rounding` setting (see [Setup](../setup.md#units-and-rounding)). Inch sizes are shop fractions, such as 3/4 and 1-1/2; metric sizes are millimetres. The list names the Fusion version it was made from.

How a board's length follows its grain is in the Developer Guide's [Model Rules](../../developer-guide/model-rules.md#sketches); the exact contents of the list are R-16 to R-18 in its [Requirements](../../developer-guide/requirements.md).

If the model fails its check, Claude shows what failed and writes the list only if the designer says so. The list then starts with what failed.

## Output
A parts list, in `production/`. If it falls short, or a change is needed, the model goes back to [Prototype](prototype.md), then Production runs again.

### Future Outputs
Production makes only the parts list for now. A cut list, drawings and assembly steps, shown dashed on [Home](../../index.md), may come in a later release.
