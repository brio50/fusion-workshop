---
name: concept
description: "Concept phase of fusion-workshop. Drafts a new, unsaved Fusion model of a woodworking piece from the project's brief (concept/brief.md: intent, requirements, design) and everything else in its concept/ folder, or writes the brief with the user first, and rebuilds it from scratch while the user refines it. Use when the user describes a piece to build or asks for changes to a draft model."
---

# Concept

Spec: `docs/user-guide/workflow/concept.md`. Read the `core` skill first; its rules apply to everything here. Command: `/fusion-workshop:concept`. Input: an idea. Output: a draft model the user wants to keep.

## Steps

1. **Check Fusion is ready** as the `core` skill says (connection, Z up, no command dialog). If not, stop with plain instructions (R-3).
2. **Read the brief,** `concept/brief.md` (R-19; format in `docs/user-guide/workflow/concept.md`): Intent, Requirements (a nested list of requirements ("shall") and objectives ("should"), numbered as a hierarchy (R-1, R-1.1), then the unknowns) and Design (drivers). Then read every other file in `concept/` with the Read tool, a file too big for it in parts (`offset` and `limit`) or by searching it with Grep, and look at every picture, including those the brief embeds.
   - **No brief:** offer to write it with the user. If they accept, ask one question at a time, in order: what the piece is for and which pictures show it; the requirements (must hold); the objectives (where possible); what is still unknown; the main sizes; the wood, and the look of any reference shape. Write `concept/brief.md` from the answers, with requirements ("shall") and objectives ("should") as a nested list: `- **[R-1]** …` says what the piece is for, with `- **[R-1.1]** …` and `- **[R-1.2]** …` indented under it for specific sizes and fits (O-1, O-1.1 likewise), show it, and ask the user to confirm it. If they decline, work from what they say.
3. **Get the inputs.** If any is missing from the brief and the conversation, ask for it and wait; never invent a size:
   - the size limits that matter: the largest width, depth or height the piece may be. The user may give only some; check only those;
   - the board thickness, such as 3/4".
4. **Take the sizes from the user.** Pictures set the arrangement and style, never the sizes: concept art makes those up. Sizes come from the brief's drivers and requirements, the specs and measurements in `concept/`, and what the user says. Name the file each size came from. Where an unknown matters, use a placeholder, say so, and never present it as measured.
5. **Find the draft model.** If the user already has an unsaved draft model open (`doc.isSaved` is False), rebuild that one. Otherwise ask before creating a new document; never open a saved one for this phase.
6. **Build or rebuild it from scratch,** following the `core` skill's rules for parameters, sketches, parts, copies and timeline order. The size limits and the main sizes are user parameters. Round the sizes you enter to the `rounding` setting; tell the user the model's units.
7. **Check it** as the `core` skill describes, the brief's requirements included, and report the result, with screenshots you have looked at.
8. **Refine.** For each change the user asks for ("taller", "add a stretcher"), rebuild the draft model from scratch rather than patching it. Check and report again. If the change alters a requirement or a driver, update the brief and tell the user.
9. **Finish.** When the user likes the draft model, point to Prototype: `/fusion-workshop:prototype`. Don't run it unasked. You may suggest it when the draft model is ready.

## Never

- Save the draft model; saving is the user's step in Prototype.
- Rebuild a model the user has saved: that is a design model, and Prototype's rules apply.
