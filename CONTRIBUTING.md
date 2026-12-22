# Contributing

This file is for **developers** changing the plugin or its docs. To use the plugin, read the [docs](docs/index.md). Notes for Claude and other agents are in [CLAUDE.md](CLAUDE.md).

## Preview the docs locally
The docs in [`docs/`](docs/) are published to GitHub Pages by [.github/workflows/pages.yml](.github/workflows/pages.yml). To check a change before you push it, build and serve the site locally.

The one dependency is [Docker Desktop](https://www.docker.com/products/docker-desktop/). It is only for working on the docs; using the plugin doesn't need it.

In VS Code, start Docker, then run **Terminal → Run Task… → Preview docs** and open http://localhost:4000/fusion-workshop/. It builds with GitHub's own Pages builder, so the result matches the published site. The build's "Failed to open TCP connection" warnings are expected: the local build doesn't contact GitHub. The commands are in [.vscode/tasks.json](.vscode/tasks.json).

## Edit the Home diagram
The workflow diagram on Home is [docs/assets/images/workflow.drawio.svg](docs/assets/images/workflow.drawio.svg). It is a picture and the editable drawing in one file. To change it, open it in [draw.io Desktop](https://www.drawio.com/) (on macOS, `brew install --cask drawio`) and save. Like Docker, draw.io is only for working on the docs. The other diagrams are Mermaid, written in the pages themselves.
