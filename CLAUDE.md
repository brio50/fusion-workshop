# Project notes for Claude

fusion-workshop is a Claude Code plugin for designing woodworking projects in Autodesk Fusion through Autodesk's Fusion MCP Server. `docs/` is the user-facing specification, written before the plugin is built; where a skill and the docs disagree, the docs win. For the Fusion rules, read the `core` skill (`skills/core/SKILL.md`).

## One audience per file

**`README.md`, `CONTRIBUTING.md` and `CLAUDE.md` each have exactly one audience and one purpose. Before writing anything into one of them, check that it is for that file's audience. If it isn't, it goes in the right file.**

| File | Audience | Purpose | Never put in it |
|---|---|---|---|
| `README.md` | **Users** of the plugin | What the plugin is for, its status, and a link to `docs/`. The bare minimum; the docs carry everything else, install steps included. | Setup for developers, tooling, previews, agent notes |
| `CONTRIBUTING.md` | **Developers** changing the plugin or its docs | How to work on the repo: tools, the docs preview, how to check a change. | User instructions (they go in `docs/`), agent-only rules |
| `CLAUDE.md` (this file) | **Agents** (Claude sessions) working in the repo | Where things live, status, open tasks, working rules and sources. | User or developer instructions; point to the file that has them instead |

The other files:
- `docs/` is the users' full documentation, published as the plugin's homepage.
- `CHANGELOG.md` records releases of the plugin and its skills, not repo plumbing (workflows, tasks). It follows Keep a Changelog 1.1.0 and SemVer, in the same shape as `../reid-sofa-frame/CHANGELOG.md`.
- All markdown uses nested sections (`##` → `###` → `####`), not long runs of sibling headings.

## Project

### Where things live

#### The plugin

- `.claude-plugin/plugin.json`: the plugin `fusion-workshop`, version `0.1.0`, homepage `https://brio50.github.io/fusion-workshop/`.
- `.claude-plugin/marketplace.json`: a marketplace, also named `fusion-workshop`, listing this repo (`source: "./"`) as its one plugin.
- `.mcp.json`: declares `autodesk-fusion` at `${FUSION_MCP_URL:-http://127.0.0.1:27182/mcp}`.
- `skills/core/SKILL.md`: the `core` skill, the rules for any Fusion work.
- `skills/core/viewer.py`: writes the 3D view of a model, `prototype/<model name>-3d.html`, from inside Fusion (standard library only), loaded with exec as the `core` skill says. The page is plain WebGL, no library. It comes first in `prototype/`; screenshots go there only if it fails (owner, 2026-12-23). `tests/fusion/test_viewer.py` checks it.
- `skills/concept/`, `skills/prototype/` and `skills/production/`: the three commands, each a skill that builds on `core`. Their Fusion facts were verified on 2026-12-22; what is left is in Open tasks.
- `tests/fusion/`: Fusion tests, Python run inside Fusion through the MCP server, one file per step. `common.py` holds the reference code for the layout test (`tied_occurrences`), the grain read (`measure_board`), rounding (`shop_size`) and the parts list (`parts_list`, `csv_text`), loaded before each step. How to run them is in `CONTRIBUTING.md`. Keep the skills' layout test, grain read, rounding and parts list in step with `common.py`.
- Install: `claude plugin marketplace add brio50/fusion-workshop`, then `claude plugin install fusion-workshop@fusion-workshop --scope project` (as in `docs/setup.md`). One step also works: `claude plugin install fusion-workshop --marketplace brio50/fusion-workshop`.
- `../reid-sofa-frame` uses this plugin, installed at project scope from a local marketplace, and builds its own `fusion-mcp` skill on `core`. A change to `core` or the manifests reaches it.

#### The docs site

