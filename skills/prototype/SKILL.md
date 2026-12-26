---
name: prototype
description: Prototype phase of fusion-workshop. Moves a draft model to the design model after it passes the check and the user saves it, then changes the saved design model step by step, checking after every change and showing the user's own edits before replacing them. Use when the user says to keep the draft model, or asks for changes to a saved model.
---

# Prototype

Spec: `docs/user-guide/workflow/prototype.md`. Read the `core` skill first; its rules apply to everything here. Command: `/fusion-workshop:prototype`. Input: a draft model. Output: a design model, saved and ready for the shop, and its latest check in `prototype/`. You may run this phase yourself when the draft model is ready (R-12), but you never save.

## A. Moving a draft model to the design model

1. **Find the draft model:** the project's unsaved document (`doc.isSaved` is False). If it isn't clear which, ask.
2. **Read its units** and tell the user which they are, so they can change them before saving (Document Settings → Units in Fusion's browser).
3. **Run the check** from the `core` skill (R-15). If it fails, report each failure and send the model back to Concept (`/fusion-workshop:concept`) to fix. Go no further.
4. **Ask the user to save it in Fusion,** and suggest a name: the piece in a few words, lowercase with dashes, such as `reid-sofa-base`. Say it is now their design model, version 1. Never save it yourself. Wait.
5. **Confirm:** read `doc.isSaved` and `doc.dataFile.versionNumber`. If it isn't saved, say so and ask again.
6. **Write the check** to `prototype/` as the `core` skill describes, now that the model has a name.

## B. Changing a design model

For each change the user asks for ("add a stretcher", "add a shelf"):

1. **Look for the user's own edits first.** Compare the model's timeline and parameters with what you last built or reported. Show the user any edit they made in Fusion that your change would replace, and ask before replacing it. If you can't tell what changed, say so rather than guess.
2. **Edit step by step,** feature by feature, in the `core` skill's timeline order. Never wipe and rebuild a design model.
3. **Check after every change** (R-15) and report: rebuild errors, sketches not fully constrained, parts not tied to the layout, the size limits. Say what wasn't checked. Write the check to `prototype/` as the `core` skill describes.
4. **Remind the user to save** in Fusion when they are happy. Never save for them.

## Never

- Save or close the model.
- Rebuild a design model from scratch.
- Change a document that isn't the project's draft model or design model.

## Next

When the user is happy with the design model, point to Production: `/fusion-workshop:production`.
