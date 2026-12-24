# Project notes for Claude

fusion-workshop is a Claude Code plugin for designing woodworking projects in Autodesk Fusion through Autodesk's Fusion MCP Server. `docs/` is the user-facing specification, written before the plugin is built; where a skill and the docs disagree, the docs win. For the Fusion rules, read the `core` skill (`skills/core/SKILL.md`).

## One audience per file

**`README.md`, `CONTRIBUTING.md` and `CLAUDE.md` each have exactly one audience and one purpose. Before writing anything into one of them, check that it is for that file's audience. If it isn't, it goes in the right file.**

| File | Audience | Purpose | Never put in it |
|---|---|---|---|
| `README.md` | **Users** of the plugin | What the plugin is for, Home's workflow diagram (repeated on purpose), and a strong push to read the docs site, linking Setup, Workflow and Reference (owner, 2026-12-24). Its status is in `CHANGELOG.md`. The docs carry everything else, install steps included. | Setup for developers, tooling, previews, agent notes |
| `CONTRIBUTING.md` | **Developers** changing the plugin or its docs | How to work on the repo: tools, the docs preview, how to check a change. | User instructions (they go in `docs/`), agent-only rules |
| `CLAUDE.md` (this file) | **Agents** (Claude sessions) working in the repo | Where things live, status, open tasks, working rules and sources. | User or developer instructions; point to the file that has them instead |

The other files:
- `docs/` is the users' full documentation, published as the plugin's homepage.
- `CHANGELOG.md` records releases of the plugin and its skills, not repo plumbing (workflows, tasks). It follows Keep a Changelog 1.1.0 and SemVer, in the same shape as `../fusion-workshop-sofa-base/CHANGELOG.md`.
- All markdown uses nested sections (`##` → `###` → `####`), not long runs of sibling headings.

## Project

### Where things live

#### The plugin

- `.claude-plugin/plugin.json`: the plugin `fusion-workshop`, version `0.1.0`, homepage `https://brio50.github.io/fusion-workshop/`.
- `.claude-plugin/marketplace.json`: a marketplace, also named `fusion-workshop`, listing this repo (`source: "./"`) as its one plugin.
- `.mcp.json`: declares `autodesk-fusion` at `${FUSION_MCP_URL:-http://127.0.0.1:27182/mcp}`.
- `skills/core/SKILL.md`: the `core` skill, the rules for any Fusion work.
- `skills/core/viewer.py`: writes the 3D view of a model, `prototype/<model name>-3d.html`, from inside Fusion (standard library only), loaded with exec as the `core` skill says, with `__file__` set so it finds `skills/core/viewer.html`, the page it fills in: plain WebGL, no library, its three placeholders (`__TITLE__`, `__INFO__`, `__MESH__`) filled by `str.replace`, no templating engine (owner, 2026-12-24). It comes first in `prototype/`; screenshots go there only if it fails (owner, 2026-12-23). `tests/fusion/test_viewer.py` checks it.
- `skills/concept/`, `skills/prototype/` and `skills/production/`: the three commands, each a skill that builds on `core`. Their Fusion facts were verified on 2026-12-22; what is left is in Open tasks.
- `tests/fusion/`: Fusion tests, Python run inside Fusion through the MCP server, one file per step. `common.py` holds the reference code for the layout test (`tied_occurrences`), the grain read (`measure_board`), rounding (`shop_size`) and the parts list (`parts_list`, `csv_text`), loaded before each step. How to run them is in `CONTRIBUTING.md`. Keep the skills' layout test, grain read, rounding and parts list in step with `common.py`.
- Install: `claude plugin marketplace add brio50/fusion-workshop`, then `claude plugin install fusion-workshop@fusion-workshop --scope project` (as in `docs/setup.md`). One step also works: `claude plugin install fusion-workshop --marketplace brio50/fusion-workshop`.
- `../fusion-workshop-sofa-base` (GitHub `brio50/fusion-workshop-sofa-base`, public) is the plugin's first example project. It uses this plugin, installed at project scope from a local marketplace, so a change to `core` or the manifests reaches it.

#### The docs site