- `docs/` is a Jekyll site with the just-the-docs theme (`remote_theme: just-the-docs/just-the-docs@v0.12.0`), published to GitHub Pages by `.github/workflows/pages.yml` (GitHub's starter workflow, source `./docs`).
- The pages follow the user's path: Home, Setup, Workflow (one page per stage: Concept → Prototype → Production), then Reference. Each top-level section's title matches its file or folder name (`setup.md` is Setup, `workflow/` is Workflow, `reference/` is Reference); keep it that way.
- The owner's design decisions for 0.1.0 (2026-12-20), kept deliberately simple; ask before adding back anything dropped:
  - Three stages, each one command: `/fusion-workshop:concept`, `prototype` and `production`. Each stage page says what the user does and what Claude does. One design model, no variants.
  - Checking is automatic, after every change, so there is no check command.
  - Terms (2026-12-22): Concept, Prototype and Production are the stages. Their outputs are the draft model (unsaved), the design model (saved) and the parts list. Say "model", not "design", in the docs, except for Fusion's own names (a Fusion design, Document Settings). The Prototype stage is the gate: Claude may rebuild a draft model from scratch, but edits the design model step by step and keeps the user's own edits. Claude never saves; the user does.
  - The brief (owner, 2026-12-22): `concept/brief.md`, with three headings: Intent (purpose and embedded pictures), Requirements (a nested list of requirements ("shall") and objectives ("should"), numbered as a hierarchy (R-1, R-1.1), then the unknowns; owner, 2026-12-23: not "demands" and "wishes"; no source column: "shall" makes a requirement, "should" an objective; ids are a hierarchy, R-1 high-level with R-1.1, R-1.2 indented under it). and Design (drivers; parts and reference shapes if known). Claude offers to write it by asking questions one at a time. The check reports each requirement. The format came from reid-sofa-frame's brief and Pahl & Beitz's requirements list.
  - The plugin's own requirements (owner, 2026-12-23), `docs/reference/requirements.md`, are not a brief: one flat table of Id, Description and Verification (the tests in `tests/fusion/` that cover each), R-# with "shall", O-# with "should", not tiered.
  - The project folder has one folder per stage (owner, 2026-12-22): `concept/` holds everything the concept comes from (sketches, photos, AI art, product specs, measurements); `prototype/` holds the latest check of the design model, `<model name>-check.md`, with its screenshots, replaced on each check; `production/` holds the parts list. It replaced `shop/`.
  - Production writes the parts list to the project's `production/` folder as a CSV file. A cut list, drawings and assembly steps are shown on Home as not built yet. Falls short, or a later change, goes back to the Prototype stage.
  - Claude may run `/fusion-workshop:prototype` itself (not user-only); the gate holds because only the user saves.
  - The parts list (owner, 2026-12-22): `production/<model name>-parts.csv`, columns `kind`, `name`, `count`, `thickness`, `width`, `length`, `units`. Inch sizes are fractions with a dash, such as `3/4` and `1-1/2`, never decimals; metric sizes are millimetres. The length is the direction the board was extruded; with no readable extrusion, Claude asks instead of guessing. Hardware is the components named `Hardware: ...`. Reference shapes, the components named `Reference: ...` (owner, 2026-12-22), are see-through, tied to the layout, and left out of the parts list and the size limits. A failing check: the list is written only if the user says so, and starts with `check` rows naming what failed (R-18). A final `source` row gives the Fusion version (R-17).
  - Decided on 2026-12-23: `coarse` rounding is 1/8" or 2 mm. `README.md` gets no install line, despite `claude plugin validate`'s advice: the install steps live in `docs/setup.md` only.
  - Fusion is the only record of the design: no `design.toml`, `params.toml` or `stock.toml`, no pull or push.
  - Units come from each Fusion design. Rounding is one plugin `userConfig` setting, `rounding`: `coarse` (1/8" or 2 mm), `standard` (1/16" or 1 mm) or `fine` (1/32" or 0.5 mm). Sizes round up to the next step, never down (owner, 2026-12-23). It can't be per project, because Claude Code keeps plugin settings in user or managed settings only.
  - Dropped: joinery, species, stock, cut lists, milling sizes, assembly, a limit on the number of parameters, and per-value source notes. Dropped on 2026-12-22: mirrored parts (handed parts are two components, each jointed to the layout) and chamfers or roundovers made by Claude.
- Use only what just-the-docs offers natively. No `_includes/`, custom CSS or JS, toggles or icons unless the owner asks. Images go in `docs/assets/images/`, the theme's own convention (just-the-docs v0.12.0 keeps its images there).
  - Navigation is front matter: `title`, `parent` and `nav_order`; each section's `index.md` is its parent page.
  - Mermaid is the theme's own (`mermaid.version` in `_config.yml`). Diagrams are `flowchart TD`, with no layout config.
  - The one exception is Home's workflow diagram, `docs/assets/images/workflow.drawio.svg`, drawn in draw.io because Mermaid couldn't lay it out symmetrically with upward return arrows (2026-12-22). It is the picture and the editable drawing in one file; Home shows it as a plain image, so the stage links are in the line under it.
    - Layout, kept mirrored: a centre column of "idea 💡" then the stages Concept → Prototype → Production (boxes). Between stages, the model on the left ("draft model 🖥️", "design model 🖥️") and the return on the right ("fails check", "falls short"), all the same pill shape; the models are solid, the returns dashed at 80% opacity (draw.io `opacity=80;textOpacity=80`) so they recede and don't read as outputs not built yet. Forward lines run down the left; return lines run up the right, with arrowheads pointing up on both segments. Loops "refine" and "iterate + check" on the stages' right sides. Below Production, one row of outputs: "parts list 📋" solid; "cut list 🪚", "drawings 📐" and "assembly steps 🔩" as dashed pills on dashed lines, because they aren't built yet.
    - The owner restyled it in draw.io on 2026-12-22 (colours, Title Case labels, 🖥️ for the models). Change it by editing that file, in draw.io or as text inside it; never regenerate it from scratch, or those edits are lost.
    - Edit it in draw.io Desktop and save, as `CONTRIBUTING.md` says. Export from the command line with `drawio -x -f svg -e -b 10 --embed-svg-fonts false`: `-e` keeps the drawing in the SVG, and without embedded fonts the file stays small (Arial is used).

  - Leave a blank line between a heading and a table: without it, kramdown prints the table as a paragraph of text.
- Link pages by their `.md` path; the build turns them into `.html` links.
- Local preview: the "Preview docs" task in `.vscode/tasks.json` runs GitHub's own builder image (`ghcr.io/actions/jekyll-build-pages:v1.0.13`, the image the workflow uses) in Docker, then serves `docs/_site` at `http://localhost:4000/fusion-workshop/`. Without VS Code, run the same `docker` commands from the task's `args`.
  - It never contacts GitHub's API: `--add-host api.github.com:127.0.0.1` makes the builder's GitHub lookups fail at once. The three "Failed to open TCP connection" warnings are expected. Without it, the build stops with `401 Bad credentials`, because the image sets an empty `JEKYLL_GITHUB_TOKEN` when no token is passed.
  - `-e PAGES_ENV=dotcom` makes links come out under `/fusion-workshop/`, as on GitHub; without it they come out under `/pages/brio50/fusion-workshop/`.
  - The theme is still downloaded from GitHub on each build, because of `remote_theme`.
  - Docker is a dev-only dependency. Keep it out of the user requirements in `docs/index.md` and `docs/reference/requirements.md`.
- `docs/_site/` is build output and git-ignored.

### Status

- Status: planning. Version `0.1.0`, unreleased.
- The first commit was made on 2026-12-22, on `main`, before the skill port; it isn't pushed. Remote `origin` is `https://github.com/brio50/fusion-workshop.git`, a private repo with no commits yet. GitHub Pages isn't enabled.
- Checked on 2026-12-20, and again on 2026-12-22 before the first commit:
  - `claude plugin validate .` and `claude plugin validate .claude-plugin/marketplace.json` passed (Claude Code 2.1.330).
  - The docs built without errors through the task commands. After the docs cleanup on 2026-12-22, in a headless browser: all 11 pages loaded with the theme's CSS, all 11 internal links and the `#units-and-rounding` anchor resolved, the sidebar sections expanded, search returned results, tables rendered, all 5 Mermaid diagrams rendered with no errors, and Home's diagram links opened the stage pages.
  - The external links in the docs and repo files returned 200, except the github.com and github.io ones, which weren't checked.
- Checked through the Fusion MCP Server on 2026-12-22, in Fusion 2707.1.38 on a Personal licence, in a new unsaved scratch design that was then emptied. The results, with sources, are in `skills/core/SKILL.md` (Licence, Units, Rounding, The layout test) and `skills/production/SKILL.md` (Measuring a board). In short:
  - `fusionUnitsManager.distanceDisplayUnits` is the reliable units read. `defaultLengthUnits` followed the design too, but its text depends on a preference.
  - `Application.version` returned `2707.1.38`.
  - The grain read passed all 10 cases in `tests/fusion/test_grain_*.py`. A board sketched on its face reads with the extrusion as its length, as the docs say.
  - The layout test passed all 25 checks in `tests/fusion/test_layout_*.py`, checked against which parts really moved with the layout. As-built joints and rigid groups don't make a part follow, so they don't count as ties. Mirrored copies have no API link to their source, so a mirrored copy is reported as not tied.
- Checked on 2026-12-23 in the same Fusion: rounding passed 32 of 32 cases (`test_rounding.py`), and the parts list 10 of 10 (`test_parts_*.py`): inches and millimetres, `coarse`, `standard` and `fine`, rounding up. The 3D view passed 11 of 11 (`test_viewer.py`), and was written for `../reid-sofa-frame`'s design model (35 bodies, about 415 KB). Nobody but the owner has seen a page drawn: Claude can't render WebGL here; a fake-browser test in Node (session scratchpad, not in the repo) found every view framing the whole model.
  - `${user_config.rounding}` is substituted into skill text, in the plugin installed from its marketplace too, when a value is saved. With none saved it is left unreplaced, and `claude plugin install` saves none ("1 userConfig option not yet set").
- Not yet tested: installing the plugin from GitHub, and the Pages workflow on GitHub.

## Open tasks

Remove each item when it's done. In order: nothing is pushed until step 1 works (owner, 2026-12-23).

1. **Run the workflow locally in `../reid-sofa-frame`** (branch `migrate-to-fusion-workshop`), with this repo on `verify-in-fusion`:
   1. `/fusion-workshop:concept` from its `concept/brief.md`. The insert positions are placeholders.
   2. The owner saves the draft model under a new name; record it in reid's `CLAUDE.md`.
   3. `/fusion-workshop:prototype`: the check writes `prototype/<model name>-check.md`, reporting each R- and O- item of the brief.
   4. Compare the new design model with the old saved design `reid-sofa-frame`, part by part (size and position). Read the old one only, and only when the owner opens it.
   5. `/fusion-workshop:production`: the parts list in `production/`.
   6. Fix what the run shows here, on `verify-in-fusion`, with tests where possible.
2. **Still to verify, left from the 2026-12-22 checks:** units changed through Fusion's Document Settings → Units dialog (only the API setter was used; needs a person at the dialog). The layout and grain tests ran only through the API, not with sizes changed in Fusion's own dialogs. The owner can do both during step 1.
3. **A GitHub issue and pull request for each branch,** once step 1 works and the owner approves pushing.
4. **Make the repo public** at that push (decided 2026-12-23): GitHub Pages on a private repo needs a paid GitHub plan, and while it's private, the docs' links to this repo and to `reid-sofa-frame` fail for other readers.
5. **Push and turn on Pages:** in the repo's Settings → Pages, set the source to GitHub Actions. Then check the first workflow run and `https://brio50.github.io/fusion-workshop/`.
6. **Test installing** with both install forms, from GitHub. Then move `reid-sofa-frame` from the local marketplace to the GitHub one, and update its README's install step.
7. **Release 0.1.0:** rename `[Unreleased]` to `[0.1.0] - <date>`, update the link at the bottom of `CHANGELOG.md`, and tag `v0.1.0`.

## Working rules

### Before reporting a change

1. A plugin or skill change: `claude plugin validate .` must pass.
2. A change to a skill's Fusion facts, the layout test, the grain read, rounding or the parts list: run the matching tests in `tests/fusion/` (see `CONTRIBUTING.md`), after a Fusion update too, and report their PASS and FAIL lines. They run only in the scratch design that `open_scratch.py` creates. They write `tests/fusion/results/<Fusion version>/`; on a new Fusion version, `diff -r` it against the last one, and once it passes, update the version named in the core skill's "The Fusion version".
3. A docs change: run the docs preview, then look at the changed pages. Tables must render as tables and diagrams as diagrams.
4. Keep `CHANGELOG.md` in step. Until 0.1.0 is released, `[Unreleased]` has only `Added` and describes the plugin as it is now: rewrite the list instead of adding history entries.
5. Update these notes and `CONTRIBUTING.md` if the layout changed, and strike done items from Open tasks.

### Git

- Commit and push only when the owner asks. Don't rewrite pushed history (no amend or force-push).
- Other Claude sessions may be editing this repo at the same time. Check `git status` and re-read a file before changing it.

### Dependencies

Keep them minimal. Using the plugin needs Fusion and Claude Code (Git optional). Working on the repo adds only Docker, for the docs preview, and draw.io Desktop, to edit the Home diagram: no Python, scripts or devcontainer. The one exception is `tests/fusion/`, which runs inside Fusion and installs nothing (see `CONTRIBUTING.md`).

### Sources

Every fact gets a named source and its credibility, as in the `core` skill's tags. Unverified claims are marked as such.

| Fact | Source | Credibility |
|---|---|---|
| Install syntax: `plugin@marketplace`, `--scope`, `--marketplace <source>`, `marketplace add <owner/repo>` | `claude plugin install --help` and `claude plugin marketplace add --help`, Claude Code 2.1.330 (2026-12-20) | Anthropic. Authoritative for that version |
| One-step `--marketplace` install needs Claude Code 2.1.275 or later | `claude plugin validate .` advice (2026-12-20) | Anthropic. Authoritative |
| The Pages workflow | `actions/starter-workflows`, `pages/jekyll-gh-pages.yml`; `actions/jekyll-build-pages` `action.yml` (image `v1.0.13`, `token` defaults to `github.token`) | GitHub. Authoritative |
| The empty-token 401 and the `PAGES_ENV` path behaviour | The image's `/entrypoint.sh` and the jekyll-github-metadata 2.16.1 and Octokit 4.25.1 source inside it, plus local builds (2026-12-20) | Read from source and observed |
| just-the-docs options: `remote_theme`, `mermaid.version`, `color_scheme`, `aux_links`, `header_custom.html` | just-the-docs v0.12.0 source: `_config.yml`, `_layouts/default.html`, `_includes/` | The theme's maintainers. Authoritative for that version |
| `${user_config.KEY}` is substituted in skill and agent content; `CLAUDE_PLUGIN_OPTION_<KEY>` goes only to hook processes, not the Bash tool | code.claude.com/docs `plugins-reference` (User configuration, Environment variables), read 2026-12-22; a test plugin run with `claude -p --plugin-dir`, Claude Code 2.1.330 | Anthropic. Authoritative; the test is observed |
| `pluginConfigs` is keyed by plugin ID, user or managed scope only | code.claude.com/docs `settings-reference#pluginconfigs`, read 2026-12-22 | Anthropic. Authoritative |
| Fusion API calls (units, version, extrude faces, oriented bounding box, joints, patterns, `project2`) | Fusion's API documentation through the server's `apiDocumentation` query, and tests in Fusion 2707.1.38 (2026-12-22) | Autodesk. Authoritative; the tests are observed |
| GitHub Pages on a private repo needs a paid plan | GitHub Docs on Pages availability; not re-checked this session | GitHub. Authoritative, but re-check before relying on it |
