# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.4] - 2026-12-26

### Fixed

- Maple, Birch and Ash parts look like wood, not grey: Fusion's materials for them have no wood look of their own.
- Setting a part's material no longer brings up Fusion's "This appearance cannot be deleted" warning.
- The parameter check no longer reports a model as changed when it came back the same.
- The Concept skill's description is valid YAML.

### Changed

- The plugin is in its own folder, `plugin/`, so installing it no longer brings the docs and tests.
- The `rounding` setting is typed, not picked from a list, as Anthropic's plugin directory asks.

## [0.1.3] - 2026-12-26

### Added

- Claude's check tries every parameter, and reports any that changes nothing or breaks the model.

### Changed

- Ready for Anthropic's plugin directory: an icon, a privacy notice, and the Fusion MCP Server's address as a plugin setting, `fusion_mcp_url`, in place of the `FUSION_MCP_URL` environment variable.
- The docs are reorganised into a User Guide and a Developer Guide, with a new look in light and dark, which the 3D viewer shares.
- Claude never saves a design, even when asked: the designer does.

## [0.1.2] - 2026-12-24

### Added

- The docs show the example project's 3D view as a screenshot that opens it live in the browser, and the README links to it (`index.md`, `prototype.md`, `README.md`, `reid-sofa-3d-viewer.png`).
- A merge to main tags the newest version in the changelog and makes its release (`tag.yml`).

### Changed

- The docs leave out the theme's "This site uses Just the Docs" line (`nav_footer_custom.html`).

## [0.1.1] - 2026-12-24

### Added

- Pull requests check that the docs build (`pages.yml`).
- Pull requests lint the plugin's Python with ruff and its JavaScript with ESLint (`lint.yml`, `eslint.config.mjs`).

### Changed

- A redesigned 3D view: a header bar, a resizable components column, separate View and Display panels, buttons and arrow keys to move it without a mouse, and a Help box (`viewer.html`, `viewer.js`).
- The 3D view lists the model's components as Fusion's browser does, each shown or hidden, and draws each body as see-through as it is in Fusion; the colour key is gone (`viewer.py`, `viewer.js`).
- The 3D view's styles and script are their own files, put inline when the page is written (`viewer.css`, `viewer.js`, `viewer.py`).

## [0.1.0] - 2026-12-24

### Added

- The `fusion-workshop` plugin and marketplace, connected to Autodesk's Fusion MCP Server.
- Three commands, one per phase: `/fusion-workshop:concept`, `prototype` and `production`.
- The `core` skill: the rules Claude follows in Fusion, each with its source.
- The parts list, written as a CSV file.
- A 3D view of the model that opens in any web browser.
- The `rounding` setting: `coarse`, `standard` or `fine`.
- Tests that run inside Fusion.
- Docs, published as the plugin's homepage.

[0.1.4]: https://github.com/brio50/fusion-workshop/releases/tag/0.1.4
[0.1.3]: https://github.com/brio50/fusion-workshop/releases/tag/0.1.3
[0.1.2]: https://github.com/brio50/fusion-workshop/releases/tag/0.1.2
[0.1.1]: https://github.com/brio50/fusion-workshop/releases/tag/0.1.1
[0.1.0]: https://github.com/brio50/fusion-workshop/releases/tag/0.1.0
