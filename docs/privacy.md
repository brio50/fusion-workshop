---
title: Privacy
nav_order: 5
---

# Privacy

fusion-workshop has no server, account, analytics or tracking of its own. Its author receives no data from it.

## What the plugin uses
- **The Fusion model:** Claude reads and changes the open design through Autodesk's Fusion MCP Server. By default that server is on the designer's own computer, at `http://127.0.0.1:27182/mcp`.
- **The project folder:** Claude reads the brief and pictures in `concept/`, and writes the check, the 3D view and the parts list. The 3D view is one offline file.
- **Settings:** the rounding and the Fusion address, kept by Claude Code on the designer's computer.

## Where data goes
- **Anthropic:** what Claude reads, including model details, the brief and pictures, becomes part of the Claude conversation. [Anthropic's privacy policy](https://www.anthropic.com/legal/privacy) covers it.
- **Autodesk:** Fusion handles the designs saved in it. [Autodesk's privacy statement](https://www.autodesk.com/company/legal-notices-trademarks/privacy-statement) covers it.
- **Nowhere else:** the plugin sends data to no other service.

## How long it is kept
The plugin's files stay in the project folder until the designer deletes them. Anthropic and Autodesk keep data under their own policies.

## Questions
Open an issue on [GitHub](https://github.com/brio50/fusion-workshop/issues). Issues are public, so leave out private details.
