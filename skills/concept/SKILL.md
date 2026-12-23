---
name: concept
description: Concept stage of fusion-workshop. Drafts a new, unsaved Fusion model of a woodworking piece from the user's size limits, board thickness and everything in the project's concept/ folder, and rebuilds it from scratch while the user refines it. Use when the user describes a piece to build or asks for changes to a draft model.
---

# Concept

Spec: `docs/workflow/concept.md`. Read the `core` skill first; its rules apply to everything here. Command: `/fusion-workshop:concept`. Input: an idea. Output: a draft model the user wants to keep.

## Steps

1. **Check Fusion is ready** as the `core` skill says (connection, Z up, no command dialog). If not, stop with plain instructions (R3).
2. **Get the inputs.** If any is missing, ask for it and wait; never invent a size:
   - the size limits: the largest width, depth and height the piece may be;
   - the board thickness, such as 3/4";
   - the concept: everything in the project's `concept/` folder (sketches, photos, AI art, product specs, measurements), plus anything pasted. Read every file there with the Read tool and look at every picture.
3. **Take the sizes from the user.** Pictures set the arrangement and style, never the sizes: concept art makes those up. Sizes come from the size limits, the board thickness, the specs and measurements in `concept/`, and what the user says. Name the file each size came from.
4. **Find the draft model.** If the user already has an unsaved draft model open (`doc.isSaved` is False), rebuild that one. Otherwise ask before creating a new document; never open a saved one for this stage.
5. **Build or rebuild it from scratch,** following the `core` skill's rules for parameters, sketches, parts, copies and timeline order. The size limits and the main sizes are user parameters. Round the sizes you enter to the `rounding` setting; tell the user the model's units.
6. **Check it** as the `core` skill describes and report the result, with screenshots you have looked at.
7. **Refine.** For each change the user asks for ("taller", "add a stretcher"), rebuild the draft model from scratch rather than patching it. Check and report again.
8. **Finish.** When the user likes the draft model, point to Prototype: `/fusion-workshop:prototype`. Don't run it unasked. You may suggest it when the draft model is ready.

## Never

- Save the draft model; saving is the user's step in Prototype.
- Rebuild a model the user has saved: that is a design model, and Prototype's rules apply.
