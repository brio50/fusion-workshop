# Project notes for Claude

fusion-workshop is a Claude Code plugin for designing woodworking projects in Autodesk Fusion through Autodesk's Fusion MCP Server. `docs/` is the user-facing specification; where a skill and the docs disagree, the docs win. For the Fusion rules, read the `core` skill (`plugin/skills/core/SKILL.md`).

## One audience per file

**Before writing into `README.md`, `CONTRIBUTING.md` or `CLAUDE.md`, check that the text is for that file's audience. If it isn't, it goes in the right file.**

| File | Audience | Purpose | Never put in it |
|---|---|---|---|
| `README.md` | **Users** | What the plugin is for, Home's workflow diagram (repeated on purpose), and a strong push to read the docs, linking Setup, Workflow and the Developer Guide. No install line: install steps live in `docs/user-guide/setup.md` only. | Developer setup, tooling, agent notes |
| `CONTRIBUTING.md` | **Developers** | How to work on the repo: tools, the docs preview, the Fusion tests. | User instructions, agent-only rules |
| `CLAUDE.md` | **Agents** | Where things live, status, working rules and sources. | User or developer instructions |

- `docs/` is the full documentation, published as the plugin's homepage: `user-guide/` for users, `developer-guide/` for developers, and `references.md` for both.
- `CHANGELOG.md` is a human-readable record of this repo's changes, one short line each. Keep a Changelog 1.1.0 and SemVer, in the same shape as `../fusion-workshop-sofa-base/CHANGELOG.md`.
- All markdown uses nested sections (`##` → `###` → `####`), not long runs of sibling headings.

## Project

### Where things live

- `plugin/`: the plugin, everything a designer installs and nothing else. Its own `README.md` says what it runs and connects to, as Anthropic's directory asks, and its `LICENSE.md` is a copy of the root's.
- `plugin/.claude-plugin/plugin.json`: the plugin `fusion-workshop`, its version, and its homepage `https://brio50.github.io/fusion-workshop/`.
- `.claude-plugin/marketplace.json`: a marketplace, also named `fusion-workshop`, listing `plugin/` (`source: "./plugin"`) as its one plugin.
- `plugin/.mcp.json`: declares `autodesk-fusion` at the plugin setting `fusion_mcp_url`, whose default is `http://127.0.0.1:27182/mcp`. Anthropic's directory refuses a literal `http://` address here, and accepts a setting only from an organization it has Verified.
- `plugin/skills/core/SKILL.md`: the rules for any Fusion work. `concept/`, `prototype/` and `production/` beside it: the three commands, each building on `core`.
- `plugin/skills/core/viewer.py`: writes the 3D view, `prototype/<model name>-3d.html`, from inside Fusion (standard library only). It is loaded with `exec` and `__file__` set, so it finds the page beside it: `viewer.html` (layout), `viewer.css` (styles) and `viewer.js` (the plain WebGL viewer). It puts the CSS and JS inline and fills the placeholders (`__TITLE__`, `__INFO__`, `__MESH__`) with `str.replace`, so the page written is one offline file. No templating engine, no framework. Screenshots go in `prototype/` only if the view fails.
- `tests/fusion/`: tests run inside Fusion through the MCP server, one file per step. `common.py` holds the reference code for the layout test, the parameter test, the grain read, rounding and the parts list; keep the skills in step with it.
- `.github/workflows/pages.yml`: builds `docs/` on every push and pull request to `main`, and deploys it on a push to `main`.
- `.github/workflows/tag.yml`: on a push to `main`, tags it with the newest version in `CHANGELOG.md` if that tag doesn't exist yet, and makes that version's GitHub release with generated notes. `../fusion-workshop-sofa-base` has the same file without the release.
- `.github/workflows/lint.yml`: on every pull request, ruff checks the Python and ESLint the JavaScript in `plugin/skills/`, with the rules in `eslint.config.mjs`. `tests/fusion/` isn't linted: ruff can't follow its `exec` loading.
- `../fusion-workshop-sofa-base` (GitHub `brio50/fusion-workshop-sofa-base`): the first example project. It installs this plugin from the GitHub marketplace, so a change reaches it once it is merged to `main`.

### Owner decisions

Kept deliberately simple. Ask before changing one or adding back anything dropped.

