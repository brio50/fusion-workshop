# fusion-workshop

A Claude Code plugin for designing woodworking projects in Autodesk Fusion: parametric, fully constrained models resized by changing a few parameters, and a parts list for the shop.

It works through Autodesk's Fusion MCP Server, in three phase workflow: Concept, Prototype and Production.

![How it works: an idea goes through Concept, Prototype and Production to a parts list](docs/assets/images/workflow.drawio.svg)

## Read the Documentation First

**Before a first project, read the [fusion-workshop docs](https://brio50.github.io/fusion-workshop/).** This README is only the outline; the documentation holds this plugin's manual:

- **[Setup](https://brio50.github.io/fusion-workshop/setup.html):** installing the plugin, turning on the Fusion MCP Server, and choosing units and rounding.

- **[Workflow](https://brio50.github.io/fusion-workshop/workflow/):** what the designer does and what Claude does at each workflow phase, from idea to production artifacts.

- **[Reference](https://brio50.github.io/fusion-workshop/reference/):** the rules every model follows, the plugin's requirements, and its sources.

Each phase expects something from the designer, such as a brief, a save in Fusion, or a decision, so a few minutes in the docs first makes a first project go much more smoothly.

## Privacy

The plugin connects Claude to Fusion on the designer's own computer and writes its files into the project folder. It has no server, account or analytics of its own. The [privacy page](https://brio50.github.io/fusion-workshop/privacy.html) has the details.

## Example Project

[fusion-workshop-sofa-base](https://github.com/brio50/fusion-workshop-sofa-base) is the plugin's companion project: a solid-walnut  base for a sofa, taken through all three phases. Each phase's output is committed there: the brief in `concept/`, the design model's latest check and 3D view in `prototype/`, and the parts list in `production/`. Browsing it alongside the docs shows what each phase produces, and its [3D view](https://brio50.github.io/fusion-workshop-sofa-base/prototype/reid-sofa-base-3d.html) opens live in the browser.
