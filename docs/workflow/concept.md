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
| **Requirements** | One table: **requirements** (R-1, R-2, …), what must hold, such as "4\" from the floor to the sofa", and **objectives** (O-1, O-2, …), what you'd like where possible. Give each its source: **Customer** (what the piece must do or look like), **Designer** (a choice made to meet that) or **Derived** (fixed by something the piece fits, or by another row: name it). Then the **unknowns**: what is still to measure. |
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