- `docs/` is a Jekyll site with the just-the-docs theme (`remote_theme: just-the-docs/just-the-docs@v0.12.0`), published to GitHub Pages by `.github/workflows/pages.yml` (GitHub's starter workflow, source `./docs`).
- The pages follow the user's path: Home, Setup, Workflow (one page per phase: Concept → Prototype → Production), then Reference. Each top-level section's title matches its file or folder name (`setup.md` is Setup, `workflow/` is Workflow, `reference/` is Reference); keep it that way.
- The owner's design decisions for 0.1.0 (2026-12-20), kept deliberately simple; ask before adding back anything dropped:
  - Three phases, each one command: `/fusion-workshop:concept`, `prototype` and `production`. Each phase page says what the user does and what Claude does. One design model, no variants.
  - Checking is automatic, after every change, so there is no check command.
  - Terms (2026-12-22): Concept, Prototype and Production are the phases ("phase", not "stage", owner, 2026-12-24). Their outputs are the draft model (unsaved), the design model (saved) and the parts list. Say "model", not "design", in the docs, except for Fusion's own names (a Fusion design, Document Settings). The Prototype phase is the gate: Claude may rebuild a draft model from scratch, but edits the design model step by step and keeps the user's own edits. Claude never saves; the user does.
  - The brief (owner, 2026-12-22): `concept/brief.md`, with three headings: Intent (purpose and embedded pictures), Requirements (a nested list of requirements ("shall") and objectives ("should"), numbered as a hierarchy (R-1, R-1.1), then the unknowns; owner, 2026-12-23: not "demands" and "wishes"; no source column: "shall" makes a requirement, "should" an objective; ids are a hierarchy, R-1 high-level with R-1.1, R-1.2 indented under it). and Design (drivers; parts and reference shapes if known). Claude offers to write it by asking questions one at a time. The check reports each requirement. The format came from fusion-workshop-sofa-base's brief and Pahl & Beitz's requirements list.
  - The plugin's own requirements (owner, 2026-12-23), `docs/reference/requirements.md`, are not a brief: one flat table of Id, Description and Verification (the tests in `tests/fusion/` that cover each), R-# with "shall", O-# with "should", not tiered.
  - The project folder has one folder per phase (owner, 2026-12-22): `concept/` holds everything the concept comes from (sketches, photos, AI art, product specs, measurements); `prototype/` holds the latest check of the design model, `<model name>-check.md`, with its screenshots, replaced on each check; `production/` holds the parts list. It replaced `shop/`.
  - Production writes the parts list to the project's `production/` folder as a CSV file. A cut list, drawings and assembly steps are shown on Home as not built yet. Falls short, or a later change, goes back to the Prototype phase.
  - Claude may run `/fusion-workshop:prototype` itself (not user-only); the gate holds because only the user saves.
  - The parts list (owner, 2026-12-22): `production/<model name>-parts.csv`, columns `kind`, `name`, `count`, `thickness`, `width`, `length`, `units`. Inch sizes are fractions with a dash, such as `3/4` and `1-1/2`, never decimals; metric sizes are millimetres. The length is the direction the board was extruded; with no readable extrusion, Claude asks instead of guessing. Hardware is the components named `Hardware: ...`. Reference shapes, the components named `Reference: ...` (owner, 2026-12-22), are see-through, tied to the layout, and left out of the parts list and the size limits. A failing check: the list is written only if the user says so, and starts with `check` rows naming what failed (R-18). A final `source` row gives the Fusion version (R-17).
  - README line 5, "in three phase workflow", stays as the owner wrote it (owner, 2026-12-24).
  - Decided on 2026-12-23: `coarse` rounding is 1/8" or 2 mm. `README.md` gets no install line, despite `claude plugin validate`'s advice: the install steps live in `docs/setup.md` only.
  - Fusion is the only record of the design: no `design.toml`, `params.toml` or `stock.toml`, no pull or push.
  - Units come from each Fusion design. Rounding is one plugin `userConfig` setting, `rounding`: `coarse` (1/8" or 2 mm), `standard` (1/16" or 1 mm) or `fine` (1/32" or 0.5 mm). Sizes round up to the next step, never down (owner, 2026-12-23). It can't be per project, because Claude Code keeps plugin settings in user or managed settings only.
  - Dropped: joinery, species, stock, cut lists, milling sizes, assembly, a limit on the number of parameters, and per-value source notes. Dropped on 2026-12-22: mirrored parts (handed parts are two components, each jointed to the layout) and chamfers or roundovers made by Claude.
- Use only what just-the-docs offers natively. No `_includes/`, custom CSS or JS, toggles or icons unless the owner asks. Images go in `docs/assets/images/`, the theme's own convention (just-the-docs v0.12.0 keeps its images there).
  - Navigation is front matter: `title`, `parent` and `nav_order`; each section's `index.md` is its parent page.
  - Mermaid is the theme's own (`mermaid.version` in `_config.yml`). Diagrams are `flowchart TD`, with no layout config.
  - The one exception is Home's workflow diagram, `docs/assets/images/workflow.drawio.svg`, drawn in draw.io because Mermaid couldn't lay it out symmetrically with upward return arrows (2026-12-22). It is the picture and the editable drawing in one file; Home shows it as a plain image, so the phase links are in the line under it.
    - Layout, kept mirrored: a centre column of "idea 💡" then the phases Concept → Prototype → Production (boxes). Between phases, the model on the left ("draft model 🖥️", "design model 🖥️") and the return on the right ("fails check", "falls short"), all the same pill shape; the models are solid, the returns dashed at 80% opacity (draw.io `opacity=80;textOpacity=80`) so they recede and don't read as outputs not built yet. Forward lines run down the left; return lines run up the right, with arrowheads pointing up on both segments. Loops "refine" and "iterate + check" on the phases' right sides. Below Production, one row of outputs: "parts list 📋" solid; "cut list 🪚", "drawings 📐" and "assembly steps 🔩" as dashed pills on dashed lines, because they aren't built yet.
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

- Version `0.1.0`, dated 2026-12-24 in `CHANGELOG.md` (owner, 2026-12-24), not yet tagged or pushed. The status is in `CHANGELOG.md`, not `README.md`.
- The first commit was made on 2026-12-22, on `main`, before the skill port; it isn't pushed. Remote `origin` is `https://github.com/brio50/fusion-workshop.git`, a public repo (checked 2026-12-24) with no commits yet. GitHub Pages is on, built by GitHub Actions (`build_type: workflow`), at `https://brio50.github.io/fusion-workshop/` (checked with `gh api repos/brio50/fusion-workshop/pages`, 2026-12-24); nothing is deployed yet.
- Checked on 2026-12-20, and again on 2026-12-22 before the first commit:
  - `claude plugin validate .` and `claude plugin validate .claude-plugin/marketplace.json` passed (Claude Code 2.1.330).
  - The docs built without errors through the task commands. After the docs cleanup on 2026-12-22, in a headless browser: all 11 pages loaded with the theme's CSS, all 11 internal links and the `#units-and-rounding` anchor resolved, the sidebar sections expanded, search returned results, tables rendered, all 5 Mermaid diagrams rendered with no errors, and Home's diagram links opened the phase pages.
  - The external links in the docs and repo files returned 200, except the github.com and github.io ones, which weren't checked.
- Checked through the Fusion MCP Server on 2026-12-22, in Fusion 2707.1.38 on a Personal licence, in a new unsaved scratch design that was then emptied. The results, with sources, are in `skills/core/SKILL.md` (Licence, Units, Rounding, The layout test) and `skills/production/SKILL.md` (Measuring a board). In short:
  - `fusionUnitsManager.distanceDisplayUnits` is the reliable units read. `defaultLengthUnits` followed the design too, but its text depends on a preference.
  - `Application.version` returned `2707.1.38`.
  - The grain read passed all 10 cases in `tests/fusion/test_grain_*.py`. A board sketched on its face reads with the extrusion as its length, as the docs say.
  - The layout test passed all 25 checks in `tests/fusion/test_layout_*.py`, checked against which parts really moved with the layout. As-built joints and rigid groups don't make a part follow, so they don't count as ties. Mirrored copies have no API link to their source, so a mirrored copy is reported as not tied.
- Checked on 2026-12-23 in the same Fusion: rounding passed 32 of 32 cases (`test_rounding.py`), and the parts list 10 of 10 (`test_parts_*.py`): inches and millimetres, `coarse`, `standard` and `fine`, rounding up. The 3D view passed 11 of 11 (`test_viewer.py`; 12 of 12 on 2026-12-24, after it stopped reading the active document), and was written for `../fusion-workshop-sofa-base`'s design model (35 bodies, about 415 KB). Nobody but the owner has seen a page drawn: Claude can't render WebGL here; a fake-browser test in Node (session scratchpad, not in the repo) found every view framing the whole model.
  - `${user_config.rounding}` is substituted into skill text, in the plugin installed from its marketplace too, when a value is saved. With none saved it is left unreplaced, and `claude plugin install` saves none ("1 userConfig option not yet set").
- The local run of 2026-12-23 in `../fusion-workshop-sofa-base` went through Concept, Prototype, a part-by-part comparison with the old design `reid-sofa-frame`, and Production; its design model is `reid-sofa-base`, and its outputs are committed there. It led to these fixes, checked on 2026-12-24 in Fusion 2707.1.38:
  - The 3D view finds the design model by name among the open documents instead of drawing the active one: `test_viewer.py` passed 12 of 12, and on `reid-sofa-base`, with another document active, it wrote the same data as before.
  - The 3D view's page moved from a Python string to `skills/core/viewer.html`; the page written is byte-for-byte the same.
  - Materials: every body in `reid-sofa-base` was Steel, Fusion's default, so weights were about 12.5 times too heavy. The core skill now gives each part a library material (R-20), and `test_material_*.py` passed 21 of 21. `reid-sofa-base` itself still has Steel under a Walnut appearance until it's next edited.
  - The problems from the run that aren't fixed become GitHub issues (Open tasks, step 2).
- Not yet tested: installing the plugin from GitHub, and the Pages workflow on GitHub.

## Open tasks

Remove each item when it's done, in order. The GitHub issues are opened before this branch is merged to `main` (owner, 2026-12-24).

1. **Push,** once the owner approves: `main` first, so the empty repo takes it as its default branch, then `verify-in-fusion`. Pages is already on (2026-12-24). Then check the first workflow run.
2. **Open the GitHub issues, before merging** (owner, 2026-12-24). Opened on 2026-12-24: #1, verifying units and sizes changed in Fusion's own dialogs; #2, #3 and #4, the Production outputs not built yet (cut list, drawings, assembly steps). The problems from the 2026-12-23 run, kept only in that session, were recovered on 2026-12-24 from its record (`~/.claude/projects/-Users-brio-Git-reid-sofa-frame/88e96b74-*.jsonl`, the compaction summary's section 9 and the owner's messages), and settled the same day; the owner's rule (2026-12-24): fix only what is truly a problem, with an undeniable reason (Fusion practice, parameter-driven design, colour), and keep it simple. None needs an issue, so this step is done:
   - Fixed, a line or two each in the skills and docs: the two "Untitled" tabs (say which is the draft); emptying a draft model before a rebuild; a failed script is rolled back, and `allJoints` and `project2` return vectors (both observed 2026-12-24); size limits cover the parts only, and only those the user gave; a reference shape's look comes from the brief; big files in `concept/` are read in parts or searched; every brief item is reported, high-level ones included; Prototype suggests a save name; one question at a time; the check says where to change sizes. Materials were fixed earlier (R-20).
   - Dropped as not worth the complexity: script code hidden by `exec` (only the plugin's own viewer runs that way); screenshot directions and joint symbols (the 3D view replaced screenshots for the designer); rotated copies and hidden handedness (joints already handled it); a rule for hardware size sources ("never invent a size" covers it); shipped reference code for the check.
3. **Pull request** from `verify-in-fusion` to `main`, merged only once step 2 is done. Merging deploys the docs: then check `https://brio50.github.io/fusion-workshop/`.
4. **Test installing** with both install forms, from GitHub. Then move `fusion-workshop-sofa-base` from the local marketplace to the GitHub one, and update its README's install step. Remove the local-clone line from `docs/setup.md`.
5. **Release 0.1.0:** `CHANGELOG.md` already has `[0.1.0] - 2026-12-24` and its link (owner, 2026-12-24). Left: tag `v0.1.0`, and update the date if the release is later.

## Working rules

### Keep it simple

- Fix only what is truly a problem, with an undeniable reason: Fusion practice, parameter-driven design, or appearance and colour for viewing (owner, 2026-12-24). The plugin is for personal projects; the average woodworker or designer needs less machinery than Claude tends to build. Prefer a sentence in a skill to new code.

### Writing

- Third person in everything written in this repo (owner, 2026-12-24): the reader of the docs and README is "the designer", whoever designs the piece with Claude (the builder may be someone else, "the shop"), never "you", "one" or "the woodworker". Claude is "Claude". This covers the files people read (README, docs, CONTRIBUTING, CHANGELOG); the skills are instructions to Claude, so there "you" is Claude and "the user" is the designer.

### Before reporting a change

1. A plugin or skill change: `claude plugin validate .` must pass.
2. A change to a skill's Fusion facts, the layout test, the grain read, rounding or the parts list: run the matching tests in `tests/fusion/` (see `CONTRIBUTING.md`), after a Fusion update too, and report their PASS and FAIL lines. They run only in the scratch design that `open_scratch.py` creates. They write `tests/fusion/results/<Fusion version>/`; on a new Fusion version, `diff -r` it against the last one, and once it passes, update the version named in the core skill's "The Fusion version".
3. A docs change: run the docs preview, then look at the changed pages. Tables must render as tables and diagrams as diagrams.
4. Keep `CHANGELOG.md` in step. Until `v0.1.0` is tagged, `[0.1.0]` has only `Added` and describes the plugin as it is now: rewrite the list instead of adding history entries. Its headings match `../fusion-workshop-sofa-base/CHANGELOG.md` (owner, 2026-12-24).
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
