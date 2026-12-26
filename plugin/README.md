# fusion-workshop

A Claude Code plugin for designing woodworking projects in Autodesk Fusion: parametric, fully constrained models resized by changing a few parameters, and a parts list for the shop.

**Before a first project, read the [fusion-workshop docs](https://brio50.github.io/fusion-workshop/),** which cover setup and each phase of the workflow.

## Commands

- `/fusion-workshop:concept`: drafts an unsaved Fusion model from the project's brief.
- `/fusion-workshop:prototype`: turns the saved draft into the design model, then changes and checks it step by step.
- `/fusion-workshop:production`: writes the parts list, a CSV file.

## What It Runs and Connects To

- **Autodesk's Fusion MCP Server,** which is part of Fusion and runs on the designer's own computer. The `fusion_mcp_url` setting holds its address.
- **Python scripts that Claude writes and runs inside Fusion** through that server, to build, measure and check the model. Claude never saves the model; the designer does.
- **`viewer.py`,** run inside Fusion the same way. It writes the model's 3D view as one HTML file in the project folder, which opens in a web browser with no internet.

The plugin collects no data and contacts no other service.
