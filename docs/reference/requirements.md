---
title: Requirements
parent: Reference
nav_order: 1
---

# Requirements

What the first release must do. A release is checked against this list; anything not on it isn't promised. Verification names the tests in `tests/fusion/` that cover each requirement (see the repo's CONTRIBUTING.md); "none yet" means nothing tests it so far.

## Setup

| Id | Description | Verification |
|---|---|---|
| R1 | Works with a Personal Fusion licence, using no feature that licence lacks. | All tests ran on a Personal licence |
| R2 | Needs nothing installed besides Fusion and Claude Code; git is optional. | None yet |
| R3 | Stops with plain instructions when Fusion isn't ready. | None yet |
| R4 | Uses each model's own units. Rounds the sizes it enters and reports, the parts list included, to the `rounding` setting for those units; sizes the model works out from others stay exact in Fusion. | `test_units`: the units read. Rounding: none yet |

## The model

| Id | Description | Verification |
|---|---|---|
| R5 | One Fusion design per project, one component per part. Shapes the piece is built around but isn't made of are components named "Reference: ...": see-through, tied to the layout, and left out of the parts list and the size limits. | None yet |
| R6 | The main sizes and the size limits are Fusion user parameters; every other size is a formula of them or a fixed value. | None yet |
| R7 | Every sketch fully constrained. | `test_layout_*`: one unconstrained sketch, reported |
| R8 | Every part tied to the layout; none placed at fixed coordinates. | `test_layout_*`: 25 checks of the layout test |
| R9 | Changing any parameter rebuilds without errors. | `test_layout_*`: moving the layout, then the rebuild check |

## Working with you

| Id | Description | Verification |
|---|---|---|
| R10 | Never saves, closes or opens a design without asking. | None yet |
| R11 | Never buys anything or spends your Autodesk AI allowance. | None yet |
| R12 | A draft model becomes the design model only after it passes the check (R15) and the user saves it. The move starts with `/fusion-workshop:prototype`, the user saying so, or Claude itself; Claude may run that command. | None yet |
| R13 | Changes the design model step by step, and shows your own edits in Fusion before replacing them. | None yet |
| R14 | Changes only the project's draft model or design model. | None yet |

## Check

| Id | Description | Verification |
|---|---|---|
| R15 | After every change to the design model, and before a draft model becomes the design model, Claude checks for rebuild errors, sketches that aren't fully constrained, parts not tied to the layout, a piece that exceeds its size limits, and requirements in the brief (R19) that don't hold, and reports any it finds. Each check of the design model is written to `prototype/<model name>-check.md`, with the screenshots Claude looked at. | `test_layout_*`: rebuild errors, constraints and layout. Size limits, the brief and the check file: none yet |

## Production

| Id | Description | Verification |
|---|---|---|
| R16 | `/fusion-workshop:production` writes a parts list to `production/<model name>-parts.csv`, measured from the saved design model: each part's name, count and finished size (thickness × width × length, the length along the grain), plus hardware counts. Inch sizes are fractions (3/4, 1-1/2); metric sizes are millimetres. Hardware is the components named "Hardware: ...". Components named "Reference: ..." are left out. The length is the direction the board was extruded. | `test_grain_*`: measuring each board. The file and its format: none yet |
| R17 | The parts list names the Fusion version it was made from. | `test_units`: the version read. The row itself: none yet |
| R18 | If the model fails the check (R15), the parts list is written only if the user says so, and it starts with what failed. | None yet |

## The brief

| Id | Description | Verification |
|---|---|---|
| R19 | The Concept stage works from `concept/brief.md`, with three headings: Intent, Requirements (a nested list: requirements that "shall" hold and objectives that "should", numbered as a hierarchy such as R-1 with R-1.1 under it, then the unknowns) and Design (the drivers). With no brief, Claude offers to write it with the user by asking questions. | None yet |
