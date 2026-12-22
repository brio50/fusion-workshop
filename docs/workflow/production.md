---
title: Production
parent: Workflow
nav_order: 3
---

# Production

Run `/fusion-workshop:production`, or ask for the parts list.

## Input
A design model, saved.

## You do
- Save in Fusion first: the parts list is read from the saved version.
- Ask for the parts list.

## Claude does
Writes a parts list to `shop/` as a CSV file, measured from your design model so it always matches it:
- each part's name, count and finished size: thickness × width × length, with the length along the grain;
- the hardware, with counts.

Sizes are in the model's units, rounded by the `rounding` setting (see [Setup](../setup.md#units-and-rounding)). The list names the Fusion version it was made from.

## Not yet
A cut list, drawings and assembly steps are shown dashed on [Home](../index.md): they may come in a later release. The first release makes only the parts list.

## Output
A parts list, in `shop/`. Falls short, or you want a change? Go back to [Prototype](prototype.md), then run Production again.
