---
title: Concept
parent: Workflow
nav_order: 1
---

# Concept

Run `/fusion-workshop:concept` in your project folder, or just describe the piece.

## Input
An idea.

## You do
- Put everything the concept comes from in `concept/`: sketches, photos, AI art, product specs and your measurements. You can also paste them.
- Write the brief, `concept/brief.md` (below), or ask Claude to write it with you: it asks you questions one at a time and writes down your answers.
- Give your size limits (the largest width, depth and height the piece may be) and your board thickness, such as 3/4": in the brief, or just say them.
- Ask for changes in plain words, such as "taller" or "add a stretcher".

## The brief
`concept/brief.md` says what the piece must be, so every draft can be checked against it. It has three headings:

| Heading | What goes under it |
|---|---|
| **Intent** | What the piece is for, in a sentence or two. The pictures, shown with `![what it shows](file.jpg)`: your sketches, AI art, drawings of what it fits. What you took from each picture and what you didn't. |
| **Requirements** | A nested list, each item starting with its id in bold brackets, such as **[R-1]**. Requirements (R-) say what the piece **shall** do, such as "The base shall hold the sofa 4\" above the floor"; objectives (O-) say what it **should** do, where possible. A high-level one (R-1) says what the piece is for, and the low-level ones indented under it (R-1.1, R-1.2) give its specific sizes and fits. Then the **unknowns**: what is still to measure. |
| **Design** | The drivers: the handful of main sizes that become Fusion parameters, with their values. The parts and any reference shapes, if you know them. |

The numbers let checks and changes name them.

## Claude does
- Makes a draft model: a new, unsaved Fusion design. Its main sizes and your size limits are Fusion parameters.
- Reads the brief first, then everything else in `concept/`. With no brief, offers to write one with you.
- Takes the sizes from your brief, the specs and measurements in `concept/`, and what you say. Pictures set the arrangement and style, never the sizes: concept art makes those up.
- Checks every draft against the brief's requirements, and reports each one as met, not met or not checked.
- Rebuilds the draft from scratch as often as needed while you refine it, and updates the brief when you change a requirement.

## Output
A draft model you want to keep. Move it to [Prototype](prototype.md).
