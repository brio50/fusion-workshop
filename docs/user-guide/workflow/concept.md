---
title: Concept
parent: Workflow
grand_parent: User Guide
nav_order: 1
redirect_from: /workflow/concept.html
---

# Concept

The designer runs this in the project folder, or just describes the piece:

```text
/fusion-workshop:concept
```

## Input
An idea.

## The Designer Does
- Puts everything the concept comes from in `concept/`: sketches, photos, AI art, product specs and measurements, or pastes them.
- Writes the brief, `concept/brief.md` (below), or asks Claude to write it together: Claude asks questions one at a time and writes down the answers.
- Gives the size limits that matter (the largest width, depth or height the piece may be) and the board thickness, such as 3/4": in the brief, or just says them.
- Asks for changes in plain words, such as "taller" or "add a stretcher".

## The Brief
`concept/brief.md` says what the piece must be, so every draft can be checked against it. It has three headings:

| Heading | What goes under it |
|---|---|
| **Intent** | What the piece is for, in a sentence or two. The pictures, shown with `![what it shows](file.jpg)`: the designer's sketches, AI art, drawings of what it fits. What was taken from each picture and what wasn't. |
| **Requirements** | A nested list, each item starting with its id in bold brackets, such as **[R-1]**. Requirements (R-) say what the piece **shall** do, such as "The base shall hold the sofa 4\" above the floor"; objectives (O-) say what it **should** do, where possible. A high-level one (R-1) says what the piece is for, and the low-level ones indented under it (R-1.1, R-1.2) give its specific sizes and fits. Then the **unknowns**: what is still to measure. |
| **Design** | The drivers: the handful of main sizes that become Fusion parameters, with their values. The parts, their wood (such as Walnut) and any reference shapes with their look (such as green leather), if known. |

The numbers let checks and changes name them.

## Claude Does
- Makes a draft model: a new, unsaved Fusion design, and says which tab it is. Its main sizes and the size limits are Fusion parameters.
- Reads the brief first, then everything else in `concept/`. With no brief, offers to write one with the designer.
- Takes the sizes from the brief, the specs and measurements in `concept/`, and what the designer says. Pictures set the arrangement and style, never the sizes: concept art makes those up.
- Checks every draft against the brief's requirements, and reports each one, the high-level ones included, as met, not met or not checked.
- Rebuilds the draft from scratch as often as needed while the designer refines it, and updates the brief when a requirement changes.

A rebuild can replace changes made by hand in Fusion, so those are best kept for [Prototype](prototype.md#editing-in-fusion). How Claude puts a model together is in the Developer Guide's [Model Rules](../../developer-guide/model-rules.md).

## Output
A draft model worth keeping. It moves on to [Prototype](prototype.md).
