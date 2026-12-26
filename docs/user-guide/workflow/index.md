---
title: Workflow
parent: User Guide
nav_order: 2
redirect_from: /workflow/
---

# Workflow

Three phases, shown on [Home](../../index.md). Each phase has a command, but asking in plain words works too.

Each phase's output is the next phase's input. In every phase, Claude asks one question at a time and keeps its reports short.

|  | [Concept](concept.md) | [Prototype](prototype.md) | [Production](production.md) |
|---|---|---|---|
| **Command** | `/fusion-workshop:concept` | `/fusion-workshop:prototype` | `/fusion-workshop:production` |
| **Input** | An idea | A draft model | A design model |
| **The designer does** | Describes the piece and refines the draft | Saves it, then asks for changes | Asks for the parts list |
| **Claude does** | Drafts an unsaved model and rebuilds it freely | Checks it, then edits step by step and checks after every change, writing each check to `prototype/` | Writes the parts list to `production/` as a CSV file |
| **Output** | A draft model | A design model | A parts list |

## Where Things Live
- **Fusion** holds the model: its parts, its parameters and its units.
- **The project folder** has one folder per phase:
  - `concept/`: everything the concept comes from, such as sketches, photos, AI art, product specs and the designer's measurements;
  - `prototype/`: the latest check of the design model, with a 3D view that opens in a web browser (or, if that can't be written, the screenshots Claude looked at);
  - `production/`: the parts list, as a CSV file.

## What Claude Never Does
- Save the model: the designer does.
- Close the model without asking.
- Open a model the designer didn't ask for.
- Buy anything or spend the designer's Autodesk AI allowance.
