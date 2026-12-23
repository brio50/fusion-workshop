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
- Give your size limits: the largest width, depth and height the piece may be.
- Give your board thickness, such as 3/4".
- Put everything the concept comes from in `concept/`: sketches, photos, AI art, product specs and your measurements. You can also paste them.
- Ask for changes in plain words, such as "taller" or "add a stretcher".

## Claude does
- Makes a draft model: a new, unsaved Fusion design. Its main sizes and your size limits are Fusion parameters.
- Reads everything in `concept/`.
- Takes the sizes from your limits, your board thickness, the specs and measurements in `concept/`, and what you say. Pictures set the arrangement and style, never the sizes: concept art makes those up.
- Rebuilds the draft from scratch as often as needed while you refine it.

## Output
A draft model you want to keep. Move it to [Prototype](prototype.md).
