---
title: Requirements
parent: Reference
nav_order: 1
---

# Requirements

What the first release must do. A release is checked against this list; anything not on it isn't promised.

## Setup
- **R1** Works with a Personal Fusion licence, using no feature that licence lacks.
- **R2** Needs nothing installed besides Fusion and Claude Code; git is optional.
- **R3** Stops with plain instructions when Fusion isn't ready.
- **R4** Uses each model's own units. Rounds the sizes it enters and reports, the parts list included, to the `rounding` setting for those units; sizes the model works out from others stay exact in Fusion.

## The model
- **R5** One Fusion design per project, one component per part.
- **R6** The main sizes and the size limits are Fusion user parameters; every other size is a formula of them or a fixed value.
- **R7** Every sketch fully constrained.
- **R8** Every part tied to the layout; none placed at fixed coordinates.
- **R9** Changing any parameter rebuilds without errors, and edges keep their treatments.

## Working with you
- **R10** Never saves, closes or opens a design without asking.
- **R11** Never buys anything or spends your Autodesk AI allowance.
- **R12** A draft model becomes the design model only after it passes the check (R15) and the user saves it. The move starts with `/fusion-workshop:prototype`, the user saying so, or Claude itself; Claude may run that command.
- **R13** Changes the design model step by step, and shows your own edits in Fusion before replacing them.
- **R14** Changes only the project's draft model or design model.

## Check
- **R15** After every change to the design model, and before a draft model becomes the design model, Claude checks for rebuild errors, sketches that aren't fully constrained, parts not tied to the layout, and a piece that exceeds its size limits, and reports any it finds.

## Production
- **R16** `/fusion-workshop:production` writes a parts list to `shop/` as a CSV file, measured from the saved design model: each part's name, count and finished size (thickness × width × length, the length along the grain), plus hardware counts. Inch sizes are fractions (3/4, 1-1/2); metric sizes are millimetres. Hardware is the components named "Hardware: ...". The length is the direction the board was extruded.
- **R17** The parts list names the Fusion version it was made from.
- **R18** If the model fails the check (R15), the parts list is written only if the user says so, and it starts with what failed.
