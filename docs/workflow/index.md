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
| **Claude does** | Drafts an unsaved model and rebuilds it freely | Checks it, then edits step by step and checks after every change | Writes the parts list to `shop/` as a CSV file |
| **Output** | A draft model | A design model | A parts list |

## Where things live
- **Fusion** holds your model: its parts, its parameters and its units.
- **Your project folder** holds `concept/` (your sketches and pictures) and `shop/` (parts lists, as CSV files).

## What Claude never does
- Save or close your model without asking.
- Open a model you didn't ask for.
- Buy anything or spend your Autodesk AI allowance.
