# Contributing

This file is for **developers** changing the plugin or its docs. To use the plugin, read the [docs](docs/index.md). Notes for Claude and other agents are in [CLAUDE.md](CLAUDE.md).

## Preview the docs locally
The docs in [`docs/`](docs/) are published to GitHub Pages by [.github/workflows/pages.yml](.github/workflows/pages.yml). To check a change before pushing it, build and serve the site locally.

The one dependency is [Docker Desktop](https://www.docker.com/products/docker-desktop/). It is only for working on the docs; using the plugin doesn't need it.

In VS Code, start Docker, then run **Terminal → Run Task… → Preview docs** and open http://localhost:4000/fusion-workshop/. It builds with GitHub's own Pages builder, so the result matches the published site. The build's "Failed to open TCP connection" warnings are expected: the local build doesn't contact GitHub. The commands are in [.vscode/tasks.json](.vscode/tasks.json).

## Lint the code

Every pull request into `main` runs [.github/workflows/lint.yml](.github/workflows/lint.yml): [ruff](https://docs.astral.sh/ruff/) checks the Python and [ESLint](https://eslint.org/) the JavaScript in `plugin/skills/`, with the rules in [eslint.config.mjs](eslint.config.mjs). To run the same checks before pushing, with [uv](https://docs.astral.sh/uv/) and [Node](https://nodejs.org/) installed:

```sh
uvx ruff@0.17.8 check plugin/skills/
npx eslint@10.17.0 plugin/skills/
```

## Test the skills in Fusion
[`tests/fusion/`](tests/fusion/) holds tests for the Fusion facts the skills rely on: reading a model's units and the Fusion version, rounding, measuring a board along its grain, telling whether a part is tied to the layout, trying a model's parameters, writing the parts list, the 3D view of a model, and materials. They run inside Fusion, in Fusion's own Python, through the Fusion MCP Server, so they need nothing beyond Fusion with the server turned on (Preferences → General → API → "Fusion MCP Server").

Ask Claude, in a session in this repo, to run them. Each file is one step, run as its own call to the server's `script` tool, in this order:

| Step | File | What it does |
|---|---|---|
| 1 | `open_scratch.py` | Creates a new, unsaved design and tags it. Every other step refuses to run in any other document. |
| 2 | `test_units.py` | Units and version. |
| 3 | `test_grain_build.py`, then `test_grain_check.py` (read-only) | Builds boards, then measures them the production skill's way. |
| 4 | `cleanup.py` | Empties the scratch design. |
| 5 | `test_layout_build.py`, `test_layout_move.py`, then `test_layout_check.py` (read-only) | Builds one part per placement case, moves the layout, then compares what moved with the layout test. |
| 6 | `cleanup.py` | Empties it again. |
| 7 | `test_rounding.py` (read-only) | Rounds sizes the shop way, in inches and millimetres, `coarse`, `standard` and `fine`. |
| 8 | `test_parts_build.py`, `test_parts_check.py`, then `test_viewer.py` | Builds parts, a subassembly, hardware and a reference shape, then compares the parts list with hand-worked rows, then checks the 3D view of the same model. The checks set the units, so they aren't read-only. |
| 9 | `cleanup.py` | Empties it again. |
| 10 | `test_material_build.py`, then `test_material_check.py` (read-only) | Gives parts Walnut, Wood, Maple, Brass and Steel, some with an appearance set before or after, then compares each material, appearance and density with the library's. |
| 11 | `cleanup.py` | Empties it again. |
| 12 | `test_drive_build.py`, `test_drive_try.py`, then `test_drive_check.py` (read-only) | Builds a part whose parameters do and don't drive it, tries each one, then checks that Fusion undid the tries. `test_drive_try.py` always ends with an error; "undo on purpose" means it passed. |
| 13 | `cleanup.py` | Empties it again. |

Fusion runs a script from a string, with no file path, so each call is a short runner that loads `common.py` and then the step's file:

```python
def run(_context: str):
    d = '/path/to/fusion-workshop/tests/fusion/'
    step = 'test_units.py'
    ns = {'__name__': 'fusion_workshop_test', 'TEST_DIR': d, 'TEST_NAME': step}
    for f in ('common.py', step):
        exec(compile(open(d + f).read(), d + f, 'exec'), ns)
    ns['main']()
```

Run the build and check steps as separate calls: a position read in the same script as a change can be stale. Each check prints one `PASS` or `FAIL` line per case and a summary, and fails the call if any case failed. The tests never save or open a document. When they're done, close the Untitled scratch design and discard it, or ask Claude to.

### Compare Fusion versions
Each check also writes its lines, sorted, to `tests/fusion/results/<Fusion version>/<test>.txt`. Commit that folder with the change. After a Fusion update, run the tests again and compare the two versions' folders:

```sh
diff -r tests/fusion/results/2707.1.38 tests/fusion/results/<new version>
```

A line that changed is a Fusion behaviour that changed. The `core` skill names the version its Fusion facts were checked on; update it when the tests pass on a newer one.

## Edit the Home diagram
The workflow diagram on Home is [docs/assets/images/workflow.drawio.svg](docs/assets/images/workflow.drawio.svg). It is a picture and the editable drawing in one file. To change it, open it in [draw.io Desktop](https://www.drawio.com/) (on macOS, `brew install --cask drawio`) and save. Like Docker, draw.io is only for working on the docs. The other diagrams are Mermaid, written in the pages themselves.
