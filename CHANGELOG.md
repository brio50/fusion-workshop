# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

The first release will be 0.1.0.

### Added

- **The plugin:** a Claude Code plugin and marketplace, both named `fusion-workshop`, installed with `claude plugin marketplace add brio50/fusion-workshop` and `claude plugin install fusion-workshop@fusion-workshop`.
- **The Fusion connection:** the plugin declares Autodesk's Fusion MCP Server as `autodesk-fusion`, at Fusion's default address `http://127.0.0.1:27182/mcp`; a project can set another with `FUSION_MCP_URL`.
- **The `core` skill:** the rules for any work in Fusion through that server, each fact marked with its source (Autodesk's API docs, the server's tool descriptions, Autodesk Help, or observed in Fusion with a date).
  - Ground rules: never save, close or open a document unless the user asks; never spend the user's AI allowance; report only what was checked.
  - Connecting: what to ask the user when a call fails, and the settings every changing script checks first (Z up, no command dialog open).
  - The server's tools, their options and their pitfalls.
  - How a design is organised: Fusion as the source of truth, the project and prototype markers, a Parametric design with Hybrid intent, key sizes as user parameters, fully constrained sketches, one component per part, copies by joints, rows by patterns, edges picked by rule, and the timeline order.
  - Script conventions, and the checks after every change: timeline health, constraints, fit, the bill of materials, and screenshots.
- **Docs:** the user-facing specification in `docs/`, published as the plugin's homepage.

[Unreleased]: https://github.com/brio50/fusion-workshop/commits/main