- **Phases:** Concept, Prototype and Production, each one command (`/fusion-workshop:concept`, `prototype`, `production`); say "phase", not "stage". Outputs: the draft model (unsaved), the design model (saved) and the parts list. Say "model", not "design", except for Fusion's own names. One design model, no variants.
- **The gate:** Claude may rebuild a draft model from scratch, but edits the design model step by step and keeps the user's edits. Claude never saves; the user does. Claude may run any command itself.
- **Checking** is automatic after every change; there is no check command. Falls short, or a later change, goes back to Prototype.
- **The brief,** `concept/brief.md`: Intent (purpose, pictures), Requirements (a nested list: "shall" makes a requirement, "should" an objective, ids as a hierarchy R-1, R-1.1; then the unknowns), and Design (drivers; parts and reference shapes if known). Claude offers to write it by asking one question at a time. The check reports every item.
- **The plugin's own requirements,** `docs/developer-guide/requirements.md`, are not a brief: one flat table of Id, Description and Verification, R-# "shall", O-# "should".
- **The project folder:** `concept/` (everything the concept comes from), `prototype/` (the latest check, `<model name>-check.md`, replaced each time), `production/` (the parts list).
- **The parts list,** `production/<model name>-parts.csv`: columns `kind`, `name`, `count`, `thickness`, `width`, `length`, `units`. Inches as dashed fractions (`3/4`, `1-1/2`), never decimals; metric in millimetres. Length is the extrusion direction; with none readable, Claude asks. Hardware is `Hardware: ...` components; reference shapes (`Reference: ...`) are see-through, tied to the layout, and left out of the list and the size limits. On a failing check the list is written only if the user says so, starting with `check` rows (R-18). A final `source` row gives the Fusion version (R-17).
- **Units** come from each Fusion design. **Rounding** is one plugin setting, `rounding`, typed as free text because the directory refuses `options` on a setting a skill reads: `coarse` (1/8" or 2 mm), `standard` (1/16" or 1 mm) or `fine` (1/32" or 0.5 mm), always rounding up. It can't be per project: Claude Code keeps plugin settings in user or managed settings only.
- **Fusion is the only record** of the design: no TOML files, no pull or push.
- **Not built yet,** shown on Home as such: cut list, drawings, assembly steps (issues #2 to #4).
- **Dropped:** joinery, species, stock, milling sizes, a parameter limit, per-value source notes, mirrored parts (handed parts are two components, each jointed to the layout), and chamfers or roundovers made by Claude.
- README line 5, "in three phase workflow", stays as the owner wrote it.

### The docs site

- A Jekyll site with just-the-docs (`remote_theme: just-the-docs/just-the-docs@v0.12.0`). Sorted by reader: Home; User Guide (Setup, and Workflow with one page per phase); Developer Guide (Requirements, Model Rules, Fusion Notes); and References. Legal is only in the top bar, not the sidebar (`nav_exclude`). The top bar has the Theme button, then the Legal and GitHub links, each a label and then its icon. The links are from the theme's `aux_links`, with the icon in the label. Each section's title matches its file or folder name. Page titles and headings are in title case.
- The User Guide says what the designer needs, and links to the Developer Guide's section for the details. Requirement ids (R-#) appear in the User Guide only in those links.
- **References** is built from `docs/_data/references.yml`. Cite an entry from any page with `{% include cite.html key="Krenisky26" %}`, which prints its number and key, such as [5, Krenisky26], linked to the entry. Every entry has an author, title, type, publisher, date and URL. BibTeX isn't possible: GitHub's Pages builder doesn't allow jekyll-scholar.
- **Legal,** `docs/legal.md`: the MIT License's text, kept the same as `LICENSE.md` and `plugin/LICENSE.md`, and the notice Google Analytics' terms require. The notice stays as long as `ga_tracking` is in `_config.yml`.
- A page that moves keeps its old address with `redirect_from` in its front matter (jekyll-redirect-from).
- Use only what just-the-docs offers: no `_includes/`, custom CSS or JS, toggles or icons unless the owner asks. The owner asked for these, all through the theme's own hooks:
  - `_includes/cite.html` prints a citation.
  - `_includes/title.html` puts the logo before the site's title: the theme's own `logo` setting replaces the title instead. The logo is also the browser tab's icon. It is the plugin's icon, `plugin/.claude-plugin/icon.png`, at 128 px; the 3D view has it at 64 px, inside `viewer.html`. Make both again if the icon changes. Never add an .ico file: Anthropic's directory holds a plugin that has one for a manual review.
  - `_includes/nav_footer_custom.html` holds only a comment: the theme prints its "This site uses Just the Docs" line when that file is empty, and the owner wants it hidden. No `_config.yml` setting does this in v0.12.0.
  - `_includes/js/custom.js` and `_sass/custom/custom.scss`: the "On this page" list, on pages with two or more headings. On the right in a wide window, under the title in a narrow one. They also add the Back and Next links that end every page, in the sidebar's order, so pages need no "Next:" line of their own, and open every section of the sidebar when a page loads (the theme has no setting for it). The stylesheet keeps the top bar in view while scrolling.
  - `_includes/head_custom.html` sets the browser tab's icon and loads the dark colours when they apply: the computer's setting, or the reader's last choice. `_includes/header_custom.html` is the Theme button that switches them, which `custom.js` puts first in the list; `_includes/mermaid_config.js` does the same for the Mermaid diagrams.
  - `_sass/color_schemes/`: the colours, from the plugin's icon. Both files replace the theme's own of the same name. `light.scss`: white, the wood's browns, and the blade's red for links and the current page. `dark.scss`: dark walnut, white for the titles and the sidebar, and a lighter red for links and the current page. A colour changed here changes in `mermaid_config.js` and the 3D view's `viewer.css` too.
- Images go in `docs/assets/images/`. One with a light and a dark version is two images, marked `{: .light-only }` and `{: .dark-only }`; the page shows its own. Navigation is front matter (`title`, `parent`, `nav_order`). Link pages by their `.md` path.
- Mermaid is the theme's own; diagrams are `flowchart TD` with no layout config.
- Leave a blank line between a heading and a table, or kramdown prints the table as text.
- **Home's diagram,** `docs/assets/images/workflow.drawio.svg`, is the one exception: drawn in draw.io because Mermaid couldn't lay it out symmetrically. It is both the picture and the editable drawing. Home puts the file's contents in the page with `include_relative`, not as an image: as an image, Safari showed its light colours on the dark page. The owner restyled it; edit that file in draw.io Desktop, never regenerate it. Export with `drawio -x -f svg -e -b 10 --embed-svg-fonts false`.
  - Layout, kept mirrored: a centre column "idea 💡", then Concept → Prototype → Production. Between phases, the models on the left (solid pills) and the returns on the right ("fails check", "falls short", dashed at 80% opacity). Forward lines run down the left, returns up the right. Loops "refine" and "iterate + check" on the right. Below Production: "parts list 📋" solid; "cut list 🪚", "drawings 📐", "assembly steps 🔩" dashed.
- **Local preview:** the "Preview docs" task in `.vscode/tasks.json` runs the workflow's own builder image (`ghcr.io/actions/jekyll-build-pages:v1.0.13`) in Docker and serves `http://localhost:4000/fusion-workshop/`.
  - `--add-host api.github.com:127.0.0.1` keeps it off GitHub's API; the three "Failed to open TCP connection" warnings are expected. Without it the build stops with `401 Bad credentials`.
  - `-e PAGES_ENV=dotcom` puts links under `/fusion-workshop/`, as on GitHub.
  - Docker is dev-only: keep it out of the user requirements.

### Known gaps

- Claude can't render WebGL, so only the owner has seen the 3D view drawn.

## Open tasks

### List the plugin in Anthropic's directory

The directory is submitted to at `claude.ai/directory/manage`, as a plugin bundle with the plugin path `plugin`. Two things stop it while the owner's organization isn't Verified. The owner decides how to go on:

1. **The Fusion connection:** `plugin/.mcp.json` points at Fusion's server on the designer's own computer, and the directory asks for a fixed public address. No change to the plugin meets that except dropping the file and having the designer add the server by hand.
2. **The 3D view:** `viewer.py`, `viewer.js`, `viewer.css` and `viewer.html` count as scripts or restricted files. Meeting that means dropping the 3D view.

- **The way that keeps both:** the owner asks for Verified status, on the portal's Submissions page under Help and appeals → Request verified. It needs a paid plan and a proven domain; whether `github.io` counts isn't known.
- **After a decision,** validate again in the portal with the plugin path `plugin`, and work through what it reports: `claude plugin validate` checks less than the portal does.
- Until it is listed, the plugin installs from its own GitHub marketplace, which needs no approval.

### Bring the sofa base to the newest release

In `../fusion-workshop-sofa-base`, once the release is on `main`:

1. Update the installed plugin there: `claude plugin update fusion-workshop@fusion-workshop --scope project`, then restart Claude Code.
2. With `reid-sofa-base` open in Fusion, run its check again and write its 3D view again.
3. Set the version in its README's "Made with" line, and finish its changelog.

## Working rules

### Keep it simple

Fix only what is truly a problem, with an undeniable reason: Fusion practice, parameter-driven design, or appearance and colour for viewing. The plugin is for personal projects; prefer a sentence in a skill to new code.

### Writing

Third person in the files people read (README, docs, CONTRIBUTING, CHANGELOG): the reader is "the designer", the builder "the shop", never "you", "one" or "the woodworker". Claude is "Claude". In the skills, "you" is Claude and "the user" is the designer.

### Before reporting a change

1. A plugin or skill change: `claude plugin validate plugin` and `claude plugin validate .` must pass. A change to Python or JavaScript in `plugin/skills/`: `uvx ruff@0.17.8 check plugin/skills/` and `npx eslint@10.17.0 plugin/skills/` must pass, as the pull request check runs them.
2. A change to a skill's Fusion facts, the layout test, the parameter test, the grain read, rounding or the parts list: run the matching tests in `tests/fusion/` (see `CONTRIBUTING.md`) and report their PASS and FAIL lines. After a Fusion update, rerun them all, `diff -r` the new results folder against the last, and update the version in the core skill's "The Fusion version".
3. A docs change: run the docs preview and look at the changed pages. Tables must render as tables and diagrams as diagrams.
4. Add a line to `CHANGELOG.md`, and bump `plugin.json`'s version with each release.
5. Update these notes and `CONTRIBUTING.md` if the layout changed.

### Git

- Commit only when the owner asks. Never push: the owner pushes, opens pull requests and merges; `tag.yml` makes the tags and releases. Don't rewrite pushed history.
- Tags and releases are named without "v" (`0.1.0`). `tag.yml` makes the tag and the release when a merge brings a new version heading to the changelog.
- Other Claude sessions may edit this repo at the same time: check `git status` and re-read a file before changing it.

### Dependencies

Using the plugin needs Fusion and Claude Code (Git optional). Working on the repo adds only Docker (docs preview) and draw.io Desktop (Home diagram): no Python, scripts or devcontainer. The lint runs on GitHub; running it locally first is optional and needs uv and Node. `tests/fusion/` runs inside Fusion and installs nothing.

### Sources

Every fact gets a named source and its credibility, as in the `core` skill's tags. Unverified claims are marked as such.

| Fact | Source | Credibility |
|---|---|---|
| Install syntax: `plugin@marketplace`, `--scope`, `--marketplace <source>`, `marketplace add <owner/repo>` | `claude plugin install --help` and `claude plugin marketplace add --help`, Claude Code 2.1.330 (2026-12-20) | Anthropic. Authoritative for that version |
| One-step `--marketplace` install needs Claude Code 2.1.275 or later | `claude plugin validate .` advice (2026-12-20) | Anthropic. Authoritative |
| The Pages workflow | `actions/starter-workflows`, `pages/jekyll-gh-pages.yml`; `actions/jekyll-build-pages` `action.yml` (image `v1.0.13`) | GitHub. Authoritative |
| The empty-token 401 and the `PAGES_ENV` path behaviour | The image's `/entrypoint.sh` and the jekyll-github-metadata 2.16.1 and Octokit 4.25.1 source inside it, plus local builds (2026-12-20) | Read from source and observed |
| just-the-docs options: `remote_theme`, `mermaid.version`, `color_scheme`, `aux_links`, and the `_includes/` hooks | just-the-docs v0.12.0 source | The theme's maintainers. Authoritative for that version |
| `${user_config.KEY}` is substituted in skill content; with no value saved it is left unreplaced | code.claude.com/docs `plugins-reference`, read 2026-12-22; a test plugin, Claude Code 2.1.330 | Anthropic. Authoritative; the test is observed |
| The directory's rule for MCP server addresses | claude.com/docs `plugins/pre-submission-checklist`, read 2026-12-24 | Anthropic. Authoritative |
| From an organization that isn't Verified, the directory accepts no scripts (`viewer.py`, `viewer.js`, `tests/fusion/`), and only MCP servers with a fixed public address | The developer portal's validation report, 2026-12-26; its public checklist doesn't say so | Anthropic. Authoritative |
| A setting's `default` fills `${user_config.KEY}` in `.mcp.json` when nothing is saved | `claude mcp list` with the plugin loaded, Claude Code 2.1.330 | Observed |
| `pluginConfigs` is keyed by plugin ID, user or managed scope only | code.claude.com/docs `settings-reference#pluginconfigs`, read 2026-12-22 | Anthropic. Authoritative |
| Fusion API calls (units, version, extrude faces, oriented bounding box, joints, patterns, `project2`) | Fusion's API documentation through the server's `apiDocumentation` query, and tests in Fusion 2707.1.38 | Autodesk. Authoritative; the tests are observed |
