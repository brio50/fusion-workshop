---
title: Setup
nav_order: 2
---

# Setup

> The plugin isn't published yet. These are the steps it will need.

## Install
- **Autodesk Fusion,** the desktop app. A Personal licence is enough.
- **Claude Code:** the terminal, desktop app or VS Code extension.
- **Git (optional):** without it, Fusion's version history is the only record.

## Set up Fusion once
1. Preferences → General → API: turn on **Fusion MCP Server**.
2. Preferences → General: set **Default modeling orientation** to **Z up**.
3. Keep a design open while working; Claude can only reach Fusion then.

## Add the plugin to a project
In the project folder:

```bash
claude plugin marketplace add brio50/fusion-workshop
claude plugin install fusion-workshop@fusion-workshop --scope project
```

Until the plugin is published, add the marketplace from a local clone instead: `claude plugin marketplace add <path to a fusion-workshop clone>`.

## Units and rounding
Units come from each model, so they can differ by project. Rounding is a plugin setting, so it applies to all of the designer's projects: Claude Code keeps plugin settings per user, not per project.

- **Units:** inches or millimetres, from the model's own setting (Document Settings → Units in Fusion's browser). Set them before saving the draft model as the design model, in the [Prototype](workflow/prototype.md) phase.
- **Rounding:** the plugin's `rounding` setting. It is `standard` until changed: run `/config` in Claude Code, or add `--config rounding=fine` (or `coarse`) to the install command.

| `rounding` | Inches | Millimetres |
|---|---|---|
| `coarse` | 1/8" | 2 mm |
| `standard` (default) | 1/16" | 1 mm |
| `fine` | 1/32" | 0.5 mm |

Claude reads the model's units and uses the matching column: with `standard`, an inch model rounds up to the next 1/16" and a metric model to the next 1 mm. Sizes always round up, never down: 3.53" becomes 3-9/16". A size already on a step, such as 3/4", stays. The sizes Claude enters and the sizes it reports, the parts list included, are rounded. A size the model works out from other sizes, such as a leg spacing that follows from the width, stays exact in Fusion and is rounded only when shown, so the sizes stay linked.

Next: [Workflow](workflow/index.md).
