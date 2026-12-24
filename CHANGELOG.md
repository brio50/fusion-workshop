# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.1] - 2026-12-24

### Fixed

- The `[0.1.0]` link in this changelog now points to the release's tag, `0.1.0`.

## [0.1.0] - 2026-12-24

### Added

- **The plugin:** a Claude Code plugin and marketplace, both named `fusion-workshop`, installed with `claude plugin marketplace add brio50/fusion-workshop` and `claude plugin install fusion-workshop@fusion-workshop`.
- **The Fusion connection:** the plugin declares Autodesk's Fusion MCP Server as `autodesk-fusion`, at Fusion's default address `http://127.0.0.1:27182/mcp`; a project can set another with `FUSION_MCP_URL`.
- **The `core` skill:** the rules for any work in Fusion through that server, each fact marked with its source (Autodesk's API docs, the server's tool descriptions, Autodesk Help, Claude Code's docs, or observed in Fusion with a date).
  - Ground rules: never save, close or open a document unless the user asks; never spend the user's AI allowance; ask one question at a time; report only what was checked.
  - Connecting: what to ask the user when a call fails, and the settings every changing script checks first (Z up, no command dialog open).
  - The server's tools, their options and their pitfalls.
  - The project folder, one folder per phase: `concept/` (everything the concept comes from), `prototype/` (the latest check) and `production/` (the parts list).
  - The phases (Concept, Prototype, Production) and their outputs: the draft model (unsaved), the design model (saved) and the parts list. Fusion is the only record; Claude may rebuild a draft model but changes a design model step by step, and never saves.
  - Units from each model, and the `rounding` setting: coarse (1/8" or 2 mm), standard (1/16" or 1 mm) or fine (1/32" or 0.5 mm).
  - How a model is organised: a Parametric design with Hybrid intent, main sizes as user parameters, fully constrained sketches, one component per part, copies by joints, rows by patterns, hardware (`Hardware: ...`) and see-through reference shapes (`Reference: ...`) in the look the brief names, a physical material from Fusion's library for each part (the brief's wood, or Wood; Steel or Brass for hardware), and the timeline order.
  - Script conventions, and the check after every change and before a draft model becomes the design model: rebuild errors, constraints, layout, size limits (on the parts only, and only those the user gave), every item of the brief's requirements, and screenshots. Each check of a design model is written to `prototype/<model name>-check.md`, with a 3D view of the model, `prototype/<model name>-3d.html`, or its screenshots if the view can't be written.
- **The three commands,** each a skill that builds on `core`: `/fusion-workshop:concept` works from the project's brief (`concept/brief.md`: intent, requirements, design), writing it with the user by asking questions if there is none, then drafts and rebuilds the draft model; `/fusion-workshop:prototype` moves it to the design model once it passes the check and the user saves it, under a name Claude suggests, then changes it step by step; `/fusion-workshop:production` writes the parts list to `production/<model name>-parts.csv`. Claude can run any of them itself.
- **The 3D view:** `skills/core/viewer.py` writes one HTML file from inside Fusion, standard library only, that opens in any web browser, offline: turn, zoom and pan; Iso, Front, Side, Top and Bottom views; shaded, shaded with edges, hidden line and wireframe; perspective or orthographic; reference shapes see-through and switchable; colours from the model's appearances; a link to the plugin's repo. It draws the design model named in the call, whichever document is active, and its page is `skills/core/viewer.html`.
- **The `rounding` setting:** a plugin option, `coarse`, `standard` (default) or `fine`. Sizes round up to the next step.
- **Fusion tests** in `tests/fusion/`, run inside Fusion through the server: units, rounding, the grain read, the layout test, the parts list, the 3D view and materials.
- **Docs:** the user-facing specification in `docs/`, published as the plugin's homepage.

[0.1.1]: https://github.com/brio50/fusion-workshop/releases/tag/0.1.1
[0.1.0]: https://github.com/brio50/fusion-workshop/releases/tag/0.1.0
