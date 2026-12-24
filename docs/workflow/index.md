---
title: Workflow
nav_order: 3
---

# Workflow

Three stages, shown on [Home](../index.md). Each stage has a command, but asking in plain words works too.

Each stage's output is the next stage's input.

|  | [Concept](concept.md) | [Prototype](prototype.md) | [Production](production.md) |
|---|---|---|---|
| **Command** | `/fusion-workshop:concept` | `/fusion-workshop:prototype` | `/fusion-workshop:production` |
| **Input** | An idea | A draft model | A design model |
| **You do** | Describe the piece and refine the draft | Save it, then ask for changes | Ask for the parts list |
| **Claude does** | Drafts an unsaved model and rebuilds it freely | Checks it, then edits step by step and checks after every change, writing each check to `prototype/` | Writes the parts list to `production/` as a CSV file |
| **Output** | A draft model | A design model | A parts list |

## Where things live
- **Fusion** holds your model: its parts, its parameters and its units.
- **Your project folder** has one folder per stage:
  - `concept/`: everything the concept comes from, such as sketches, photos, AI art, product specs and your measurements;
  - `prototype/`: the latest check of your design model, with a 3D view you open in a web browser (or, if that can't be written, the screenshots Claude looked at);
  - `production/`: the parts list, as a CSV file.

## What Claude never does
- Save or close your model without asking.
- Open a model you didn't ask for.
- Buy anything or spend your Autodesk AI allowance.
