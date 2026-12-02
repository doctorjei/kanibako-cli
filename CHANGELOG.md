# Changelog

All notable changes to kanibako are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

> Releases before v1.3.0 are not yet backfilled here. For their notes and full
> changelogs, see the [GitHub releases](https://github.com/doctorjei/kanibako-cli/releases).

## [1.9.0] - 2026-11-13

### Added

- Explicit legacy owned-YAML text conversion:
  `kanibako.settings.config_io.convert_legacy_doc_text`; preview:
  [MIGRATION.md](MIGRATION.md#owned-documents-read-yapyon-and-write-yamlplus).
- Select registered Persona Grata agents through its public API. Winning manager
  credentials use a one-shot inherited pipe, closed before entrypoint execution.
  Ordinary harness and file-secret delivery remain unchanged.

### Fixed

- Invalid agent configuration stops box creation before recording or seeding.
- Effective box display preserves scalar live persona values.
- Box configuration validates references and reports resets with live persona input.
- System config validation retains live persona input for named-agent settings.
- Named-agent validation and label displays use live persona values.
- Workset configuration validates persona-backed references without storing live values.
- By-value persona probe diagnostics redact exact credentials, including short values;
  probe exceptions omit tracebacks. Encoded or derived credential echoes remain outside
  this protection.
- Preserve user-owned files blocking inherited agent-store links instead of failing during share setup.
- Remote VS Code extension suggestions follow the container's creation-time target;
  image and legacy-stamp reads use the same container ID. Older containers retain
  stamp fallback; local agent settings never choose the remote extension.

### Changed

- Owned documents read Yapyon, write YamlPlus. Native codecs remain; errors name sources.
  Packaged failures raise PackagingError.
- New standalone markers use quoted YamlPlus; legacy markers stay unchanged. See
  [MIGRATION.md](MIGRATION.md#owned-documents-read-yapyon-and-write-yamlplus) before
  downgrading to a raw-only 1.8.x reader.
- New named worksets reject dunder names, including directory-derived names and
  imports. See [New workset names cannot be dunders](MIGRATION.md#new-workset-names-cannot-be-dunders).
- **Blank `-e VAR=` suppresses credentials.** On `kanibako start`, blank or
  whitespace-only persona tokens skip shadowed `secret_path` reads, stats,
  fetches, staging, mounts, exports, and persona verification probes. Launch is
  `UNVERIFIED`, never passing. Previously blank `-e` verified through `secret_path.<VAR>`
  or failed with *"no usable auth token"* if unset. Non-blank `-e VAR=<token>` is unchanged.
  Intentionally keyless endpoints (`secret_path.<VAR>: null`) still probe without
  an `Authorization` header.
- Goose/Codex plugins: 0.7.0. All plugins require `kanibako-cli>=1.9.0.dev0,<2.0`;
  core 1.8.0 lacks their imported helpers. Meta-package Goose/Codex floors are `>=0.7.0`.

### Removed

- The retired `auto_approve` launch refusal is removed. A stored `auto_approve` is
  now an ordinary undeclared stored key, refused by name with the generic §0
  closed-keyspace error ("the keyspace is CLOSED … remove it BY HAND"); the launch
  fails. The one-release migration window is closed; delete the `auto_approve`
  entry and set `access` to the tier you meant (`true` → `full`, `false` →
  `restricted`). See [The `auto_approve` launch refusal is removed](MIGRATION.md#the-auto_approve-launch-refusal-is-removed).

## [1.8.0] - 2026-10-25

This release completes the **settings-keyspace rework** and lands the **canon books**.
The keyspace is now genuinely closed and single-routed: a box can *request* values at
keys that resolve before it (`pref.*`), the agent that runs is itself a key selected
before the cascade resolves, category sources resolve at their declaration instead of
being prefixed at assembly time, and a contested mount destination is decided by an
explicit collision table rather than a silent rank order. The canon replaces the in-box
`~/playbook` tree with four books under one root —
`~/canon/{bible,handbook,notebook,workbook}` — delivered as read-only sibling binds over
a protected skeleton.

v1.8.0 is a deliberate **clean break: no aliases, no deprecation window, and no
migration code.** Four released config surfaces are removed outright
(`box.agent_name`, `system.default_agent`, the `shared` mount category and
`system.base_template`), and directory layouts move both on the host and inside boxes.

> ⚑ **Read [MIGRATION.md](MIGRATION.md) before upgrading.** The short version: your
> first `start` / `create` / `reauth` after upgrading hard-errors until you run
> `kanibako setup`; every box that ever chose an agent refuses to launch until its
> agent key is replaced; the agent plugins must be upgraded **with** the base (install
> the `kanibako` meta-package) or every box's directive chain is silently lost; and two
> host directory moves — `agents/claude/{plugins,cache}` and the `commons` channel dir
> — lose visible content *silently* if skipped.

### Added

- **For plugin authors: a descriptor `bindings` row's `owner:` is now read and enforced.** It is
  one of `box`, `workset`, `partition`, `agent`, or `shared`, and defaults to `shared`; any other
  value fails the plugin's load, naming the row. `Binding` has a matching `owner` field, defaulting
  to `"shared"`. When a row is not `shared`, a settings file above its owner that sets that
  destination under `agent.default.bindings` or `agent.<agent>.bindings` must spell the owner's
  identity into the source, as a core bind row's must, or the launch is refused. Every shipped
  plugin row is `shared`, so no box changes.
- **A missing import inside a plugin's charter chapter now warns.** Inside `~/canon/charter/agent/`,
  an `__IMPORT__` or `__IMPORTSECTION__` whose target is a file inside the chapter that does not
  exist now prints a warning on stderr naming the file, the line, and the missing path.
  `__LINK__`, `__LINKSECTION__`, and a glob that matches nothing stay silent, as does a missing
  target outside that chapter, and a plugin that ships no chapter gets no warning.
- **A setting can refer to the files kanibako reads its configuration from.** Three read-only
  keys name them: `@meta.runtime.user.config` is your `kanibako.cfg` (under `$XDG_CONFIG_HOME`,
  or `~/.config` when that is unset or not absolute), `@meta.runtime.admin.config` is
  `/etc/kanibako/base.cfg`, and `@meta.runtime.admin.settings` is
  `/etc/kanibako/settings_base.yaml`. Each is the path kanibako actually reads, and each resolves
  in every box, in a working set and at the system scope. A `$`, `@`, `\` or `~` in one of those
  paths is part of the name where a setting uses the key as a value or a bind source; a box-side
  mount destination that refers to one can still misread such a character (a known issue).

- **Every box now gets the host's terminal type, and `$TERM` resolves in a settings value.** Two
  halves of one gap. Nothing kanibako shipped declared `TERM` for anything but a plain-shell box, so
  an agent box got whatever terminal type its image happened to set; and the expression engine
  routed `$AGENT`, `$WORKSET` and `$XDG_*` and refused every other name, so writing `$TERM` yourself
  stopped the command with `Unknown variable: $TERM`. Kanibako now ships
  `agent.default.env.TERM` = `$TERM`, which **every** agent inherits, and `$TERM` resolves from the
  host's environment anywhere a settings value may carry a variable. An empty or unset host `TERM`
  resolves to `xterm` rather than to nothing, so a box always receives a terminal type. **A `TERM`
  that is set is passed through exactly as written and is never checked** — whether it names a
  terminal the box knows is a question about that image's terminfo database, which the host side
  cannot see, so a box lacking the entry gets a degraded terminal you can cure by setting the key to
  one it has. `$HOME` and every other environment variable are still refused by name.

  To give **one** agent a different terminal type, write `agent.<agent>.env.TERM` in whichever
  settings file is nearest the box; the agent tier is overlaid per variable, so every other agent
  keeps inheriting the default. To change it for **all** of them, write `agent.default.env.TERM` —
  the same key kanibako declares, so the nearer file simply wins. **Do not write `box.env.TERM`**:
  a variable is owned by one scope, so naming `TERM` at the box scope while
  `agent.default.env.TERM` holds it refuses the launch and names both keys. See
  `MIGRATION.md`, "An environment variable may be declared at ONE scope only".

- **The helper spawn budget is now two settable keys, `system.helpers.depth` and
  `system.helpers.breadth`, instead of an undeclared table in a file of its own.** The budget that
  decides how far and how wide `kanibako box helper spawn` may go was read out of a bespoke
  `spawn:` table — a key the closed keyspace does not have, so no verb could show it, set it or
  refuse a typo in it, and a misspelled leaf silently became the built-in 4. Both leaves are declared
  now and behave like every other setting: `kanibako system get system.helpers.depth` reads the
  effective value, `kanibako system set system.helpers.breadth=2` writes it, a non-numeric value is
  refused when you type it rather than at the spawn that needed the number, and `kanibako system
  defaults` lists both. `-1` is still unlimited and `0` still refuses a spawn. The budget a parent
  hands its child travels the same declared keys, so the file inside a helper is now an ordinary
  settings document. **Upgrading:** a helper directory created by v1.7.2 still holds the old
  `spawn:` spelling, which is no longer a budget — `kanibako box helper respawn` against such a
  directory gives that helper the built-in budget rather than the one it was handed. Spawning a new
  helper writes the new spelling. A v1.7.2 `spawn:` table in a director's
  `~/.config/kanibako_config.yaml` is no longer read; see `MIGRATION.md`, "A director's spawn
  budget comes from the host".

- **A persona endpoint that is not a well-formed URL is refused at the store boundary, naming the
  file and the cure.** Kanibako checked only that an endpoint was *present*; a scheme-less value
  such as `myhost:8080/v1` passed create-side preflight and every launch gate, reached the harness
  verbatim, and died inside it with an opaque `API Error: Invalid URL`. The network probe did not
  catch it either — a malformed URL fails at the transport layer, which the probe folds in with
  "the server is briefly down" and treats as inconclusive, i.e. warn-and-proceed. The endpoint is
  now validated where the persona store's harness-native config becomes a cascade value, so both
  `create` and `launch` refuse it from one place. The check is deliberately minimal — a recognized
  scheme (`http`/`https`) and a non-empty host, and nothing about path, port or query — because a
  persona endpoint is a base URL the harness appends its own routes to, and a false refusal here
  would break a working box.

- **A persona's bearer token — and now its model — may be declared explicitly absent, for an
  endpoint that genuinely needs neither.** `agent.<node>.secret_path.<VAR>` and
  `agent.<node>.model` used to be two-state: configured, or not. A self-hosted endpoint that
  requires no bearer token could not be expressed at all — every launch gate refused it as if the
  key had simply been forgotten, and the only workaround was a dummy token file the gate never
  actually read. Both keys are three-state now: an unset token still refuses, a real value
  still works unchanged, and an explicit `null` (`kanibako system set --null
  agent.<node>.secret_path.<VAR>`, or the equivalent hand-edit) means *this endpoint needs none* —
  the launch proceeds with nothing mounted, nothing exported, and the persona verify probe still
  runs, sent with the credential or the model field simply omitted so the server itself decides.
  An unset model no longer refuses: a persona with no model, unset or null, launches with none for
  every harness: an ENV-delivery harness (claude, goose) omits the model, and a config-file harness
  (codex) writes no root `model` in its `config.toml` and passes no `--model`, so codex uses its
  own default.

- **`kanibako system defaults` lists every default kanibako ships, and says where each one is
  declared.** `show --effective` resolves the cascade but never names an artifact — it can mark a
  value you stored `(override)`, but nothing it prints tells you where a default is written down.
  The new command answers the other half: one line per shipped
  default with its **key, value, scope and the file that declares it** (`core-defaults.yaml
  (agent_default:)`, `paths_defaults.py (system tier)`, `goose plugin defaults (env:)`, and so on).
  It is install-wide and static — it takes no box, resolves nothing, reads none of your settings,
  and works before `kanibako setup` has ever run. Three sections: the declared keys, the bind
  and copy entries (internal ones included and marked, since a box gets them too), and the
  environment variables, which are gathered from kanibako's own defaults file plus every agent
  plugin you have installed — the footer names the agent targets consulted and which of them
  declared anything, so a cli-only install (which still carries kanibako's own `no_agent` target)
  reads as *nothing declared* rather than as *no variables exist*. The `KANIBAKO_*` variables
  kanibako derives per launch are deliberately not listed, because two of the four are not emitted
  at all for an unnamed project or an agentless box; the output
  says so and points at `kanibako box show --effective`.

- **Two rules were added to the handbook kanibako ships, and only NEW boxes get them.** The
  bundled handbook template gained one rule in each of two files: `CANON.md`'s editing guidance
  now closes with **"An empty tome section is a slot, not cruft."** — it already said a directory
  that does not yet exist is not missing, but said nothing about reading one that is there and
  empty, which reads as cruft to tidy away. And `DATAPOLICY.md`'s git-safety list gained **"Never
  drop or clear a stash you did not create."** — it barred committing and pushing unasked and
  named the paths never to commit, but a stash holds work that is in no commit, and is often not
  the work of whoever finds it. ⚑ **The handbook is seeded once, at `create`.** Boxes you already
  have will never see either rule; only boxes created on this version and later carry them. To
  give an existing box the same text, copy the two lines into its own canon by hand — kanibako
  will not re-seed over a live handbook, by design.

- **`--image` and `--share-images` are cascade-level entries, and a `create` that did not name
  one no longer pins it.** Both flags join `-M` and `-N`/`-C`/`-R` in the declared flag-to-key
  table (see **[1.8.0]**, *The command line is its own cascade level*): `--image` spells
  `box.image` and `--share-images` spells `box.share_images`, installed at the command-line level
  for that launch and nowhere else. Two consequences you will see. **First, `kanibako create`
  with no `--image` now writes nothing.** It used to resolve the default rig and bake the
  resolved name into the new box's own settings file, so every box was pinned at creation to
  whatever the default happened to be that day. Only a flag you actually typed persists now —
  the one create-time exception to "a flag is ephemeral" — and `--share-images` persists the same
  way. ⚠️ `kanibako box get <newbox> box.image` prints `(not set)` for a box created without the
  flag, and it genuinely is not set: that box follows the host-wide default and moves when the
  default moves, while every box created by an earlier version keeps its stored value and stays
  on the rig it was born with. Nothing in the CLI distinguishes the two; read the box's settings
  file if you need to know which kind you have. **Second, passing either flag at a box that
  already exists now says so.** `kanibako start <box> --image X` has always applied the image to
  that launch alone and left the box's stored setting untouched — silently, which reads exactly
  like a setting that took. Every such launch now prints a `Notice:` naming the flag or flags you
  passed, saying the box's stored image or image-sharing setting is unchanged, and giving the
  exact `kanibako box set <path> box.image=X` that would persist it. One notice however many of
  the two you passed, and the box's *path* is the subject of that cure rather than its name,
  because a `box set` with only a `key=value` applies to whatever box your shell is standing in —
  and a standalone box cannot be addressed by name at all.

- **An agent's human-readable description has a declared key: `agent.<agent>.label`.** The keyspace
  had no place for one. `label` is an ordinary agent-scope key and behaves like every other
  one: `agent.default.label` is the all-agents fallback, a per-agent `agent.<agent>.label` overrides
  it by the ordinary cascade, and you set either with `kanibako agent set` or by hand in a settings
  file. The shipped fallback is the agent's own name (`meta.agent.<agent>.name`), so an agent with
  no label of its own reads as its name. `kanibako system defaults` lists it
  with the file that declares it, and `kanibako box show --effective` shows it among a box's agent
  settings. **`kanibako agent info` and `agent show` read it**, resolved through the cascade —
  they printed the agent file's `name` field, which was not a key and is now gone (below) — and
  the three shipped plugins declare their own: `Claude Code`, `Codex CLI`, `Goose Harness`.

- **The host state root has a declared key: `system.state`, defaulting to
  `$XDG_STATE_HOME/kanibako`.** It joins `system.cache` and `system.runtime` as a Layer-2
  `system.*` path key: `kanibako system set system.state=<path>` writes it to the `system:` table
  of `<data>/global/settings.yaml`, `get` and `reset` read and clear it there, `@system.state`
  resolves in any settings value, and `kanibako system defaults` lists it with the file that
  declares it. Every verb refused the name before, because the key was not declared — a closed
  keyspace has no silent accept. Four host-side stores derive from it and from nothing else —
  the pre-launch warning file (`launch-issues.<box>`), the shadowed-flag record
  (`launch-shadows.<box>`), the `kanibako code --remote` connection store and the saved OAuth
  browser session — so setting the key moves all four together, and `config.data` does not move
  any of them. Nothing is required of you: the default is the `$XDG_STATE_HOME/kanibako` the
  first three already used, and the session store is the one that changes place — see *The saved
  OAuth browser session is kept with the state, not the data* under **Changed**.

- **`pref.*` — a box or workset can request a value at a key that resolves before it.**
  A `pref:` table in a box or workset settings file installs values at strictly
  earlier-resolving keys (`pref.system.agent`, `pref.agent.<agent>.<key>`). Requests are
  collected and validated *before* the cascade assembles, so every key derived from a
  requested value sees the requested value. Three independent filters check each request
  (is the target a key at all, is it on the allowlist, does it sit in a forbidden tier)
  and a rejection names key, level and rule. Writing a `pref` is bounded to workset and
  box files, and the written value is validated against its target when it is typed — a
  request that would fail every future launch is refused at `set` time.
- **`--null` writes a suppression.** `kanibako <scope> set --null <key>` stores a real
  YAML `null` wherever the store is a nested document — the one channel a box has to
  remove an entry it inherits. The sibling `reset` verb *removes* the entry instead.
  Where a store cannot represent a suppression the flag is refused with the reason and
  the cure (see *Fixed*).
- **The canon books — one root for everything a box reads.** The in-box instruction tree
  is now four books under `~/canon/`, entered at `~/canon/COLLECTION.md`:
  - `bible/` — packaged core guidance as per-scope chapters (`general/`, `workset/`,
    `box/`) plus a per-agent chapter shipped by the agent plugin. Read-only, from the
    installed packages.
  - `handbook/` — host-side guidance, assembled from each scope's own contribution:
    `general` from the system store, and `agent` / `workset` / `box` chapters from the
    agent store, the workset, and the box store's `canon/handbook`. Read-only in-box;
    edit it host-side. Per-scope chapters are skip-if-absent. The **box** chapter is
    started at `create` from the three template roots' `box/canon/handbook/` subtrees
    (system, then agent, then workset; later overlays earlier, per file,
    create-if-absent), copied host-side into `box.canon`'s `handbook/` — the same
    directory the read-only chapter bind then reads. Repoint the sources with
    `system.template` / `agent.<agent>.template` / `workset.template` and the
    destination with `box.canon`; there is no separate seed key for it
    (MIGRATION.md § *Template and per-agent store moves*, part (c)).
  - `notebook/` and `workbook/` — box-owned and writable: box directives/procedures, and
    box working state (devnotes, tasks, plans). Seeded once at `create`.

  `box create` builds a skeleton of book roots, chapter mountpoints and file mountpoints
  in the box home, and each launch re-checks it, binds `~/canon` read-only from it, binds
  each chapter read-only over it, and binds `notebook/` + `workbook/` read-write in place.
  No mountpoint lives in a shared or packaged source.
  **New boxes only** — an existing box keeps launching and gains the new bible, but its
  own `~/playbook` directives stop being loaded (MIGRATION.md § *The canon books — where your
  instruction files now live* has the recipe).
- **`<scope>.canon` keys** — `system.canon`, `agent.<agent>.canon`, `workset.canon` and
  `box.canon` name each scope's handbook-contribution root; repointing a scope's
  contribution goes through its key. `workset.canon` / `box.canon` are CLI-settable,
  `agent.<agent>.canon` at system scope only, and `system.canon` is a structural path
  key in `kanibako_config.yaml` (like `system.template`).
- **The base package ships the kickoff.** `~/.config/kanibako/kickoff.md` — the file that
  boots a box's instruction chain — is now core-owned and delivered by an internal
  `box.bindings.ro.kickoff` bind pointing at the canon. Because every published plugin
  still ships its own kickoff at the same destination, the core bind **yields** to a
  plugin-supplied one for this release (keyed on the destination, so the two can never
  collide into a launch error). The plugin-side deletion lands one release later,
  together with a base-version floor.
- **The abstract categories record what each declaration derived.** `common`, `caches` and
  `seeded` expand into concrete bindings and copies as the settings collapse, and that
  pairing — a declaration and the mount or copy it produced — is materialized into the
  launch snapshot instead of being discarded. It is written at a reserved internal node
  spelled `binding_derivations`, and that node is **not a key**: it cannot be set, reset,
  read back or referenced, the closed keyspace refuses the spelling like any other name it
  does not declare, and a `binding_derivations:` table written into a settings file is
  dropped with a warning. What it is *for* is the display — `kanibako box show
  --effective` prints each abstract declaration with a
  `binding_derivations.<declaration-key>` line beneath it naming what the box actually
  receives (see *Fixed* below for that display's own history).
- **`box.images_store` — the host image store behind `box.share_images`, as a key you can
  set.** `box.share_images` gives a box a read-only view of the host's podman image store so
  it does not pull what the host already has. *Which* store that was had no spelling: a
  runtime probe found the podman graph root, and if you wanted a different one there was
  nothing to say it in. It is a declared box key now — `kanibako box set <box>
  box.images_store=/path`, cascadable to the system tier for a machine-wide repoint — the
  probe result is only its default, and the mount the box receives is sourced from it, so
  setting the key **moves that mount**. A store that never sets it resolves exactly as
  before. ⚑ The generated `storage.conf` that makes the store mount usable is internal
  machinery with a fixed location, not a key; there is nothing to configure there.
- **`kanibako setup` names the template files it kept for you.** Step 5 compares your
  template store against the one this build ships and reports what it would add and what it
  would overwrite. A third case was silent: a file you had edited that the shipped copy has
  since moved past is neither added nor overwritten — kanibako keeps yours — and nothing said
  so, which read as though the file were current. The step now prints `Kept YOUR copy (N
  file(s) differ from the shipped one):` and lists each path on every outcome: after
  `Templates are up to date.`, after `Templates installed (N added).`, at the prompt, and
  under `--refresh-templates`. A kept file is never written, so it never makes setup ask;
  only a plan that would UPDATE a shipped file prompts.
- **`meta.box.path`** — a read-only per-mode anchor for the box root. The per-mode
  variation now lives in the anchor rather than in three downstream spellings, so
  `box.bindings.rw.home` is one declaration for every mode. The anchor and its settable
  source are both shape-validated (a `workset.boxes: null` used to yield a `/home`
  host source that was then created and mounted over the box home, silently).
- **Braced references — `@{a.b.c}suffix`.** A reference may now carry a literal suffix,
  which the greedy dot-segment name pattern previously ate (`@meta.box.name.jsonl`
  parsed as a reference *named* `…name.jsonl`, resolved to nothing, and coerced to the
  empty string — a path silently lost its filename). Bare `@a.b.c` is unchanged and
  stays the normal spelling; nesting is refused loudly.
- **Standalone boxes get a real box-scope settings file** at `<root>/box_data/settings.yaml`
  (absent until first written); the project-root `settings.yaml` keeps playing the
  workset tier. Values stored at a legacy standalone root still resolve as downward
  defaults, so no box needs migrating — but two read surfaces get truthful (see
  *Changed*).
- **The dev extra pins the gate tooling** (`ruff`, `mypy`, `pytest`). CI installed them
  floating, so an upstream release could change the verdict on source nobody had
  touched; a local green now predicts CI again, and adopting a new tool version is a
  deliberate commit of its own.
- **BREAKING: `workset share add` / `rm` lose their NAME argument — a share is identified by its
  destination.** `workset share add WS NAME host:guest` becomes `workset share add WS host:guest`,
  and `workset share rm WS NAME` becomes `workset share rm WS DEST`, taking the box destination
  exactly as `share list` prints it. The raw `share list` columns change from `NAME / MODE /
  BIND(host:dest)` to **`DEST / MODE / SOURCE`**, and the messages follow (`Added rw share 'data'`
  → `Added rw share at '/home/agent/data'`; `no share 'x'` → `no share at 'x'`). Re-running `add`
  at a destination that already has a share replaces its source. ⚑ **An existing share written by an
  earlier version must be re-added**: the stored shape changed with it, and an old `name: [src,
  dest]` entry is MISREAD rather than rejected (a two-element value now means `[source, options]`),
  so the share name is read as the destination and the real destination as mount options. Nothing
  is mounted in the wrong place — the launch fails at the container runtime, which will not accept a
  path as a mount option — but it fails without naming the cause, which is why re-adding is the
  cure. `kanibako workset share list` refuses such a file outright, naming the offending entry. The name never
  distinguished two shares in the first place: two shares at one destination were already an error,
  decided on the destination and never on the name, so the name was a label that could not affect
  any outcome. `--effective` output is unchanged.
- **`kanibako --restart [box]` — stop a box and start it again in one step.** The cure named
  by the new running-box flag refusals (below): it stops the box, then launches it fresh with
  the invocation's flags in force, so `kanibako --restart -N mybox` does what
  `kanibako start -N mybox` looked like it did. It composes the `stop` verb rather than
  reimplementing teardown, refuses to relaunch if the stop did not take, and is a no-op-then-start
  on a box that was not running. It is also the ONE thing that bypasses those refusals — passing
  it is the statement "I know this needs a fresh container". Spelled bare because `start` is the
  default subcommand.

### Changed

- **A bare `None` is `null`.** In any settings file, and as the value in `set <key>=None`, a plain
  `None` now means `null`; it used to be the string `None` (so `box.enable_vault: None` read as
  true). `set <key>=None` writes what `--null` writes and is refused where `--null` is. A quoted
  `'None'` in a file is still a string, and `set <key>=null` still stores the string `null`. A
  mapping key that is not text (`None:`, `~:`, `true:`, `1:`), in any settings file or
  `kanibako.cfg`, is refused instead of crashing: "has a key at '<table>' that YAML reads as null,
  not a name. Quote that key, then retry."
- **A launch no longer creates a workspace or a channel root.** `setup` makes the system channel
  roots and the primary workset's, `workset create` a named workset's, and `create` a box's inbox. A
  launch whose workspace or channel root is missing exits 1, naming each path and its cure (`kanibako
  setup`, or `mkdir -p`); a standalone box's missing workspace is no longer recreated empty. Any
  other missing read-write source is still created, now with a `Note:` line on stderr; the
  missing-vault advisory is a `Note:` too, printed by every command that resolves the box (the
  launch prints it once, and its creation adds no second line). See
  `MIGRATION.md`, "A missing bind source is handled by destination, not by who declared it".
- **A launch refuses a bind source behind a link inside a channel directory.** A box can write each
  channel directory bound into it, so it could swap another box's inbox, or any other source there,
  for a link to a host directory. The launch exits 1 instead, naming the link and the `rm` that
  clears it. A top-level channel root may still be a link.
- **References are braced: `{a.b.c}` names a key and `{$NAME}` a variable.** For this release, a bare `@a.b.c`
  naming a declared key, a bare `$NAME` naming a known variable, `@{a.b.c}`, and `${NAME}` stop the command,
  naming the file and the braced spelling; otherwise `@` and `$` are text. Quote a `{`-leading value:
  `key: '{$XDG_CONFIG_HOME}/x'`. Double a literal brace (`{{`, `}}`). Only `\\` and `\~` escape: respell an old
  `\@`, `\$`, `\{`, or `\/` as `@`, `$`, `{{`, or `/`. Plugin defaults files spell `{$GUEST_HOME}` and braced `meta_ref`
  sources, and refuse a leftover `$GUEST_HOME` or `${GUEST_HOME}` likewise. A plugin skipped for one is reported
  as a refused value, not a version mismatch; `system defaults` prints why a plugin's variables cannot be read.
  See `MIGRATION.md`, "References are braced: `{a.b.c}` names a key and `{$NAME}` a variable" and "Plugin values
  spell references in braces: `{$GUEST_HOME}` and `{meta.agent.<agent>.path}`".
- **A persistent box has helpers.** A plain `start` or `start --detach` no longer turns helpers off;
  `allow_helpers` and `--no-helpers` decide in every mode. The helper hub runs in its own host process,
  outlives `kanibako start`, and exits when the box stops (`kanibako stop` stops it, and the box's
  helpers, at once). Its warnings go to `<box>.helper-hub.log` beside the helper message log. The box
  binds the socket's directory, so the socket is `~/.kanibako/state/hub/helper.sock` and the bind key is
  `box.bindings.rw[~/.kanibako/state/hub]`. `kanibako fork` checks that a hub answers, as
  `kanibako box helper` does. See `MIGRATION.md`, "A persistent box has helpers, and the helper socket
  moved into `~/.kanibako/state/hub/`".
- **The persona probe tests the credential without a model before it tests the model.** The claude and codex
  probes ask for the endpoint's model list with the token and, if accepted, without it, then send the model request.
  A launch is refused on the model request as before, except that a credential verified without a model now warns
  instead when the probe could not send the box's own model id (a claude tier alias, or no model). A refusal says
  what each request showed and never blames the token. For plugin authors, `http_probe` can GET, and
  `probe_general_access`, `probe_model_access`, `access_outcome`, and `PersonaProbeOutcome.access` are new. See
  `MIGRATION.md`, "Personas: the store is read live, and stray values in the agent file now win" and "For plugin
  authors".
- **`box show --effective` no longer lists the secrets profile snippet or the kickoff slot.**
  `/etc/profile.d/kanibako-secrets.sh` and `~/.config/kanibako/kickoff.md` printed on every box, even one with no
  secrets; each only carries another mechanism into the box. Your own bindings are still listed.
- **Every command reads the values an agent settings file sets under `self:`, not only its categories.**
  `kanibako shell` and `start --entrypoint` honor `agents/shell/agent.yaml` (`allow_helpers: false` turns helpers
  off); image sharing, the helper hub, and the spawn budget agree with the launch on a `{agent.<agent>.<key>}`
  reference; and `config reset` names an agent-file value as the one now in effect. A value an agent launch refuses
  now stops `kanibako shell` and `box info`, naming the key and the file; `config reset` reports only the clear,
  `agent info` warns and shows the built-in label, and `stop` warns and skips the credential writeback. A
  `run_args` written as a string shows as written in `box show --effective`, and an `{agent.<agent>.run_args}`
  reference in a value you set yields that string, not a list of words; a bare `run_args:` is no longer shown as an
  empty value. `meta.box.agent.run_args` reads back the same way: the string as written, and `null` for a bare
  `run_args:` (it read `[]`). The agent's command line is unchanged. See `MIGRATION.md`, "Every command reads an agent settings
  file's own values".
- **A plugin's `category_binds:` refusal of a bare-relative source now uses the settings-file wording.** It names the
  hazard and ends "Spell the source out." For `bindings.ro`, `bindings.rw`, and `synced` it says the category takes
  no root at any scope. For `caches`, `common`, and `seeded` it no longer says that, which was false: those categories
  are rooted where their declaration supplies the root, and a `category_binds:` entry is stored as written. The
  refusal itself is unchanged.
- **A `synced` copy refused by a mask now names the mask's key and how to suppress it.** Both refusals (a
  copy inside a mask, and a directory copied at a mask's own point) end with the same suppress-then-add
  cure the binding refusals use, instead of "or do not declare the mask", which a user cannot act on when
  the mask belongs to another scope.

- **`start --help` lists the flags `start` shares with `shell` last, in `shell`'s order:** `-e`, `--image`,
  `--rig`, `--entrypoint`, `--persistent`, `--ephemeral`, `--no-helpers`, and `--share-images`. The flags
  themselves are unchanged.
- **Box, workset, agent, persona, and harness names are 1–64 ASCII letters, digits, or `_`, and do not
  start with a digit.** A typed name with `-`, `.`, or any other character is refused, and the refusal
  offers its `_` spelling (`--name my-box` → `my_box`; a non-ASCII name, its ASCII spelling). A name
  kanibako derives writes `_` for each `-` and `.`: a box created in a directory named `kanibako-cli` is `kanibako_cli`,
  and a fork `<dir>.<name>` is the box `<dir>_<name>`. Folder names keep their spelling. A box or workset
  that already has a `-` or `.` in its name is a legacy name: it is found by its path, and `start`
  refuses it, naming the `box move ... --name` cure. A plugin whose harness name breaks the rule is
  skipped with a warning. See `MIGRATION.md`, "Names are ASCII letters, digits, and `_`".
- **A persona on an agent whose plugin declares no `persona:` block launches with no persona checks.** This covers the
  built-in shell and any plugin without the block: no endpoint is required, no token is checked, and no verify probe
  runs. Such a persona used to be refused without an endpoint and
  `agent.<persona>.secret_path.ANTHROPIC_AUTH_TOKEN`, claude's variable, whatever the agent was. Claude, goose, and
  codex personas are checked as before.

- **kanibako no longer needs tmux on the host.** The bootstrap program runs inside the box, so a plain `start` is
  persistent whenever one is set, and `start --persistent` no longer exits 1 on a host without tmux. Pass
  `--ephemeral`, or set `agent.<agent>.bootstrap` to `none`, for foreground mode. See `MIGRATION.md`, "`start` no
  longer looks for tmux on the host".

- **A start no longer writes the `access` tier into goose's `config.yaml`, claude's `settings.json`, or codex's
  `config.toml`.** The launched goose gets it as `GOOSE_MODE`; the launched claude gets every tier as a flag, with
  `restricted` as `--permission-mode default`; the launched codex gets every tier as flags, with `restricted` as
  `-c approval_policy="on-request" -s read-only` (codex 0.158 no longer accepts `untrusted`). Each VS Code panel
  uses its file's own value. See `MIGRATION.md`, "The VS Code panel uses the box's own permission setting".

- **A new claude box no longer adds a `Claude-Session` trailer.** The seeded `~/.claude/settings.json` sets
  `attribution.sessionUrl` to `false`, so commits and PRs made from a Remote Control session carry no session
  link. An upgrade keeps the host's seed copy and each existing box's file; see `MIGRATION.md`, "A new claude
  box turns off the session-link trailer".

- **A detached box now stops when the attached user exits the agent cleanly.** A crash, or an exit with nobody
  attached, still restarts the agent.

- **Your image-baseline overlay is read from `<config.data>/global/image-baseline.yaml`.** It follows a
  `config.data` repoint; `~/.config/kanibako/image-baseline.yaml` is no longer read, and `kanibako rig diagnose`
  names a file left there and where to move it. See `MIGRATION.md`, "Your image-baseline overlay moved to
  `<config.data>/global/`".

- **A director's spawn budget comes from the host.** Each `start` binds the host's resolved
  `system.helpers.*` read-only at `~/spawn.yaml`, and helpers inherit it; nothing in the box can change it, and a
  host value that is not a whole number stops `start`. See `MIGRATION.md`, "A director's spawn budget comes from
  the host".

- **A standalone box is no longer registered when a command finds it.** A command run on an unregistered
  standalone box, by its path or from inside its tree, used to add it to the registry; it now leaves the registry
  alone, and a move keeps the box unregistered. Run `kanibako box register <path>` to register it. `box rm <path>`
  on an unregistered box changes nothing and names `box rm <path> --purge`, which deletes it. `box duplicate`
  makes an unregistered standalone copy, even of a registered box, unless given its new `--register`. A registered
  box that `workset connect --force` absorbed comes back unregistered from `workset disconnect`;
  `kanibako box register <path>` registers it again. A named workset found on disk is still imported.

- **`box rm --purge` lists every path it will delete before it asks.** The list names the box's metadata folder,
  each vault folder (marked "your files"), its logs, and for a standalone box the root `workset.yaml`; a vault the
  box was given inside the project, such as a folder named `data`, is listed and deleted as before. `--force`
  skips only the question; the list still prints. The question now comes before the box is unregistered, so
  answering no leaves the box exactly as it was. A vault folder that is a symlink loses only the link, never its
  target, and the list says so. The same holds when a standalone box's `vault/` folder is itself a symlink: only
  the link goes, and the vault folders behind it are kept and named.

- **Vault snapshots are per-box, and a restore keeps a copy of what it replaces.** Snapshots used to
  share one flat `.versions` store per vault base, named by timestamp alone, so one box could list,
  prune, or RESTORE another box's snapshots — a `restore` on box A replaced A's files with B's data at
  exit code 0 with no warning, and two boxes snapshotting in the same second merged into one directory
  holding both. Snapshots now live in `.versions/<box-name>/<timestamp>`; `list`, `prune`, and
  `restore` see only the addressed box's own store, and `restore` refuses a snapshot belonging to
  another box, naming the owner. `restore` now snapshots the live contents first, so the copy it
  displaces is never the only copy and the restore can be undone by restoring that snapshot; if the
  safety copy cannot be made, the restore does not run and says so rather than failing with a traceback.
  A box's store follows the box: `box move` and `box convert` carry it, and a standalone box whose
  directory was renamed adopts the store already in its own tree. A purge takes it back off: `box purge`,
  `box purge --all`, and `box rm --purge` remove the box's own `.versions/<box>` (`box rm --purge` lists
  it among the paths it deletes), so a new box that later takes the same name no longer finds and
  restores the old one's snapshots. Legacy snapshots are split on first
  use — attributed to the box where provable (a standalone box), otherwise kept in
  `.versions/.unsorted`, which is listed, never pruned, and not restorable by name. See MIGRATION,
  "Vault snapshots are per-box; a restore keeps a copy of what it replaces".

- **A box named after its directory must have a valid box name.** A directory name that breaks the box-name rule
  (`my project`, `-x`) is refused before anything is written by `create`, `workset connect`, `box duplicate` to a
  named or primary box, `box extract`, `box move`, and `box convert --default` with no `--name`, each printing its
  own command ending in `--name <new-name>`; and by the in-box `fork`. `workset connect --name` and `box duplicate
  --name` now check the rule too. Rename a box with
  `box convert <path> --default --name <new>`, or `box move <path> <new-path> --name <new>` in a workset tree.

- **A box name is ASCII-only.** A box name's characters are ASCII letters, digits, `_`, `-`, and `.`, the set
  podman allows in a container name; `create --name café` and a box named after a directory named `café` are
  refused, naming the character. The refusal offers the name's ASCII spelling as a command to run (`café` gives
  `--name cafe`, `かに` gives `--name kani`); a name with no spelling, such as kanji, asks for a new name. An
  existing non-ASCII box is warned about and found by its path; rename it as above.

- **`box convert <path> --default --name <new>` renames a primary box in place**; its folder stays.

- **A standalone box's leaf is spelled in ASCII instead of padded with `_`.** Latin letters lose their accents
  (a directory named `café` gives `<kuid>_cafe`, one named `Zürich Notes` gives `<kuid>_Zurich_Notes`, `ß` gives
  `ss`), kana are written in Hepburn, kana by kana (`かに` gives `<kuid>_kani`, `とうきょう` gives `toukyou`), except
  that `ん` before a vowel or a y-kana is `n_` (`きんや` gives `kin_ya`, `きねん` gives `kinen`), each run of spaces
  and punctuation becomes one `_`, and the leaf loses `_`, `-`, and `.` at its ends. A directory name
  holding a character with no ASCII spelling, such as kanji, is refused: `create --standalone` refuses before writing anything, and every
  command that finds an existing standalone box by its moved directory refuses with the cure "Rename the directory
  to an ASCII name (or move it back)."

- **A standalone box is named by its directory, and `--name` is refused on every standalone
  door.** The composed `{kuid}_{directory}` string is now both the box's name and its registry
  key, so `box list` and `box info` can no longer disagree on one box. Before, `--name` fed the
  key while the name was recomputed from the directory: a box in `~/proj` created with
  `--name sabox` listed as `kh3vv_sabox` and reported as `kh3vv_proj`. `create --standalone`,
  `box create`, `box move`, `box convert --standalone`, `box duplicate --to standalone` and
  `box extract` refuse a name that is not the directory's own rather than dropping the flag;
  the bare directory name and the full composed name pass as no-ops. Rename the directory to
  rename the box. A box already registered under a divergent key is cured with `box rm <old
  key>` and then `box register <path>`; what each reader does with such a key until you run it
  is tabulated in [MIGRATION.md](MIGRATION.md).

- **Two working sets can no longer be put on one `workset.logs` directory by accident.** `workset set`,
  `system set`, `workset reset`, `system reset` and `workset create` refuse a change that lands two working sets
  (the default one included) on one logs directory, comparing resolved directories, and name the working sets;
  `--force` keeps a deliberate share. `workset create` gains `--force` for this alone. A `null` `workset.logs` names no directory and
  never collides.

- **A purge under a forced `workset.logs` share keeps a log file it cannot attribute.** Per-box log files are named
  by box name alone, so same-named boxes in two working sets on one logs directory write one file. `box purge`,
  `box rm --purge` and `workset disconnect --remove-files` now keep that file and print a `Note: kept <path>` line
  naming the other working sets, instead of deleting it. Differently-named boxes' logs are untouched.

- **A box is identified by its path as given, not by the path's resolved target.** Two boxes whose workspaces link one
  target are two boxes that share files: `box info`, a launch, and the registries answer for the box registered at the
  literal path, and a second box may be registered at a link to an already-registered workspace. A command run with no
  box argument takes the current directory as the shell reached it (`$PWD`), so `cd <link>` names the box at `<link>`,
  and a relative path such as `.` is taken from it. `workset create`, `workset connect`, an imported working set, and
  `box duplicate` store the path as given, so `box list` shows a working set's root and its in-tree members as given;
  `workset connect` with no `--name` names the box after the path's last component, not its link target's. Each twin
  has its own project hash, so extracting one twin's archive into the other asks before it restores. A working set
  imported from disk is named after its path as given, so a link `wsB` to an unregistered working set imports it as
  `wsB`; a link to an already-registered working set's directory is that working set and registers nothing. A
  directory reached through a different symlink than the one a box is registered under is not that box.
  Standalone boxes follow the same rule: `box create --standalone`, `box register`, and every lookup keep the path as
  given, but a second link to a registered standalone root is refused, naming the registered path to work from. A
  standalone box registered through a link before this release keeps its resolved path; work from that path, or
  `box rm <name>` and then `box register <link>`.

- **`workset.registry` is no longer a setting.** The per-workset box registry is the read-only
  `meta.workset.registry`, fixed at `<workset root>/registry.yaml`. A stored `workset.registry` stops the command,
  naming the cure; a box settings file drops it with a warning.

- **A standalone box is marked by its root `registry.yaml` holding only `__STANDALONE__`**, written at `create`.
  Detection reads that root's own file, trimmed and case-blind; `box_data/` is not the marker. Deleting the file
  makes the root read as not standalone. A `registry: null` line in `workset.yaml` is refused, naming the cure.

- **`set` now refuses (exit 1, was 0) when a settings file it reads stores a value its key refuses** —
  a list or map at a single-valued key (`workset.auth.path: [a]`), a non-boolean at a boolean key, a list at an
  `env.<VAR>`, or a null at a key the launch refuses a null at. It names the entry and the file and writes
  nothing; `--force` warns and writes, and setting that key itself is still the cure. A value whose own
  `{key}` chain reaches such an entry is refused even with `--force`. `get` warns on the same entries. This
  applies to `system`, `workset`, `box`, and `agent set`.

- **`workset.*` directory keys set in the system settings file now apply everywhere.** `kanibako system set
  workset.boxes=…` (and logs, workspaces, registry, channelroot, channels.*, canon, template, vault_ro,
  vault_rw) is now read by `create`, `workset connect`, `workset create`, `box list`, and box detection, not
  only by the launch. A working set's own `workset.yaml` still wins, a `null` there included. Before, those
  commands used the default directory while the launch used the system value. See *`workset.*` directory
  keys set with `system set` now reach every reader* in `MIGRATION.md`.

- **A working set directory key may reference another one** (`@workset.channelroot/chat`,
  `@workset.boxes/logs`), its working set's name (`{meta.workset.name}`), or a system path key
  (`{system.channels.mailboxes}`); a cycle is refused, naming the chain.

- **A standalone box's `workset.logs` default is now `@workset.boxes`** (was `@meta.box.path`; same
  directory, `box_data/`).

- **A working set directory value that names no working set is refused wherever it would be shared.**
  Keyspec §0 "Per-owner resources": a value every working set inherits must spell the working set
  into the path, or every working set gets one shared directory. Every working set directory key but
  `workset.template` is checked. `system set workset.boxes=/srv/kb` exits 1, writes nothing, and
  prints a spelling that works (`'/srv/kb/{meta.workset.path}'`); a working set's own file may still
  hold a plain path. A value the system settings file already holds is refused by every reader that
  reads it, naming the file: a plain `workset.boxes` there makes `box list`, `create`, `stop <box>`,
  and nearly every other command exit 1 until you change it with `system set` or `system reset`.
  The deleting and moving verbs (`box rm --purge`, `box purge`, `box move`, `box convert`, `box
  extract`, `box duplicate --force`, `workset rm --purge`, and `workset disconnect --remove-files`)
  check every working set they touch before their first change. `start` applies the same test to
  each per-owner key and bind entry a settings file of a wider scope holds, naming the file and the
  entry. `stop --all` still stops every running box; it writes back no in-box login. See *A working set
  directory value in the system settings file
  must name its working set* in `MIGRATION.md`.

- **`start` offers a move, not a rebuild, when `workset.boxes` is not at its default.** A
  registered box whose store is missing was offered `box rm` and `create`, which make an empty box
  while the old store may sit where `workset.boxes` used to point. The refusal now prints `mkdir -p
  … && mv <old store> <new store>`, naming the old store when it is still at the default place, and
  offers no move onto a path that exists. The rebuild line is printed only while `workset.boxes` is at
  its default. For a standalone box the move does not yet help: the launch still looks for its store
  only at `<root>/box_data`, so after the move it still refuses, and nothing is lost.

- **`box get` and `workset get` on `agent.<node>.*` no longer read the agent's own file.** They
  printed the value stored in `agents/<node>/agent.yaml`, another tier's file; per keyspec §2a a
  plain `get` answers only what the command scope's file stores, and neither scope can store these
  keys. **Printed-line change:** `box get <box> agent.<node>.<key>` and `workset get <workset>
  agent.<node>.<key>` now print `(not set)`, rc 0. `agent get` still reads the agent's own file.

- **Container and helper-socket names are rendered from the box's workset and name as
  `kb-<workset>-<box>`** (keyspec `meta.box.container`, was
  `meta.box.container_name`). They replace `kanibako-<box>` and `kanibako-ronin-<escaped root>`, so
  two boxes of one name in two worksets get distinct containers, and `primary` and `standalone` are
  now reserved workset names. A directory with a workset skeleton and a reserved name is no longer
  imported silently: it prints one warning naming the directory. **No alias:** `stop --all`, `box
  list`, and `box ps` see only `kb-` names, so a container a pre-1.8.0 release started is invisible
  to them, and `start` refuses while one runs for the box, printing `<runtime> stop <old name>`. A
  box or workset name that is empty or that the name rule no longer allows renders no container name:
  `start` and `stop` refuse it (rc 1) with the command that renames it, `box list` lists it as not running, and `stop --all` names
  it once, in any mode, and continues. See *Containers are renamed `kb-<workset>-<box>`; a pre-1.8.0
  container is invisible* in `MIGRATION.md`.

- **A working set already registered under a reserved name (`primary`, `standalone`) refuses every
  command that loads it.** Before, only `workset create` and the import checked the name, so a
  working set a pre-1.8.0 release registered as `primary` kept working and its boxes' containers
  took primary boxes' names. The refusal prints the commands that register it again under its
  directory name; `workset list` still shows it and `workset rm` still removes it. See *A working
  set named primary or standalone must be registered again* in `MIGRATION.md`.

- **A working set already registered under a case variant of `default` (`Default`, `__DEFAULT__`)
  refuses every command that loads it.** `workset create` and the import refused these names, but a
  working set a pre-1.8.0 release registered as `Default` kept loading under a name no `workset` verb
  can address, and its containers took `kb-Default-<box>`. `workset rm Default` addresses the primary
  working set, so the printed cure starts by renaming the directory instead. Such an entry whose
  directory is gone, or that points at the primary working set, is removed from the registry with a
  note rather than refused; no file is touched. `default` in any case still addresses the primary
  working set. See *A working set named default must be registered again* in `MIGRATION.md`.

- **`system set`, `get`, and `reset` on `agent.<node>.*` use the system settings file.** They used
  to write and clear `agents/<node>/agent.yaml`, and `get` read that file first; per keyspec §2a
  they now work on `<data>/global/settings.yaml` alone, under `agent: <node>:`. **Printed-line
  change:** `system get agent.<node>.<key>` answers `(not set)` for a value only the agent's own file
  holds. `agent set`/`get`/`reset` are unchanged. See *`system set agent.<node>.*` writes the system
  settings file* in `MIGRATION.md`.

- **A registered standalone box now resolves by its bare name.** `box create --standalone
  --register` has always promised that registering "index[es] a new STANDALONE box in the
  registry so it resolves by name from other directories"; nothing delivered it — `box show
  <name>`, `box move <name>`, and `--box <name>` path-ified the name against the shell's cwd
  and missed. `resolve_name` now consults the registry's `standalone` section as its LAST
  step, after the primary boxes and the workset-member boxes
  (system-design § *Detection & import*, "Box designation & workset path space"), so a
  registered standalone answers to its name from any directory, while an UNregistered one
  stays reachable only by path or from inside its own tree, as the spec requires. The
  `--box` selector used to read that section FIRST, which both duplicated the lookup and
  inverted the precedence — a registered standalone beat a primary box of the same name; it
  now goes through the one resolver. **A name collision now prints a warning on stderr**:
  when the bare name is also a primary box or a workset member, the earlier claim wins and
  the shadowed registration is named with its root, because the registration says "resolves
  by name" and the ordering says otherwise. No exit-code change.
- **A standalone box's store now follows `workset.boxes`.** `workset.boxes` is a repointable
  workset key whose standalone value is the `{meta.workset.path}/box_data` default, so `box_data/`
  named the store only while the key was unset. Home, the box tier (`box_data/box.yaml`) and both
  standalone teardowns composed `<root>/box_data` directly, so a box whose store was relocated was
  read from — and deleted at — a directory it did not use. They now resolve the key through the
  same `resolve_workset_boxes` the `workset.logs` default already chains through, and a box created
  with a repointed store stamps its `vault/` skeleton at the box root rather than at the store's
  parent. **A teardown only deletes a store that sits strictly below the box root.** Compared as
  *resolved* paths, so a value that spells its way out of the tree — a `..` segment, or a parent
  component that is a symlink elsewhere — counts as outside, and so does the root itself. A store
  that is not strictly below the root is a directory you nominated, so `box rm --purge`,
  `kanibako box purge` and the `box move`/`convert` source teardown keep it and name it
  (`Note: left the box store at … in place`) instead of removing it — the same line the vault arms
  already took. A store that *is* strictly below the root is removed, relocated or not. The
  doors differ in what they leave behind: `box rm --purge` and `kanibako box purge` keep the root
  `workset.yaml` so the box stays whole; `box move` and `box convert` remove it, because the box
  has left. A `workset.boxes` that is `<null>` still refuses by name. An
  existing standalone box whose store was never repointed is unaffected: with the key unset the
  resolved store is `<root>/box_data`. **Detection is unchanged** and still uses the `box_data/`
  marker as its locator, so a box whose store is relocated is found only while that marker is in
  place.

- **A box verb reaches a box whose name a workset also holds.** Box and workset names are
  per-kind namespaces (system-design § *Cross-kind name semantics*), but `resolve_name` checked
  the `[worksets]` section before the workset-member and registered standalone boxes, so `box info
  foo` refused with "'foo' is a workset, not a single project box" while a box named `foo`
  existed. Box names are now checked first; a workset name answers only when no box holds it,
  and only to name the workset in that refusal. Workset verbs are unchanged.

- **A same-named path outranks a registered standalone name at `--box`.** The spec checks
  registered standalone names "_after_ primary workset boxes and paths; a warning sounds on
  collision" (system-design § *Box designation & workset path space*), but `--box foo` resolved
  the standalone `foo` ahead of a `./foo` folder. It now takes the folder. **A new warning on
  stderr** names the shadowed standalone box and its root, at `--box` and at a positional
  designation alike. Primary and workset-member box names still win over a folder at `--box`.

- **`agent set` now refuses an agent file it cannot read.** A `set` whose target
  `agents/<node>/agent.yaml` carries an entry that is not a key outside the edited value's chain —
  a stray top-level key, or a retired `auto_approve` — previously answered `Set <key>=<value>` and
  wrote at exit 0, leaving the bad entry in place to be silently ignored at launch. It now reports
  the file and the offending entry and writes nothing, exiting 1. The refusal is the agent file's own
  reader's, the same verdict the launch and `agent show` / `info` / `list` / `get` already reach, so
  one file keeps one verdict; it names the `self:` alias and the cure. Per keyspec §2a the
  refusal carries its `--force` arm: with `--force` the same text is reported as a warning and
  the value is written, and `set` never removes the bad entry — that is the supported repair path
  for a poisoned agent file. **Setting the bad key itself to a valid value is not blocked**, also per
  §2a: the entry the edit overwrites is exempt from the refusal, so
  `self: {model: {x: 1}}` plus `agent set claude model=opus` lands at exit 0 with no warning, while
  a bad entry anywhere else in the file still refuses it. **Exit code change:** the
  refused cases move from 0 to 1, and a new `Error: …` line is printed on stderr. A well-shaped file
  sets exactly as before.

- **`system set`, `workset set`, and `box set` refuse a dotted spelling they do not overwrite.**
  A settings file storing `box: {"env.X": …}` (or a top-level `box.env.X: …`) let
  `set box.env.X=…` through at exit 0, as though the edit replaced that entry; it writes
  `box.env: {X: …}` beside it, and the dotted entry stayed. Per keyspec §2a the dotted entry is
  now a bad entry like any other: the set reports it and writes nothing, exiting 1, and with
  `--force` it warns and writes, leaving the entry in place. **Exit code change:** these sets
  move from 0 to 1. An entry the edit lands at, the key itself or a table above it, is still exempt.
  A `set` of a pref whose `pref:` table holds the dotted spelling
  (`pref: {system.agent: …}`) is refused the same way (exit 0 → 1): the write lands beside the
  entry, which only a hand edit to the nested form cures.

- **A box and a workset may share a name.** Box and workset names are separate namespaces, and
  only a name already held by the same kind is refused. `box create --name`, `box register`,
  `kanibako register`, `box move`/`convert --name`, and `workset create` no longer refuse a name a
  workset (or, for `workset create`, a primary box) already uses, and the `--force` that bypassed
  that refusal is gone from `box register`, `kanibako register`, and `workset create`, where it had
  no other job. On `box create` and `kanibako create`, `--force` now only accepts a workspace nested
  in another box's tree. An auto-named box no longer skips a workset's
  name, so a box created in `~/solo` beside a workset `solo` is named `solo`, not `solo2`. A bare
  name held by both a primary box and a workset still resolves to the box, with no warning;
  noun-scoped `workset` commands reach the workset. Importing a workset whose name a primary box
  holds no longer warns.

- **`box remap`, `box move`, `box convert`, and `box duplicate` now say what they refuse.** The
  `--help` text and the README rows for the four relocation commands state the rules the code
  enforces: a destination inside a workset must be the box's own `{workset.workspaces}/<name>`, and
  `--force` does not override that; `remap` moves, copies, and deletes no workspace file; moving a
  box whose workspace is inside its workset to another workset needs `--move`, while an
  external-connected box changes workset in place; `--move` of an external-connected box is refused;
  and at `duplicate --to named` a leftover `{workset.workspaces}/<name>` or `{workset.boxes}/<name>`
  needs `--force`, while a name already registered in that workset is refused outright. Help text
  and the README only; no behavior changes. See *A leftover directory at `box duplicate --to named`
  needs `--force`; a registered name is refused* in [MIGRATION.md](MIGRATION.md).

- **A `set` refused for a dangling `@`-reference now says why the reference fails.** A reference to a
  declared key that the command's settings do not reach says so. Any other reference gets the
  keyspace's own reason, such as `'zzz' is not a valid agent (valid: …)` or `'zork' is not a declared
  agent key of 'agent.claude'`. Before, every agent-scope reference, real ones like
  `@agent.goose.provider` included, was reported as `no such config key in the keyspace`.

- **An `@`-reference to a name that is not a key stops a launch and `box show --effective`, naming the
  reference and the entry that holds it.** A bind destination `@meta.agent.home/x` used to mount at
  `/x`, a source `@box.nope/sub` mounted `/sub`, and an env value `/e@v\$q` became `/e$q`, all without
  a word. A reference to a declared key with no value still drops a whole-value entry and reads as
  empty inside a longer value. An escaped `\@` is a literal `@` and is not checked. See *An undeclared
  key in a settings file now stops the command, and the cure is a hand-edit* in [MIGRATION.md](MIGRATION.md).

- **A value where a category's map goes is refused where the file is read, naming the key and
  the file.** `caches: 5`, `masks: x`, or `transform_settings: 5` in any settings file (the system,
  workset, box or agent file) now stops a launch with
  the key and the file to edit. A category scalar used to be ignored without a word, and a
  `transform_settings` scalar dropped. A `null` there is unchanged: it leaves the whole category
  out. `agent info`, `show`, `list` and `get` still open such a file, warning where they would have
  used it. See *A value where a category's map goes is refused* in [MIGRATION.md](MIGRATION.md).

- **`create` inside a named workset makes a box of that workset.** Run from anywhere under a named
  workset's root, `kanibako create <name>` now makes a named box of that workset, with its
  workspace at `workspaces/<name>`. A path, no designation, `--standalone`, or `--name` naming a
  different box is refused there. A name the workset already holds is refused, compared case-blind.
  An interrupted create is finished with `create --recover <name>`. See *`create` inside a named
  workset's path space* in [MIGRATION.md](MIGRATION.md).

- **`box move`, `box convert`, and `box duplicate` tell a running box by its session and its container, not
  by a lock file alone.** Without `--force`, each refuses while a kanibako session holds the box's
  `.kanibako.lock` or the box's container is running, even with no lock file. A lock file that no session
  holds, left by a box that has stopped, no longer needs `--force`, and a standalone box's old root does not
  keep it after a move or convert. When no container runtime is available, or the runtime fails or prints
  output it cannot read, a lock file still refuses, and the warning says why. `box info` shows the lock as
  `ACTIVE`, `stale (no session holds it)`, or `none`; it showed `ACTIVE` for any lock file.

- **`box move`, `box convert --move <path>` and `box remap` refuse a destination inside a workset
  unless it is the box's own `workspaces/<name>`.** This applies to a box that is, or is becoming, a
  workset member. Any other path in that workset used to be accepted: its root, a directory directly
  under it, another name under `workspaces`, or a path under a repointed `workset.workspaces`. The
  files were copied there and again to `workspaces/<name>`, the box recorded only
  `workspaces/<name>`, and the copy at the path you named was left unrecorded. `box remap` to such a
  path recorded `workspaces/<name>`, which held nothing. All three now stop before writing anything,
  naming the path you gave and the path the box records. `--force` does not override this. See *A
  destination inside a workset must be the box's own `workspaces/<name>`* in
  [MIGRATION.md](MIGRATION.md).

- **`box convert --move` of an external-connected box is refused, as `box move` already was.** Its
  workspace is your own directory, which a relocation never copies. The command reported success and
  recorded a path that held nothing while your files stayed where they were. It now exits 1 and
  names `box remap` and `box convert` without `--move`. `box move` of a *locked* external box now
  reports the lock first and exits 2 (it exited 1). See *`box convert --move` of an
  external-connected box is refused* in [MIGRATION.md](MIGRATION.md).

- **`box move` and `box convert` refuse to land on a leftover directory of the box's name in the
  target workset.** A `workspaces/<name>`, `boxes/<name>` or vault directory that no registered box
  owns used to be adopted, and the moved box's files were merged into it. It is now refused before
  any write, naming the directory; `--force` does not override this. A box's own directories are
  exempt, and `box remap` is unaffected. See *A leftover directory of the box's name in the target
  workset is refused* in [MIGRATION.md](MIGRATION.md).

- **`box move` and `box remap` of a primary box keep its name.** Without `--name`, they renamed the
  box to the destination's basename (`box move beta ~/elsewhere/gamma` printed `Moved 'gamma'`), or to
  `beta2` when that basename was the box's own name. The box now keeps its name, and its vault with
  it. To rename, pass `box move --name <new>`. A move or remap onto a path where another primary box
  is registered is now refused, naming that box; before, one of the two boxes lost its registration.
  See *A primary box keeps its name when it moves* in [MIGRATION.md](MIGRATION.md).

- The undeclared-key refusal now lists each entry beside the settings file that carries it, instead
  of every file the resolve loaded; an entry no settings file carries is said to come from a
  non-file input. The system settings file and the site base file are now checked one file at a
  time too, like the box and workset files. A table where a single value belongs under an agent
  node (`agent: {claude: {model: {x: 1}}}`, or the same under `pref.agent:`) is now refused, naming
  the key and the file, in the system, site base, workset, box, and agent settings files. See *An
  undeclared key in a settings file now stops the command, and the cure is a hand-edit* in
  [MIGRATION.md](MIGRATION.md).

- Undeclared keys in the box and workset settings files are now checked one file at a time, and the
  error names the file. That includes a key another file's table hides from the merged result, for
  example `box.bindings: null` in `workset.yaml` under a box `bindings` table. When a parent and its
  child are both undeclared, only the parent is named. A key the launch's own audit can see keeps
  the launch's message. Plain `workset share list` now refuses such a file instead of listing it.
  See *An undeclared key in a settings file now stops the command, and the cure is a
  hand-edit* in [MIGRATION.md](MIGRATION.md).

- **A box designation that cannot be a box name is a path.** A designation such as `.hidden`,
  `foo.` or `a b` breaks the box-name rule, so it is resolved as a path and never looked up in the
  registry, by any command that takes a box, `box rm` and `box register` included. A missing one
  now fails with `Project path '<cwd>/<it>' does not exist.` (or, at launch, `no box at
  <cwd>/<it>. To create a new box, run:  kanibako create <it>`) instead of an unknown-name
  error. A `/` designation is a qualified `<workset>/<box>` name only when both parts are valid
  names, so `./gone` is a path too. A registered box whose name breaks the rule is reached by its
  path or from its directory, not by that name. See *A designation that cannot be a box name is a
  path* in [MIGRATION.md](MIGRATION.md).
- `kanibako shell -- <cmd>` runs `<box shell> -lc <cmd>` instead of `/bin/sh -c`. See *`kanibako shell -- <cmd>` runs your box's login shell, and `--agent shell -- <cmd>` runs the command* in
  [MIGRATION.md](MIGRATION.md).
- `shell` writes `~/AGENTS.md`; on any persistent shell launch, a `box.shell` with arguments or
  an `--entrypoint` given as one word with arguments no longer works (an ephemeral launch never
  accepted one, because podman's `--entrypoint` takes one program). See *A plain-shell box writes the canon to `~/AGENTS.md`* in
  [MIGRATION.md](MIGRATION.md).
- **The box notebook's entry file is `~/canon/notebook/LOCAL_CONTENTS.md`, imported by the
  handbook index `SYS_CONTENTS.md`.** In 1.8.0-rc2 it was `MY_CONTENTS.md`, imported from
  `COLLECTION.md`. A prerelease leaves old copies in each box, in the system handbook, and in the
  staged box mold, so the notebook does not load and new boxes get both entry files until you
  update them; see *The packaged canon book is `charter`, and the handbook lost a level* in
  [MIGRATION.md](MIGRATION.md).

- **A settings path key set to `<None>` is reported as `<None>`, not as the word "None".** In
  1.8.0-rc2 a `config.*` or `system.*` path key written with an empty value (`config.data:`) was
  refused as *"config.data is set to 'None', which is a BARE RELATIVE path"* — the message quoted
  the word `None` as though it were a path you had typed, over the value you had actually written.
  It now reads *"config.data is set to `<None>`, which is not a path"*, and names the cure that
  follows from what `<None>` means: delete the line to take the default, or set a path.

- **A settings entry at the destination of one of kanibako's internal binds is refused.** In
  1.8.0-rc2 a `box.bindings.ro` entry at `/opt/kanibako/kanibako` replaced the in-box `kanibako`
  command with whatever it mounted, and an entry at another internal destination (the secrets
  snippet, the kickoff file, the packaged canon, the generated `storage.conf`) was accepted the
  same way, and a `box.masks` entry on a parent directory (`/opt/kanibako`, `~/canon`) removed the
  bind without a word. Such an entry, in any dest-keyed category, whether a source or `null`, and
  including one spelled with `.`, `..`, or a doubled `/`, now stops the command, naming the entry
  and its file, and so does a mask above one of these destinations, naming the bind it would
  remove. A mount collision that involves one of these binds no
  longer offers to suppress it. `kanibako workset share add` refuses such a destination too, and
  writes nothing; in 1.8.0-rc2 it answered `Added`. It refuses in its own words rather than the
  resolve's, because the resolve's cure — *remove the entry* — asks you to delete something that was
  never written, in a file that may not exist yet. It names the destination you gave and tells you
  to choose another. The refusal a settings file meets is unchanged. See *An entry at the destination of
  one of kanibako's internal binds is refused* in [MIGRATION.md](MIGRATION.md).

- **kanibako's own text uses American spelling.** Printed and raised messages, identifiers,
  comments and documentation now read *behavior*, *recognized*, *canceled*. One message shipped in
  v1.7.2 changes: declining the confirmation of `kanibako rig rm` printed `Cancelled.` and now
  prints `Canceled.`. The exception raised when a user cancels a prompt,
  `kanibako.errors.UserCancelled`, is renamed `UserCanceled`, with no alias; see
  *`kanibako.errors.UserCancelled` is renamed `UserCanceled`* in [MIGRATION.md](MIGRATION.md).

- **A capitalized agent node you write is accepted, with a warning, as the lowercase node.** In
  1.8.0-rc2, `agent: {Claude: {model: opus}}` in the system settings file was not a key: `kanibako
  system show` listed it as undeclared, and a launch did not refuse it but never read it either —
  the value sat at a node the active agent does not reach. A typed `kanibako workset set <ws>
  pref.agent.Claude.model=…` was refused as *"'Claude' is not a valid agent"*. Such a node —
  `agent.<Node>` in a settings file, `pref.agent.<Node>` in a working set's or box's file, or a
  typed key such as `kanibako system set agent.Claude.model=…` or `… pref.agent.Claude.model=…` —
  is now read as its lowercase node (`agent.claude`), and every command that reads it warns, naming
  the file (or the command line) and both spellings. It is short-term relief: rename the key. A
  file spelling one node two ways (`Claude:` beside `claude:`, or `nav+Claude:` beside
  `nav℘claude:`) is refused, naming both. A capital node that kanibako's own code builds is refused
  as an unknown agent, and the refusal names the lowercase spelling. See *An agent's store
  directory and cascade slot are its name in lowercase* in [MIGRATION.md](MIGRATION.md).

- **`agent show`, `info`, `list` and `get` refuse an agent settings file with an undeclared key,
  as the launch does.** In 1.8.0-rc2 a scalar under `self:` that is not a key of that agent
  (`zippity: 1`) was refused only where kanibako resolved a box's settings — starting a box, or
  `box show --effective`; `agent show`, `info`, `list` and `get` listed it (`zippity = 1`, rc 0).
  Each of them now stops with rc 1, naming the file, the agent and the key, and `agent list`
  (without `-q`, which reads no file) stops at the first such file. This holds for a persona
  agent's file (`nav+claude`) too, judged against its harness's keys. Their refusal of a table
  nested under `self:` now names the agent
  (`agent.claude.<table>`) where 1.8.0-rc2 printed `agent.<agent>.<table>`. `agent list` (without `-q`)
  also refuses a folder under `agents/` whose name is not a legal agent name (`claude.bak`, `bad
  name`), where 1.8.0-rc2 listed it: the error names the folder's path and says to rename it or
  move it out. `kanibako agent reset <agent> --all` still clears a refused file, and the message
  names it (see *The `agent` verbs refuse an agent file with an undeclared key, as the launch
  does* in `MIGRATION.md`).

- **A bare agent key refused at workset scope names the exception to "all agents".** `workset set
  <ws> transform=…` (and every other bare agent key, for `set`, `get` and `reset`) still refuses and
  still points at system scope for all agents, or `pref.agent.<agent>.<key>` per box. It now adds
  that an agent whose plugin sets its own default for the key needs `agent.<agent>.<key>` at
  system scope (see *An agent plugin's own default for a key beats `agent.default.<key>`*).

- **A plugin's `behavior:` row can leave a key to `agent.default`, and the shipped plugins do for
  `model` and `endpoint`.** claude's, codex's and goose's `model` and `endpoint` rows set no value,
  so each agent inherits `agent.default.model` and `agent.default.endpoint`: `<None>` unless you
  set them, and a launch then emits nothing for them. goose's `provider`, which `agent.default`
  does not declare, is `null`. `kanibako box show --effective` now omits all of these when nothing
  sets them. In 1.8.0-rc2 these rows were `""`, except claude's and codex's `model`, which were
  `opus` and `gpt-5.5` (see *Kanibako no longer chooses a model for your agent*); `--effective`
  showed an empty value for the others and that model for claude and codex. For plugin authors:
  `TargetSetting.default` may now be `None` (`<None>`) or `UNSET` (no default; the key inherits
  `agent.default.<key>`), and the floor the launch reads is `descriptor_floor()`. In the defaults
  file, a row for a key `agent.default` declares may omit `default:` to inherit it, and its
  `default: null` is refused, naming the file and the key, when `agent.default` already declares
  `<None>` for it. Any other row still must write its `default:`, as a string or `null`.

- **The base images (`kanibako-{min,oci,lxc,vm}`) are built and released from this repo.** Their
  sources moved in from the former `kanibako-images` repo, with its history, under `images/`. One
  tag now drives both releases: an rc tag publishes the `:X.Y.Z-rcN` images, and the final tag
  verifies them, publishes to PyPI, then promotes them to `:X.Y.Z`, `:latest` and `:edge`. Each
  image bundles the cli wheel built from the tagged commit instead of installing a PyPI release,
  so an rc image no longer waits on PyPI. A pull failure's error now points at `images/` in this
  repo for building a custom base.

- **The plain-shell box resolves under the `shell` pseudo-agent, not the `general` template
  slot.** `agents/general/agent.yaml` is now `agents/shell/agent.yaml`, and `$AGENT` inside a
  plain-shell box is `shell`. The old slot was never a declared key — `agent.general.*` was
  refused by the closed keyspace — while `agent.shell.*` is (spec §2d, "Pseudo-agent(s)"), so
  a plain-shell launch resolves a real node rather than an undeclared one. Clean break,
  documentation-only migration: nothing renames the directory for you, and there is no fallback
  read of the old one — see MIGRATION.md ("The plain-shell store is `<data>/agents/shell/`, and
  `{$AGENT}` in a plain-shell box is `shell`") for the hand move.

- **The built-in plain-shell target is named `shell`, not `no_agent`.** `--agent no_agent`
  is now `--agent shell`, and the `kanibako.agents` entry point is gone — the target is
  seeded directly by discovery instead (the built-in is a category, not a
  carve-out). The old spelling is refused, never translated. The D6 reservation
  still refuses `shell` (and `default`) as a plugin, persona or harness name. A shell box
  resolves its target like any other agent's, but the built-in installs no binds, creds,
  or layer-2 template — the tier exists and `agent.shell.*` resolves, which is the whole
  of the change. See MIGRATION.md (same section) for the re-spelling.

- **A plain-shell box no longer takes a per-agent template seed by default.** In 1.7.2 a new
  plain-shell box was seeded from its slot's agent-store template, `<data>/agents/general/template/`
  or `<data>/agents/no_agent/template/`, through the source key `agent.general.template` — a key
  the keyspace never declared. That slot is now the `shell` pseudo-agent (above), whose declared
  template key `agent.shell.template` defaults to `<None>` (spec §2d). A template layer whose
  source is `<None>` is skipped (spec §2a), so a shell box is seeded from the system template and,
  for a primary or named box, the workset template, and its handbook chapter likewise takes no
  agent layer. To keep a per-shell template, move the files to
  `<data>/agents/shell/template/box/home` and set `agent.shell.template` to
  `@config.agents/shell/template` with `kanibako system set`; or move them to the system
  template (`<data>/global/template/box/home`, which seeds every new box) or a workset's
  `template/box/home` — see MIGRATION.md ("The plain-shell store is `<data>/agents/shell/`, and
  `{$AGENT}` in a plain-shell box is `shell`") for the commands. Boxes that already exist are
  unaffected: seeding happens once, at create.

- **A plain-shell box takes its multiplexer from `agent.shell.bootstrap`, not
  `agent.default.bootstrap`.** In 1.7.2 a plain-shell box inherited the all-agents
  `agent.default.bootstrap`, so setting it (to `zellij`, say) changed plain-shell boxes too. The
  `shell` pseudo-agent now supplies its own value, `agent.shell.bootstrap`, which is `tmux`
  (spec §2d), and a value a tier supplies is not overridden by the all-agents default. A
  plain-shell box therefore keeps `tmux` whatever `agent.default.bootstrap` says; with neither
  key set nothing changes. To change plain-shell boxes, set their own key:
  `kanibako system set agent.shell.bootstrap=zellij` (or `=none`). `agent.shell.run_args` and
  `agent.shell.transform` are now supplied as `<None>` as well. That changes no launch: the
  plain-shell target declares no plugin descriptor, so a plain-shell launch passes no agent
  arguments and patches no binary, and uses neither key. See MIGRATION.md ("The
  plain-shell store is `<data>/agents/shell/`, and `{$AGENT}` in a plain-shell box is `shell`").

- **A `bootstrap` of `null` or `""` now means no bootstrap program, for every agent.** In 1.7.2
  either one fell back to `tmux`, as if the key were not set. Both are now values (spec §2h keeps
  `""` distinct from unset), and both behave like `none`: the box runs in the foreground, and
  `--persistent`, `--detach` and `kanibako code`'s background start are refused. This holds at
  every scope that can set the key, from `agent.default.bootstrap` in the system settings file to
  a box's or a workset's `pref.agent.<agent>.bootstrap`. The refusal now names the setting that
  gave the empty or `none` value — the agent's own key, `agent.default.bootstrap`, or a box's or a
  workset's pref of either, with its file — and how to give the agent a program; a `none` box that
  is already running no longer points you at `kanibako start`, which would refuse again, and says
  that a changed setting applies from its next launch. The "not installed in the image" stop names
  that same setting, not `agent.default.bootstrap`. See MIGRATION.md ("A `bootstrap` of `null` or
  `""` means no bootstrap program").

- **A plain-shell box no longer reads `agent.default` values.** A plain-shell box inherited
  every declared `agent.default` value it did not set itself: in 1.7.2, `model`, `endpoint`,
  `continue_mode`, `auto_approve` and `allow_helpers`; in 1.8.0-rc2, `model`, `endpoint`,
  `continue_mode`, `access`, `allow_helpers`, `run_args`, `transform`, `transform_settings` and
  `canon` (for `bootstrap` and `template`, see "A plain-shell box takes its multiplexer from
  `agent.shell.bootstrap`, not `agent.default.bootstrap`" and "A plain-shell box no longer takes a
  per-agent template seed by default" above). In both it also inherited every `agent.default`
  category entry: `bindings`, `caches`, `seeded`, `synced`, `masks`, `env` and `secret_path`, plus
  `shared` in 1.7.2 and `common` in 1.8.0-rc2. The `shell` pseudo-agent now reads only its own
  tier (spec §2d: only true agents inherit from `agent.default`). In 1.8.0-rc2, repointing
  `agent.default.canon` also moved a plain-shell box's handbook chapter; it no longer does, because
  `agent.shell.canon` is `@config.agents/default/canon` (set `agent.shell.canon` to move it). The shell tier supplies `model`, `endpoint`
  and `continue_mode` itself, as `<None>`, and its own `env.TERM`, the host's `$TERM` as for every
  agent. `agent.default` values still reach every true agent. See MIGRATION.md ("The plain-shell
  store is `<data>/agents/shell/`, and `{$AGENT}` in a plain-shell box is `shell`").

- **`kanibako shell --persistent` and `kanibako start --entrypoint` use the bootstrap of the
  box's own agent.** In 1.7.2 these launches, which run no agent program, read the plain-shell
  slot's settings and then `agent.default.bootstrap`, so a value set for the box's agent
  (`agent.claude.bootstrap`, say) did not apply to them. They now read the same value
  `kanibako start` uses to decide whether a launch is persistent. See MIGRATION.md ("The
  plain-shell store is `<data>/agents/shell/`, and `{$AGENT}` in a plain-shell box is `shell`").

- **The shipped charter and handbook read more cleanly.** The charter no longer repeats the session-handoff note or
  the mailbox paths its channels table already gives, and several handbook typos and a broken bold heading are fixed.
- **The shipped handbook's `STATE_CLEANUP` archives devnotes entries verbatim; any other change to
  devnotes needs the user's approval first.** Its handbook table no longer marks `state/status.md` as
  loaded at session start; nothing loads it.
- **The shipped `STATE_CLEANUP` procedure gains a step: correct references in other documents before
  archiving an element.** Every box receives this procedure in its handbook, and until now it checked
  only what a departing element itself owed — nothing told the reader to fix the documents that restate
  its information. A record that had been archived correctly could therefore leave a false restatement
  behind as the surviving copy, which is exactly how a ratified decision was lost here for three days.

- **`box duplicate --to` takes the mode names: `default` is now `primary` and `workset` is now
  `named`.** `--to standalone` is unchanged. `default` and `workset` were never modes — the modes
  are `primary`, `named` and `standalone` — so `--to` now takes exactly those three. Clean break:
  the old spellings are refused at argument parsing (rc 2, and the error lists the valid choices),
  never translated. See `MIGRATION.md` § *`box duplicate --to` takes the mode names:
  `primary`, `named`, `standalone`*. `box convert`'s help no longer calls its targets modes.

- **The `code --remote` dispatch wrapper moved from the data store to the cache root.**
  `podman-dispatch` is regenerable output and now lives under `system.cache` (default
  `$XDG_CACHE_HOME/kanibako/vscode-remote/bin/`); repointing `system.cache` moves it. Run
  `kanibako code --remote` once to regenerate it and re-point `dev.containers.dockerPath` — see
  `MIGRATION.md` § *The `code --remote` wrapper moved from the data store to the cache root*.

- **`box move`, `box convert`, `box duplicate`, `box extract` and the vault snapshots copy a
  symlink as a symlink.** In 1.7.2 and 1.8.0-rc2 these copies followed every link: a link to a
  directory became a full copy of that directory, a link to a file became a copy of the file, and
  a dangling link stopped the copy — for `box move` and `box convert`, the whole relocation. Each
  link is now copied with exactly the text it had, absolute or relative, dangling or not, and a
  linked directory is never entered. The exception is a relative link that, where it lands, is
  itself the source of one of the box's bind mounts: the host resolves it, so `box move`,
  `box convert`, and `box duplicate` rewrite its text to reach the same host path from its new
  place. When the box's settings do not resolve, every link keeps its text and a `Note:` says so.
  `box vault restore` puts links back the same way, as does a vault snapshot that falls back to a
  plain copy because `rsync` is missing or failed (the `cp` and `rsync` snapshots already kept
  them). `box extract` keeps an absolute symlink, or one leading out of the archive, as written; in
  1.7.2 and 1.8.0-rc2 one such link failed the whole extract with `Error: Failed to extract
  archive`. It still refuses a hard link that leads out of the archive. `box duplicate --force` onto
  an existing directory no longer writes through a link already there, and never copies a file into
  a directory of the same name; a link from the source replaces an existing file or link of its
  name, never an existing directory. An entry it cannot copy is reported: `box duplicate` copies
  everything else, then stops with `Error: Could not copy the workspace <src> to <dst>; …` and names
  the entries, exit code 1. In 1.7.2 and 1.8.0-rc2 a failed workspace copy ended in a Python
  traceback, except a duplicate into a primary box from another mode, which printed the raw list of
  failures. See `MIGRATION.md` § *`box move`, `convert`, `duplicate`, and `extract` copy a
  symlink as a symlink*.

- **`box duplicate --to named` refuses an occupied destination without `--force`.** An existing
  `workspaces/<name>` (unless `--bare`) or `boxes/<name>` in the working set now stops the
  duplicate with `Error: destination already exists: <path>` and `Use --force to overwrite.`, as
  `box duplicate` already did into a primary box. With `--force`, the duplicate merges
  into it as before.

- **`box duplicate --to standalone` refuses an existing destination without `--force`.** This
  also covers a standalone source duplicated without `--to`. Any existing `<dst>`, even an empty
  one, now stops the duplicate before the prompt with `Error: destination already exists: <dst>`
  and `Use --force to overwrite.`, as the other modes do. Before, the copy merged into it, or
  ended in a `FileExistsError` traceback when `<dst>/workspace` existed. `--to primary` gives
  the same refusal, now before the prompt. `--bare` skips the check. See `MIGRATION.md` §
  *An existing directory at `box duplicate --to standalone` needs `--force`*.

- **An agent plugin's own default for a key beats `agent.default.<key>`.** A value a plugin
  declares now sits at `agent.<agent>.*`, above the `agent.default` tier, so a user's
  `agent.default.<key>` no longer reaches an agent whose plugin sets its own default for that key:
  claude's `transform` (`tweakcc`) and each shipped agent's `label`. `agent.<agent>.<key>` still
  overrides the plugin. In 1.8.0-rc2 the plugin's default sat at `agent.default`, so a user's
  `agent.default.transform` (for example `kanibako system set transform=…`) replaced claude's
  `tweakcc`; `label` is new since 1.8.0-rc2. Upgrading from 1.7.2 changes nothing here for the
  shipped agents, which declared neither key then; only a third-party plugin's own defaults move
  above `agent.default`. A key the plugin sets no default for, such as `model` or `endpoint`,
  still takes a user's `agent.default.<key>`.
  `agent.default.{model,endpoint,run_args,transform}` are now supplied as a present `<None>`
  rather than left absent. See `MIGRATION.md` § *An agent plugin's own default beats
  `agent.default`*.

- An agent plugin that declares no `descriptor` or no `default_entrypoint` is now skipped at
  discovery with a warning naming the missing half; every other agent and `kanibako setup` still
  work. In 1.8.0-rc2 a plugin with an entrypoint but no descriptor (a 1.7.x hook plugin) launched
  its own program with no arguments.

- `kanibako agent set --null <key>` writes a present `null` to that agent's own file, the same
  write `system set --null agent.<agent>.<key>` makes. In 1.8.0-rc2 it was refused.
  `--null <key>=<value>` is refused and writes nothing, naming the whole token, as at system
  scope. A bind-shaped category is still refused by name. See *Fixed: two `--null` CLI
  bugs* in [MIGRATION.md](MIGRATION.md).

- **A `TargetSetting` built in Python with no `default` now inherits `agent.default`, instead of
  shadowing your value with an empty string.** In 1.8.0-rc2 `TargetSetting.default` defaulted to
  `""`, so a row a plugin built in Python without naming a default floored its key at `""` at
  `agent.<agent>.<key>`, above a user's `agent.default.<key>`. It now defaults to `UNSET`: a key
  `agent.default` declares (`model`, `endpoint`, `transform`, `label`, and the rest) inherits
  `agent.default.<key>`, and any other key (goose's `provider`, say) is refused by name at launch,
  the same refusal a defaults-file row without `default:` gets. `kanibako agent info` and
  `agent show` do not refuse; they show core's `agent.default.label`. An explicit `default=""` is
  still a floor and still wins. See *A `TargetSetting` built in Python with no `default` inherits
  `agent.default`* in [MIGRATION.md](MIGRATION.md).
- **A `null` `workset.vault_ro`, `workset.vault_rw`, `workset.canon`, `workset.template` or
  `workset.channelroot` now means no directory.** Before, each was read as unset and took its
  default directory. A null vault arm now creates no vault directory and mounts no vault for that
  arm. A null `canon` or `template` skips that layer when a workset is stamped. A null
  `channelroot` leaves out the three `~/channels/workset/*` binds, and each launch warns once,
  naming `workset.channelroot` and the file that set it. `box move` and `box convert` into a
  workset or standalone root whose vault arm is null leave the box's existing vault directory where
  it is and print its path. Before, they copied its contents into the default directory. A
  standalone box whose `<root>/vault/` folder still holds data under an arm set to `null` keeps
  that data through `box move`, `box convert`, `box rm --purge` and `box purge`, each of which
  names what it left. See *A `null` workset vault, canon, template, or channel root means no directory* in
  [MIGRATION.md](MIGRATION.md).

- **A settings file that stores an entry which is not a key now stops `set`, and `--force` means
  something.** `set` reads every settings file the command resolves, and a bad entry in any of them
  refuses the write: it names the file and the entry, writes nothing, and says `--force` will set
  anyway. `--force` then warns and writes, and the entry stays — removing it is still a hand edit,
  because `set` never rewrites what it did not judge. The refusal has one exception, and it is about
  the value rather than the file: an entry the edited value's own `@`-chain depends on is a **hard
  error that `--force` does not override**, since storing that value would store a value that
  resolves through a name that is not a key. `workset set ws1 workset.canon=@workset.bogus/x`
  against a `workset: {bogus: …}` entry is refused either way, and the refusal names the broken
  upstream so it can be repointed. `get` warns on the same entries and reads on, and says nothing
  about the tables the cascade drops. Covers the `system`, `workset`, `box`, and `agent` scopes.
  Does not cover the per-agent file, whose own reader already refuses an undeclared entry, and does
  not cover `config set`, which judges the bootstrap config file instead. See *`set` refuses while a
  settings file it reads stores an entry that is not a key* in [MIGRATION.md](MIGRATION.md).

- Plain `show` now flags, in one line, a top-level table in its settings file that the launch drops
  at that scope but `get` still reads from — a `system:` table at the workset noun, an `agent:` table
  at the box noun. `meta:` and the binding-derivations node are not named, because no read verb
  answers from them.

- `--force` on a scope's `set` is now the flag above. It was already accepted there and read by
  nothing, while its help described a confirmation prompt that `set` never asks for; `reset`'s own
  `--force` is unchanged and still means "skip the confirmation".

- `kanibako.targets.discover_targets`, `get_target`, and `resolve_target` no longer take a
  `project_path` argument. Discovery reads only installed packages, so the argument was ignored;
  a caller that passes it now gets a `TypeError`. Drop the argument.

- A seed layer that holds a symlink is refused by the copier every template fill uses, so the refusal now
  reads "template source … is a SYMLINK" and names its cure: replace the symlink with a real file or remove
  it. The same symlinks are refused as before.

- **An agent's name keeps the case its plugin declares; the node kanibako spells from it is
  lowercase.** An agent has two spellings and they were the same one. `--agent Claude` was refused
  with *"Agent 'Claude' is not installed"* — naming the plugin that was installed, in the case its
  own documentation uses — while a plugin that called itself `Shell` wrote its store to
  `<data>/agents/Shell/`, one case-insensitive filesystem away from the `shell` pseudo-agent's own
  store. The two are now separate: **the name is the plugin's, in its own case**, and **the node —
  the `agent.<agent>.*` cascade slot and the `<data>/agents/<agent>/` store directory spelled from
  it — is that name in lowercase**. So an agent is found however you capitalize it, and it is
  stored in exactly one place whatever case it declares. ⚑ **Nothing moves for the agents kanibako
  publishes**: `claude`, `codex` and `goose` declare lowercase names already, and a lowercase name
  is its own node. A plugin that declares a capital does move its store, and the keys naming it
  must be re-spelled — a key stored at the old capital in a settings file reaches the node only
  with a warning — see *An agent's store directory and cascade slot are its name in lowercase* in
  [MIGRATION.md](MIGRATION.md). ⚑ Reserved names go by comparison too: a plugin calling itself
  `Shell` is now skipped with the same warning `shell` gets, because it claims the same store.

- **Two agent plugins whose names differ only in case are no longer decided by install order.**
  They collapse to one node, so they claim one store directory and one cascade slot. Where both
  arrive through the same discovery route — two entry points, or two `kanibako.plugins.*`
  sub-packages — the second is **skipped with a warning naming both spellings**, instead of
  silently winning or losing depending on the order the metadata happened to come back in. Between
  the routes the entry point wins: it registers first, and the namespace scan only fills a node
  nothing has claimed.

- **A user-typed agent spelling reaches the node however it is capitalized — and a re-cased
  reserved name is refused however it is capitalized.** `agent.Claude.model` reads the `claude`
  node instead of answering *unknown agent*, and `kanibako agent show Claude` reads the
  `agents/claude/` store the launch writes instead of the `agents/Claude/` directory it never
  opens. `kanibako system set agent.Claude.model=…` now writes the `claude` node too; through
  1.8.0-rc2 it wrote `agents/Claude/`, which no launch reads, so a value set that way is still
  there and still unread — set it again and delete that directory. `agent.Default.*` is now
  `agent.default.*`, the any-agent tier, and `kanibako agent Default …` addresses that tier as
  `kanibako agent default …` does. `box create --agent navigator+Claude` checks the persona
  store's `navigator/claude/` entry, the one the launch reads, and `start --agent Claude` at a box
  already running `claude` reattaches instead of refusing a different agent. Only the harness
  folds: a persona segment keeps the case you typed, and key names outside the agent segment stay
  case-sensitive. The reservation folds the same way, so `--agent Default` and
  `--agent Shell+claude` are refused as a RESERVED pseudo-agent name, and `--agent Shell` selects
  the plain-shell box exactly as `--agent shell` does — one identifier, one answer, whatever its
  spelling. `shellx` and `defaults` are still ordinary names; the rule was never a prefix test.
  ⚑ **A key folds with a warning, typed or stored** — see *A capitalized agent node you write is
  accepted, with a warning, as the lowercase node*.

- **A box name is stored in the case you typed it.** `kanibako create --name Foo` folded the name
  to lowercase before it validated, registered or displayed it, so the box was `foo` and a capital
  letter was unreachable in a box name. The name is now validated and stored exactly as given — at
  `create`, at `box move --name`, at `box convert --name` and at `box duplicate --name` — and the
  box directory, the vault directories and the container kanibako names for it all follow the
  stored spelling. Nothing that was accepted before is refused now: names still collide **without
  regard to case**, so `--name Foo` is still turned away when `foo` is taken, and the refusal
  names the spelling actually stored. Where a box is registered a second time under a different
  case — a directory renamed `foo` → `Foo` — the registry row is replaced rather than joined, so
  one box never occupies two rows.

- **BREAKING: a standalone box's name keeps its project directory's case, and that name is
  re-derived on every command — so this reaches boxes that already exist.** A standalone box is
  named `<kuid>_<leaf>`, where the leaf is the project directory's current basename; the leaf was
  folded to lowercase and now is not, while the kuid half stays lowercase. The two halves are
  opposite deliberately: a leaf carries a name you chose, a kuid has one spelling of its own. A
  box in a directory called `MyProject` therefore reads `k3xy0_MyProject` on the first command
  after upgrading, where it read `k3xy0_myproject` before. Every registry lookup compares without
  regard to case, so the entry written under the old spelling still resolves and is rewritten the
  next time the box is registered — but **a box's channel mailbox and global share are directories
  named for the box**, and on a case-sensitive filesystem those move. One `mv` per affected box
  carries the messages across; see *A standalone box's name keeps its project directory's case* in
  [MIGRATION.md](MIGRATION.md). Unaffected if your project directories are already lowercase.
  ⚑ A fully-formed `--name <kuid>_<leaf>` accepts a capital in the leaf as well — the standalone
  name grammar admitted no uppercase at all, which was the retired fold written into the grammar
  itself. The kuid half of such a name is canonicalized to the kuid's one spelling — lowercased,
  with Crockford's input substitutions applied (`o`→`0`, `i`/`l`→`1`), so `--name k3xyo_foo` is
  stored as `k3xy0_foo`.

- **BREAKING: a variable named by both `env.<VAR>` and `secret_path.<VAR>` now refuses the launch,
  naming both keys.** The two families deliver to the same place — one environment variable inside
  the box — and until now setting both silently gave the secret the variable: podman received the
  `env` value through `-e`, and the box-side shim that reads a mounted secret ran `export <VAR>=…`
  at agent start and overwrote it. Nothing said so, and nothing named either key. That outcome was
  an accident of the order two unrelated mechanisms happen to run in, so it was never a precedence
  to rely on, and the keyspace defines none between the families. kanibako refuses the launch
  instead, names every `env` key and every `secret_path` key involved, and tells you to keep exactly
  one — `secret_path` when the value is secret material kanibako must never read, `env` otherwise.
  Every scope pairing refuses alike: `box.env.TOK` against `system.secret_path.TOK` is the same
  refusal as two keys in one file, because the two are different keys and no cascade can reduce the
  pair to one. `kanibako box show --effective` resolves the same settings and reports the same
  refusal without starting anything. A per-run `-e VAR=VALUE` is the `env` family's command-line
  level rather than a key, so it is never half of this pair and is unaffected; and a
  `secret_path.<VAR>: null` — *this endpoint needs no token* — declares no variable at all and
  cannot contend for one. **It cannot fire on a default install:** nothing kanibako or its agent
  plugins ship names one variable with both families. See *A variable named by both `env` and
  `secret_path` is refused* in [MIGRATION.md](MIGRATION.md).

- **`kanibako workset show --effective` now fails on a working set file it cannot resolve, instead
  of printing what it could read and reporting success.** Rendering the derived binding means
  resolving the file the way a launch would, and that resolution is strict: an unknown `$VAR`, a
  reference to something that is not a key, or a category table of the wrong shape stops it. Those
  files used to reach this view untouched, because the plain listing is a straight read of the YAML
  and expands nothing — so a working set whose binding was sourced at, say, `$NOPE/y` was never
  resolved at all: the view printed the scalar values it could read and exited 0. It now prints
  `Error: Unknown variable: $NOPE` and exits **1**. The
  change is not limited to working sets that use `common` / `caches` / `seeded`: the resolution
  happens before kanibako knows whether there is anything to derive. Nothing about which values are
  correct has changed — what changed is that a view whose whole promise is *these are the resolved
  values* no longer reports success over a file it failed to resolve. `kanibako workset show`
  without `--effective` is unaffected and still prints the file as written. See
  *`workset show --effective` exits 1 on a working set file it cannot resolve* in
  [MIGRATION.md](MIGRATION.md).

- **BREAKING: kanibako no longer picks an agent for you.** When nothing named one — no `--agent`, no
  box or workset `pref.system.agent`, no `system.agent` — the *installed-agent count* used to decide:
  exactly one installed plugin launched implicitly, zero or two-or-more was an error. The count now
  decides nothing. A launch nobody pointed at an agent stops with exit status 1, and prints one of two
  messages that say different things on purpose:

  - `system.agent` **unset**, meaning setup has never chosen one: `No default agent is configured
    (system.agent is unset).` — followed by `kanibako setup`, the cure.
  - `system.agent` **null**, meaning a settings file declined to set a default: `No default agent is
    set` — followed by how to name one, `--agent <name>` or `pref.system.agent`.

  The install that pays for this is the one with a single agent plugin, which used to launch with no
  setup at all: run `kanibako setup` once, or pass `--agent <name>` per run. `kanibako shell` still
  needs no agent and still reaches the container. `setup`'s "skip" option now warns and asks you to
  confirm however many agents are installed, where it used to waive both at exactly one.

  ⚠️ `pref.system.agent: null` does not build a plain-shell box — it is the second refusal above.
  Nothing you could do in 1.7.2 stopped working: `pref.*` did not exist there, so `null` never
  reached a plain shell in any released version — that reading of `null` was introduced during the
  1.8.0 rc series and withdrawn before the release. The plain-shell box is reached the way 1.7.2
  reached it, by NAMING the `no_agent` pseudo-agent: `--agent no_agent`, or
  `kanibako box set pref.system.agent=no_agent` (1.7.2 spelled that `box.agent_name: no_agent`,
  now retired). Note too that YAML reads `null`, `Null`, `NULL`, `~` and a key left blank after its
  colon all as null, so a typo lands on that refusal; `None` and `none` are strings and ask for an
  agent by that name instead.

- **The saved OAuth browser session is kept with the state, not the data.** The Playwright session
  that an automated `claude` re-authorization reuses — cookies and localStorage — was written to
  `<config.data>/browser-state/context.json`. It now lives under `system.state`, at
  `<system.state>/browser-state/context.json`, which on a default install is
  `~/.local/state/kanibako/browser-state/context.json`. The file is a cookie jar: nothing in it is
  yours, it is worth nothing on another machine, and losing it costs an authorization rather than
  anything you made — which is what the state store is for, while the data store holds what you
  authored and would carry to another host. The automated refresh is the only thing that writes it,
  and it starts from scratch at the new location; nothing is required of you. ⚠️ If a
  `browser-state` directory exists at the old path, nothing reads or clears it any more — delete
  it, since it holds session cookies.

- **BREAKING (canon layout): the packaged core tome is `charter`, not `bible`, and the handbook
  lost a level.** In every box, `~/canon/bible/` is now `~/canon/charter/`; the chapter names
  (`general`, `agent`, `workset`, `box`) and `ROM_CONTENTS.md` are unchanged, so only the book root
  moves. Two things move *within* the books, and they are the ones that need a person: each
  chapter's entry file now sits at the chapter root rather than under `directives/` — the box guide
  is `charter/general/ROM_GENERAL.md`, and `charter/general/directives/` holds a new `IDENTITY.md`
  — and the handbook's per-scope entry files do the same, so a scope's own canon contribution
  directory wants `<scope>/canon/handbook/SYS_<SCOPE>.md` where it used to want
  `…/handbook/directives/SYS_<SCOPE>.md`. The charter arrives by read-only bind and re-lays itself
  out on the next start with nothing to do; **the handbook chapters are host-side files you own, and
  nothing moves them for you.** A chapter left at the old path is not an error — the index simply
  names nothing there, so it is silently never read. Plugin packages move with it: a plugin's own
  chapter is `data/rom/ROM_AGENT.md` and its store payload `data/base/canon/handbook/SYS_AGENT.md`,
  and a plugin still shipping the nested position now has its chapter refused outright rather than
  half-delivered. Boxes made by an earlier prerelease also keep the old hook paths in their own
  `~/.claude/settings.json`, which is the box's file and therefore yours to update. `MIGRATION.md`
  carries the per-file table and the commands.

- **BREAKING (config files): `kanibako_config.yaml` → `kanibako.cfg`, and `config_base.yaml` →
  `base.cfg`.** The user bootstrap config keeps its directory (`$XDG_CONFIG_HOME`, or `~/.config`
  when that is unset) and the site config keeps `/etc/kanibako/`; only the names change. Nothing
  inside either file changes, so migrating is `mv` and nothing else. **`settings_base.yaml` is
  unchanged** — and that is the point of the new extension rather than an accident of it: `.cfg`
  now marks Layer 1. A `.cfg` file holds the `config.*` bootstrap paths kanibako must resolve
  before it can find anything else, and holds nothing but those; a settings file is `.yaml`. The
  two files in `/etc/kanibako/` now say which layer they belong to. Clean break, no auto-detection
  of the old name: a file left under the old name is not read, not reported, and not mentioned at
  launch, so a host whose `config.data` pointed elsewhere comes up looking empty rather than
  misconfigured. See MIGRATION.md § *The bootstrap config files are renamed: `kanibako.cfg`
  and `base.cfg`*.

- **`kanibako system defaults` names a different file in its `source` column.** Every path literal
  kanibako ships moved into one module, so the provenance that column reports now reads
  `bootstrap.py (config tier)` / `bootstrap.py (system tier)` where it read `paths_defaults.py`. The
  values, scopes and keys are unchanged — only the file named as declaring them. Nothing else about
  the command moved. If you parse that column, it is the one thing to re-point.

- **The agent plugins now bound the core they accept: `kanibako-cli>=1.8.0.dev0,<2.0`.** Previously
  every plugin declared a bare `kanibako-cli`, so nothing stopped pip from installing a plugin beside
  a core it was never built against — you found out from a startup warning naming the skipped agent,
  or, in the other direction, from a failure somewhere later. A resolver now refuses the pair up
  front. This does not help on the way *into* 1.8.0, because the wheel doing the resolving is the old
  unbounded one; it makes every upgrade after 1.8.0 safe by construction. The bound is spelled with
  `.dev0` deliberately — by PEP 440 a specifier carrying no prerelease excludes prereleases, so a
  bare `>=1.8` would refuse `1.8.0.dev98` and `1.8.0rc2`.

- **A settings table left in `kanibako.cfg` now stops the command, naming the file and the
  keys.** That file holds the `config.*` bootstrap paths and nothing else, and anything else in it
  was previously dropped in silence — so a `box: image:` table there looked like it was choosing
  your image while the launch used something different, and nothing reported the difference. The
  rule used to be a filter applied at each of the four places that read the file, over an object
  that carried the box settings too, which is why a read could still hand a `box.image` back. The
  Layer-1 read now produces the `config.*` foundation and has nowhere to put anything else, so
  there is no filter left to forget: a settings table is refused, with the offending keys listed
  and the `kanibako system set` line that puts them where they take effect. See MIGRATION.md
  § *Anything in `kanibako.cfg` that is not a declared `config.*` key stops the command*.

- **An undeclared key *inside* `kanibako.cfg`'s `config:` table now stops the command too, and a
  `config:` that is not a table is refused instead of read as empty.** The rule ran one way only: a
  top-level `nonsense:` was refused by name while `config:` with a `nonsense:` under it was
  accepted without a word — one rule, two answers, and the silent half was the one a typo actually
  lands in. It never reached the resolved foundation, which the resolver builds from the declared
  keys alone, **but a declared key could still `@`-reference it**: `data: "@config.nonsense/kanibako"`
  beside `nonsense: /srv/elsewhere` put the store under `/srv/elsewhere/kanibako` off a name the
  keyspace does not declare. Layer 1 holds exactly the `config.*` keys the refusal enumerates, and
  it enumerates them from the same table the resolver itself walks, so what is accepted is what
  takes effect. MIGRATION.md says how to unwind such a reference. Separately, `config: /srv/kanibako` —
  the value written where the table goes — used to resolve to no bootstrap paths at all, putting
  the whole store back at its default location in silence; it now names the offending value. A
  `config:` with nothing under it still reads as the empty foundation, which is what an
  `init`-written (zero-byte) file means. Same MIGRATION.md section as above.

- **An undeclared FLAT key spelling is no longer read as a settings key.** A top-level `box_image:`
  resolved identically to the declared `box: image:` — two spellings for one key, one of which the
  keyspace does not declare — because the reader flattened a whole document into a namespace that
  collided with its own field names. Settings are read through the declared dotted spelling now,
  so only `box: image:` (and `box: shell:`, `box: share_images:`, `box: enable_vault:`) is a key.
  The same read drops `paths.project_toml`, which was never declared and which nothing read.
  `kanibako config show --effective` therefore stops printing two rows that were never yours to
  set — `paths_project_toml` and `config_paths` — both of which were internal plumbing surfacing
  in a user view.

- **Kanibako no longer chooses a model for your agent.** claude boxes were floored at `opus` and
  codex boxes at `gpt-5.5`, so every launch put a `--model` on the command line whether you had
  asked for one or not, and the agent's own default was unreachable. Neither plugin sets a model
  now, so both inherit `agent.default.model`, `<None>` — *use the harness's built-in default* — as
  goose already did. With no model set anywhere, kanibako emits no `--model` flag and the CLI picks
  for itself. Setting one is unchanged and still wins: `kanibako system set model=<name>` for every
  box, `kanibako agent set <agent> model=<name>` for one agent, `-M <name>` for a single launch.
  The key stays declared, so those commands still validate and resolve. **A fresh claude box no longer starts on opus, and a fresh codex box no
  longer starts on gpt-5.5** — each starts on whatever that CLI defaults to. Pin either back with
  the commands above if you want the old behavior.
  ⚑ **This exposes a bad line in claude boxes created between 2026-08-17 and 2026-08-31**, including
  any created by `v1.8.0-rc2`. Their seeded `~/.claude/settings.json` carries `"model": "default"`,
  which is not a Claude Code model, and until now the `--model` kanibako passed overrode it — which
  is why only the VS Code panel broke. With no flag passed, the CLI session fails the same way:
  *"There's an issue with the selected model (default). It may not exist or you may not have access
  to it."* Deleting the `"model"` line from `~/.claude/settings.json` fixes it for good. See
  `MIGRATION.md`, *"Kanibako no longer passes a model, and that exposes a bad line in some boxes"*.

- **A leaf only one plugin declares is no longer a key on the all-agents tier, and a plugin's own
  floor now lands under the agent that declares it.** `agent.default.*` is the universal
  vocabulary — a leaf there is a key on every agent — so a leaf only goose declares, `provider`,
  was never meant to live at that tier. The spelling is `agent.goose.provider`. Two things follow.
  A refusal for an undeclared `agent.default.<leaf>` now lists core's own table rather than the
  union of every installed plugin, which at that tier is the honest list. And a plugin's declared
  defaults are keyed under the agent that declared them, which on a goose box removes a
  resolve-time refusal that — sitting behind the shared settings load — reached very nearly every
  kanibako command, not just `start`. ⚠️ **If a settings file of yours carries
  `agent: default: provider:`, move it under `agent: goose:`** — see `MIGRATION.md`,
  *`agent.default.<plugin-leaf>` is no longer a key*. Core-declared leaves — `model`, `endpoint`,
  `transform`, `access`, `allow_helpers`, `bootstrap`, `continue_mode`, `run_args`, `template`,
  `canon`, `transform_settings` — are still keys at `agent.default`. Where a plugin sets its own
  default for one, that default now answers before `agent.default` (see the entry *An agent
  plugin's own default for a key beats `agent.default.<key>`*); set it per agent.

- **A setting an agent plugin declares is a key on that agent alone, at every door.** The rule the
  entry above applies to the all-agents tier applies to the named tier too: every leaf other than
  the universal ones is legal only under the agent — or harness — whose plugin declared it.
  Kanibako pooled the installed plugins' declarations into one list and judged every agent against
  all of it, so goose declaring `provider` made `agent.claude.provider` a key that nothing read.
  The vocabulary is now supplied per harness, which also closed two faults a pooled list could not
  express. The gate that reads an agent's own settings file could not concede at all, so a goose
  box on a machine where the goose plugin had been removed refused to start — measured, and the
  concession has always been the documented behavior everywhere else. And the surface deciding
  where an `agent.default.<leaf>` value is *stored* still read the pooled list after the classifier
  had stopped, so the two disagreed. Four surfaces judge this question and none of them had a test
  asking two of them about one key; there is one now. A refusal also names the agent and lists that
  agent's own vocabulary, rather than offering a cure drawn from a plugin you were not using.
  ⚠️ **If a settings file of yours sets `provider` under an agent other than goose, move it** — see
  `MIGRATION.md`, *A plugin's setting is a key on its own agent, and on no other*. Core-declared
  leaves are unaffected on every agent, including where a plugin declares one too.

- **`diagnose` now quotes a settings error once and names every check it broke.** Each settings
  load reports its own failure, and that half is deliberate — a check that swallowed the reason
  would be back to a bland `cannot check`. But each one also quoted the entire error underneath its
  own line, and one root cause routinely reaches several checks: `rig diagnose` resolves settings
  twice, so a single undeclared key printed the §0 refusal at both `Configured image` and
  `Baseline` — twelve lines for one problem — and one malformed config file broke Image, Storage
  and Journal in `system diagnose`, printing the same parse error three times. Every failing check
  still prints its own `[!!]` line; what moved is the detail, which now lands in one
  `Settings errors:` section at the end of the run, one entry per distinct error, each naming the
  checks it affected (`affects: Configured image, Baseline`). Two errors in two different places
  still print as two entries — entries are grouped by the error text, and both kinds of settings
  error already name their own file and location. A run with no settings error prints no section
  at all.

- **A path setting written as a bare relative path is now refused instead of being anchored
  somewhere.** `workset.channelroot: comms` used to mean *under the workset root* for the workset
  directory keys, and *under whatever directory you happened to run the command from* for every
  other path key — two answers to one question, and neither of them stated anywhere you would see
  it. Both readings are defensible, and that is exactly the problem: the reason to set one of these
  keys at all is to move the directory *off* its default, so "keep it with the workset" assumes the
  very intent you are overriding. A wrong guess here does not produce a confusing message; it
  produces a directory that gets created in the wrong place and then holds your data. Every
  path-typed key now requires a value that says on its own where it points — an absolute path,
  `~/…`, `$XDG_*/…`, or an `@`-ref — and a bare relative is refused with **both readings spelled
  out**, so you can see the two directories and say which one you meant. The root-relative reading
  is still expressible: `@meta.workset.path/comms` *is* it, said out loud. This also closes a mount
  hole, because a bind source such as `@box.canon/handbook` is self-resolving where it is declared
  and only becomes relative once the key is read — and podman reads a mount source beginning with
  neither `.` nor `/` as the name of a *named volume*, so a box would have quietly received an
  empty volume in place of the directory you pointed at. ⚠️ **If you had set one of these keys to
  a bare relative path, kanibako now refuses rather than guessing** — see `MIGRATION.md`, *A bare
  relative path in a settings key is refused*, for the four legal spellings and how to pick one.

- **…and `set` refuses it too, so the value never reaches the file.** The refusal above is what
  you get when kanibako *reads* a settings file, which is the right place to catch a value you
  hand-edited in — but it meant `kanibako workset set workset.channelroot=comms` still succeeded
  at exit 0, wrote the ambiguous value, and only failed the next time anything read it. Every set
  route now refuses first: `system set`, `workset set`, `box set`, `agent set` and a
  `pref.<target>` request naming a path key all exit **1** with the same message naming the same
  two readings, and nothing is written. `secret_path.<VAR>` is covered at every scope. ⚠️ **A
  script that sets a path key to a bare relative path will now stop at that line instead of
  carrying on** — and the same script fixed to the `@`-ref spelling works, which it did not
  before: `@meta.workset.path/comms` and `@meta.box.path/canon` are the spellings this refusal
  offers as the cure, and `set` used to reject them as dangling references because the set-time
  check could not see the workset or box root. It can now.

- **Repointing `workset.boxes` or `workset.logs` now actually moves the box store and the helper
  logs.** Both are settings you have always been allowed to write, and until now kanibako only
  half-honored them. It would *find* a workset whose store you had moved — the directory walk that
  identifies a workset root resolved both settings correctly — and then create, move and delete
  that workset's box trees under the default `boxes/` anyway, and write each box's helper log under
  the default `logs/`, because the code that composed those paths spelled the directory names by
  hand instead of reading your setting. The result was the quieter kind of broken: the workset was
  recognized, so nothing looked wrong, and the files simply went somewhere else. Every path that
  creates, moves, duplicates, converts, purges or removes a box tree now reads the setting, and so
  does the primary workset's own store and log root and the helper-log writer — in all three modes,
  standalone included, whose log directory is the box's own `box_data/` by default and follows the
  setting when you move it. Forking a box that is not in the workset's membership also stopped
  recognizing the store on a repointed workset, and so silently gave the fork no source metadata;
  it now compares against the resolved directory rather than the name `boxes`. ⚠️
  **If you had repointed either setting, kanibako has been writing to the default directory all
  along** — see `MIGRATION.md`, *A repointed `workset.boxes` or `workset.logs` now takes effect*,
  for how to tell and what to move. Two limits are stated rather than fixed, both of them a purge
  declining to follow a path you pointed outside the tree it owns: box trees under a
  `workset.boxes` you pointed *outside* the workset root survive `kanibako workset rm --purge`,
  which deletes the root and nothing beyond it; and a standalone box's helper log, once repointed
  out of `box_data/`, survives `kanibako box rm --purge`, which removes `box_data/` whole. Both are
  yours to delete by hand.

- **`agent reset default <key>` now refuses instead of quietly reporting nothing to do.** `default`
  is the reserved any-agent tier, not a persona you can name, and `agent set default model=...` has
  refused it for a while — but the matching `reset` still accepted it, printed `No override for
  <key>` and exited 0, whether or not a store directory of that name existed. It now exits 1 and
  says which spelling to use instead. This is the last verb that addressed the per-agent settings
  file on its own rather than through the shared setter, so the two halves finally agree; every
  other `reset` message is unchanged.

- **A `synced` destination that no mount covers now refuses the launch instead of being copied
  into nowhere.** A `synced` entry is applied last, after the mount set is final, and it resolves
  *through* the mount containing its destination — that is what puts the file where the box can see
  it. With nothing bound at or above the destination there is no such mount, so the copy went into
  the container's own ephemeral storage and vanished the moment the box stopped. Kanibako logged one
  warning and carried on. That is the wrong trade for this category: a `synced` entry is a
  credential more often than not, so the old behavior handed you a box that started cleanly and
  then failed to authenticate *inside* the agent, naming nothing you could act on. It is refused at
  assembly now, before a single row is written, and the message names the source, the destination
  and the cure. **The fix is a binding**: declare `box.bindings.rw` (or any mount) at or above the
  destination and the copy lands on the host and persists — or move the destination under `~`, which
  is always covered, because the home binding is the foundation every box is built on. Two things
  are deliberately unchanged: a `synced` destination that sits *at* a binding's exact path is still
  accepted and still writes through into that binding's source, and a destination covered by a
  `masks` entry is still judged by the mask rules that already existed, not by this one.

- **A launch refused for two mounts at one destination now names the settings KEY behind each
  participant, not just their sources and paths.** All four of the collapse's mount refusals —
  a binding over a binding, a binding inside a mask, a mask on a mask, and a mask at or above home
  — told you *what* collided and *where*, and then told you to set the unwanted key to null. They
  never said which key. On a box whose declarations come from four scopes and an agent node that is
  often somebody else's file, that left you to find the offending entry by grepping for a path. Each
  refusal now reads `the binding declared by 'box.bindings.rw./home/agent/x' … collides with …
  '/home/agent/x' ('/h/sys' declared by 'system.bindings.rw./home/agent/x')`. The mask-on-mask case
  gains the most: neither participant has a host source, so before this it named two bare
  destinations and nothing you could match to a file you had written. ⚑ One refusal names a key for
  only one side, and now says why: nothing declares the home binding — it is the foundation the box
  is built on — so there is no key to suppress on that side.

- **`kanibako workset share list --effective` and `kanibako box show --effective` now name the mask
  that swallowed a declaration, by its settings key.** When a mask covers a destination, both
  listings print the declaration in declaration form with a reason beneath it, and that reason could
  only give the mask's destination: *"the mask at /opt/x covers this destination"*. A mask has no
  host source, so unlike every other loss there was nothing in the line to match against a key you
  had written — and where the mask sits **above** the declaration, `/opt/x` is not even a path your
  own key spells, so the row named nothing you could act on. It now reads *"the mask declared by
  'workset.masks.~/x' at /home/agent/x covers this destination"*: the key is the thing to go and
  edit, and it is the key of the mask that actually **survived** the collapse, not merely one
  that names that destination. ⚑ The same holds where a **binding** takes a destination from
  another declaration, and in both halves of `box show --effective`'s category block.

- **The agent liveness-marker hooks are a script call now, not a line of shell inside your
  config.** Kanibako seeds a `SessionStart` and a `SessionEnd` hook into a box's
  `~/.claude/settings.json`, and a `SessionStart` hook into its `~/.codex/config.toml`, so the
  in-box supervisor can tell a live agent session from a dead one. Each used to be a compressed
  line of shell — `d="${KANIBAKO_AGENT_MARKERS_DIR:-/tmp/kanibako/agents}"; mkdir -p "$d" && …` —
  sitting in a file you read and hand-edit. They now call
  `~/canon/bible/general/scripts/util/pid-add.sh` and `pid-rm.sh`, which kanibako already ships
  and already binds into every box, codex included. One behavior widens with the move: those
  scripts also maintain `/tmp/kanibako/agent.pid`, the shared pidfile a box's own hooks already
  keep, which the inline shell never touched. ⚑ **On a box that predates this change the old
  inline hooks stay in your `~/.claude/settings.json`** — kanibako identifies its own hook by the
  exact command text, so the previous spelling is not one it knows to remove. Both fire, both
  write the same marker, and nothing misbehaves; delete the two groups whose command starts
  `d="${KANIBAKO_AGENT_MARKERS_DIR` if you would rather not carry them. A codex box needs
  nothing — its managed region, hook and trust hash together, is regenerated at every start.

- **BREAKING: a `.` is no longer legal in an agent or persona name.** Agent names admitted
  letters, digits, `-`, `_` and `.`; a dot is now refused in every segment of an agent ref, and
  the refusal says why rather than only listing what is allowed: `.` is the settings key-path
  separator, so a node spelled `kimi.k3` could not be addressed as `agent.kimi.k3.model` without
  the keyspace reading it as three segments. ⚠️ **An agent node you already have with a dot in
  its name stops working at every command that parses an agent ref** — `start`, `create`,
  `--agent`, `agent get`/`set`, `reauth` — with an error naming the ref. There is no automatic
  rename: choose a dot-free name, rename the store directory under `<data>/agents/` to match,
  and update any `pref.system.agent` or `system.agent` that named the old spelling.

- **BREAKING: a persona's store directory is now named `<persona>+<harness>`.** A persona node
  is spelled `navigator+claude` everywhere you meet it: on the command line, in a settings file,
  and on disk. v1.7.2 put a persona's own store at `<data>/agents/navigator℘claude/`, a path you
  cannot type without pasting a character that is on no keyboard. Every place kanibako composes
  that directory now writes the `+` form: the agent file, the per-node `canon` and `template`
  stores, and the symlinks that share the harness's plugins and cache.
  One key's *value* moves with the directory it names: `meta.agent.<node>.name` now reads
  `navigator+claude`, which is what the spec's own formula
  (`meta.agent.<node>.path` = `@config.agents/@meta.agent.<node>.name`) requires of it.
  ⚠️ **If you already have a persona store, rename its directory before your first launch on
  this version**: `mv '<data>/agents/<persona>℘<harness>' '<data>/agents/<persona>+<harness>'`.
  Every store path is create-if-absent, so nothing will complain — kanibako makes a fresh empty
  directory beside the old one and the persona starts over with no settings and no canon.

- **`$KANIBAKO_AGENT` inside a persona's box now reads `navigator+claude`, not `navigator℘claude`.**
  The variable is how an agent learns which agent it is — kanibako's own shipped directive tells it
  to read `$KANIBAKO_AGENT` and never to guess — so the value it finds should be the one a person
  writes. v1.7.2 stamped the internal spelling instead, which meant the one place the separator was
  guaranteed to be seen by a reader was the one place it had no business being. An environment
  variable is read by people, and `℘` is kanibako's internal spelling.
  Everything kanibako reads back off the stamp — `kanibako stop`'s credential writeback, `kanibako
  code`'s extension seed, the credential watcher, and a `kanibako start` that reattaches to a
  running box — converts it back before using it, and accepts either spelling, so **a box already
  running when you upgrade keeps working unchanged**. A bare agent such as `claude` is unaffected:
  it has no separator to swap. ⚠️ **If your own scripts or in-box directives match
  `$KANIBAKO_AGENT` against a literal persona name, update the separator** — or match on the
  harness alone (`${KANIBAKO_AGENT##*+}`), which does not care.

- **A `box:` table at the system tier reaches every box.** `box.image`, `box.share_images`,
  `box.shell` and their siblings resolve through the settings cascade now, and the system tier is
  a level of that cascade — so a `box:` table in the system settings file
  (`<data>/global/settings.yaml`) is a host-wide default that every box inherits and any box,
  workset or command-line flag can override. Until now the launch read those values off the
  bootstrap config object instead, so the cascade's copy was assembled and then dropped: writing
  one at the system tier changed nothing, silently. `kanibako system set box.image=<rig>` is
  therefore a real machine-wide default now, where before it was a value you could store and read
  back and never see take effect. ⚑ This is the settings file, not `kanibako.cfg` — a
  `box:` table left in *that* file is dead (see *Fixed*, `kanibako.cfg` holds bootstrap
  paths and nothing else).

- **Image sharing follows a `box.images_store` you set, even when the host probe fails.**
  `box.share_images` used to be gated entirely on the runtime probe finding a podman graph root:
  probe fails, no mounts, and a warning that blamed detection and offered nothing to do about it.
  The resolved store decides now — a value you set at any scope is enough — so a host whose probe
  fails but whose store path you know shares its images instead of silently going without. ⚠️ On
  such a host the box gains read-only mounts it did not have before; unset the key if you do not
  want them. When there is no set value *and* the probe fails, the warning names the key and the
  two cures instead of stopping at the diagnosis: `image sharing is enabled (box.share_images) but
  the host image store probe failed and no box.images_store is set. Continuing without image
  sharing. To share images, set box.images_store to the host store path or fix the podman storage
  probe.`

- **Two retired keys in an agent plugin's defaults file are refused by name at load.** Plugin
  descriptor keys are read individually, so an unrecognized one is simply never read — which for
  these two meant a plugin that loaded *successfully* and then behaved as though it had declared
  nothing. `safe_bypass:` (renamed to `access_realization:`, and reshaped with it — the
  two-polarity pair became per-tier rows under `tiers:`) left the agent with no permission
  realization at all, so the launch emitted none and the harness ran at its own permissive default;
  `container_env:` under `descriptor:` left the agent with none of its required environment
  variables, which now belong in the file's top-level `env:` section where they become
  `agent.<agent>.env.<VAR>` keys a user can override by name. Both now raise at descriptor load,
  naming the file, the retired key, its replacement and what silence would have cost — and for
  `safe_bypass:`, the reshape too, because renaming the key alone is refused again.
  ⚠️ **A plugin still spelling either key fails to load** — this is the load-time half of the
  plugin/base version pairing; upgrade the `kanibako-agent-*` packages with the base.

- **BREAKING: each settings file is now named for the tier it belongs to.** Every cascade level used
  the same filename, `settings.yaml`, and which tier a given file belonged to was something you had to
  work out from where it sat. The per-tier files are now `box.yaml`, `workset.yaml` and `agent.yaml`:
  a box's settings live at `<box dir>/box.yaml` (for a standalone project, `box_data/box.yaml`), a
  workset's at `<workset root>/workset.yaml` (this is also the root file of a standalone project), and
  an agent's at `<data>/agents/<agent>/agent.yaml`. **The system tier is deliberately unchanged and
  stays at `<data>/global/settings.yaml`** — it is the only one of its kind, so nothing about it was
  ambiguous.
  ⚠️ **Clean break, no compatibility read: a file left under the old name is not read and not
  reported.** Rename yours before launching a box, or it will start on defaults as though the file
  were not there. See `MIGRATION.md` for the per-tier list of what to rename.

- **BREAKING: a workset root no longer carries an identity table anywhere, and a v1.6/v1.7 root
  refuses until you remove the one it has.** A workset has always been *identified* by the global
  registry — `workset create` writes a `name → root` entry into its `worksets:` section, and that
  entry is what `workset list` reads and what resolves a bare workset name. v1.6.0 and v1.7.x also
  wrote a copy of the name, a `created` stamp and a `projects` list into the workset root's own
  `settings.yaml` as `workset.meta`. That copy is gone. A workset root now holds at most two files:
  `registry.yaml`, carrying its box MEMBERSHIP as flat `name: path` rows under `boxes:` and nothing
  else, and `workset.yaml`, carrying SETTINGS ONLY — sparse, optional, and not written at all by
  `workset create`. A brand-new workset root contains four directories and no files. `created` is
  dropped rather than relocated, so `workset info` no longer prints a `Created:` line; nothing
  records when a workset was made. Both retired spellings (`workset.meta`, and the `meta.workset`
  one an unreleased dev build wrote) hard-refuse by name, with the fold-and-delete cure in the
  message; **MIGRATION.md** § *A workset root no longer carries an identity table; an
  un-migrated root refuses* is the guide. A per-workset `registry.yaml` still carrying the
  `workset:` or `projects:` sections that same dev build wrote refuses too, for the same reason:
  the `projects:` map held a second copy of every member path, and the two copies drifted.

- **A workset tree you move or copy is still re-discovered, but it now comes back under its
  DIRECTORY's name.** Dropping an unregistered workset tree onto a new machine re-registers it on
  first resolve, as before. What changed is where the name comes from: the tree used to carry one,
  and no longer does, so the import uses the workset root's directory basename — the same default
  `kanibako workset create` has always applied when you give it a path and no `--name`. A workset
  you created without `--name` therefore comes back under exactly the name it had. One you named
  explicitly comes back under its directory's name instead, so rename the directory before you move
  it if you want the old name kept. Two cases to know about: if that name already belongs to a
  DIFFERENT registered workset the import is refused, the tree is left untouched on disk, and the
  error says so — rename or relocate one of the two by hand. If it belongs to a primary BOX, the
  import goes ahead and warns: the bare name resolves to the box, and the workset stays reachable as
  `kanibako workset <cmd> <name>`.

- **BREAKING: every kickoff now carries ONE import, so the base package and the agent plugins must
  be upgraded together.** The kickoff is the file that boots a box's whole instruction chain. For
  one transition release the three plugin kickoffs carried a second, pre-canon import
  (`@~/playbook/…`) alongside the canon entry point, so a plugin build kept working against a base
  that still bound the retired pre-canon layout. That layout is gone — its content moved into the
  canon, which `@~/canon/COLLECTION.md` already reaches — so the second line addressed nothing and
  printed one `unresolved import` warning on stderr at every box launch. It is deleted, from all
  three plugins. **A plugin now requires a base that binds the canon: `kanibako-cli` 1.8.0 or
  newer.** Either half upgraded alone leaves a box whose kickoff resolves nothing and whose
  directives silently stop loading, so upgrade through the `kanibako` meta package, or upgrade the
  plugins and the base in one step. The launch warning is gone with the line, which makes any
  future one a real signal rather than expected noise. See [MIGRATION.md](MIGRATION.md) § *The
  kickoff — upgrade base and plugins TOGETHER*.

- **A spawned helper's entrypoint script moved out of `playbook/`.** A helper box's directory
  layout carried a `playbook/scripts/` directory holding `helper-init.sh` — `playbook` being the
  pre-canon name for what is now the canon handbook, and the wrapper level carrying nothing else.
  A helper now gets a flat `~/helpers/<n>/scripts/`, and a **parent's** own override copy of the
  script is read from `~/canon/notebook/scripts/helper-init.sh`, the canon's own address for a
  reusable script. If you never customized `helper-init.sh` there is nothing to do; if you did,
  move it, because a copy left at the old path is read by nothing and warned about by nothing. The
  two sides are addressed differently on purpose: a parent is a real box with a canon, while a
  helper home has no canon binds at all, and giving one a `canon/` directory would make the launch
  materialize a canon skeleton it was never meant to have. See [MIGRATION.md](MIGRATION.md) §
  *Helper boxes: the entrypoint script moved out of `playbook/`*.

- **BREAKING: the flattened directives file has a new link format, and generated section headers
  are gone.** Kanibako assembles your directive tree into one file for the agent to read. That file
  used to label every imported chapter with a machine-generated `## canon_bible_general_…_md`
  heading and point every reference at it. Chapters are now emitted under **their own** headings,
  so the flattened document reads as a single coherent outline instead of a list of slugs.

  A new import form, `[Display Text](@path/to/file.md)`, both includes a file **and** links to it.
  In a numbered list the row's number becomes part of the generated heading (`## 1.1 Identity &
  Environment`), and the link resolves to it; outside a list the display text is used. Heading
  depth follows the heading enclosing the list plus the row's own nesting, so an included chapter
  always sits beneath the section that included it. **The bare `@path` form is unchanged** — it
  still includes the file, it simply produces no link and no heading.

  ⚠️ **If you hand-wrote a link to a generated anchor** (`[see](#canon_handbook_general_…_md)`) in
  your own directives, that anchor no longer exists. Point it at the chapter's own heading instead.
  Nothing else in your directive sources needs to change.

- **A chapter that contains nothing no longer produces an empty section.** A directive file that is
  only comments and whitespace — the stock `ROM_AGENT.md` / `SYS_AGENT.md` placeholders are exactly
  this — used to contribute a heading with no body under it. Such files, and index files that
  contain nothing but imports, are now left out of the flattened output entirely; their imports are
  still followed, so anything they pull in still appears. **When a linked chapter is left out, its
  table-of-contents row is dropped and the surviving rows renumber**, so the numbering a reader sees
  never points at a section that is not there. The files are still read and still watched: give one
  real content and it reappears on the next reload.

- **The size warning no longer names a specific agent.** The flattener warns when the assembled
  directives file passes 32 KiB. That message said codex would truncate it; harnesses differ (codex
  stops at 32 KiB, others allow more), so on a roomier harness it was a false alarm naming the wrong
  tool. It now reads *"WARNING: agent directives file exceeds 32KiB, the limit for some harnesses /
  agents."* — the same conservative threshold, stated as what it is.

- **BREAKING: a box inherits your host's `COLORTERM` instead of being told `truecolor`, and nothing
  writes the value into your settings.** v1.7.2 seeded `COLORTERM=truecolor` into the global `env`
  file on first run, and 1.8.0 development briefly wrote it as a settings key instead; **neither
  happens.** The variable is declared at **box** scope in kanibako's own defaults file, with the
  value `$COLORTERM` — your host's — so it resolves for every box with nothing stored anywhere,
  including the installs the old first-run write never reached, since that write fired only on a
  genuinely fresh host. A `box.env.COLORTERM` of your own still wins, by the ordinary cascade.
  **If your host sets no `COLORTERM`, a box now gets none either.** Not an empty one: the variable
  is absent, because programs disagree about what an empty `COLORTERM` means and some read the bare
  presence of the name as the claim. `COLORTERM` is not a standard variable — it is a convention
  meaning *this display does 24-bit color*, which is a claim only your terminal can make, and
  kanibako was making it on your host's behalf while inheriting `TERM` faithfully right beside it.
  **This is the box matching the host, not losing a feature:** the same program run outside a box,
  on the same terminal, gets no `COLORTERM` either. Two ways to put it back — `COLORTERM=truecolor
  kanibako start …` for one launch, or `box.env.COLORTERM=truecolor` in any settings file to keep
  it. To go the other way, `kanibako box set <box> --null box.env.COLORTERM` leaves the variable
  unset whatever the host says.
  ⚑ And because kanibako declares the variable at box scope, a `COLORTERM` key of your own at
  **any other** scope is a contested slot and refuses the launch ([MIGRATION.md](MIGRATION.md) § *An environment variable may be declared at ONE scope only*) — re-spell it
  `box.env.COLORTERM`. The launch notice about retired `env` files says so too: `COLORTERM` was the
  one line kanibako itself put in them, and it is the one line that must be deleted rather than
  migrated. See [MIGRATION.md](MIGRATION.md) § *`COLORTERM` passes your host's value through,
  and is absent when your host sets none*.

- **`kanibako box show --effective` lists the behavior defaults it always applied.**
  `allow_helpers`, `continue_mode`, `bootstrap` and `access` were literals inside the launch code, so
  with nothing stored the effective view had no row for them at all while the launch went on using
  them. They are declared defaults in kanibako's own defaults file now, and the display reads the
  same floor the launch does — so the four rows appear, carrying the values that were always in
  force. **No behavior changed; only what you can see.**

- **BREAKING: `create --standalone` no longer registers the box — `--register` opts in.** A
  standalone box carries its whole identity inside its own directory, and the global
  `registry.standalone` entry buys exactly one thing: addressing the box by name *from another
  directory*. Writing that entry at create assigned a global name to a box whose point is to
  move freely, so **it is now something you ask for**: `kanibako create --standalone --register`.
  The entry is keyed by the box's own `<kuid>_<directory>` name, which `--name` cannot set, and
  a box created independent is adopted later by `kanibako box register <path>` — index-only and
  seed-free, so nothing is re-seeded. Nothing about the box itself changed: same layout, same
  identity, same `workset.kuid`, and working *inside* it never needed the entry — `kanibako
  start` from the box's own directory resolves it from its in-tree marker as before. What breaks
  is a bare **name** used from elsewhere (`kanibako start <name>`, `box info <name>`, `--box
  <name>`), which reports the token as unresolvable until the box is indexed. `--register` is
  standalone-only: a default-mode box's registration is its workset membership, which is not
  optional. See [MIGRATION.md](MIGRATION.md) § *`create --standalone` no longer registers the
  box; `--register` opts in*.

- **BREAKING: the variables kanibako derives for an agent are settings entries now, and a key
  naming one refuses the launch.** Five environment variables are *computed* from an agent's
  resolved settings rather than written by hand: goose's `GOOSE_MODE` (from the permission tier),
  `GOOSE_MODEL`, `GOOSE_PROVIDER` and `OPENAI_HOST` (from `model`, `provider` and `endpoint`), and
  claude's `ANTHROPIC_BASE_URL` (from `endpoint`). They used to be pasted onto the container's
  environment after everything else had been decided; **they are ordinary agent-scope entries
  now**, arriving through the same channel as every other variable — so `-e` overrides one for a
  launch like it overrides any key, and a variable set two different ways is a **refusal instead
  of a silent overwrite**. (`kanibako box show --effective` still does not list them: it reports
  stored configuration, and a realization depends on the flags of a launch that has not happened.) **A settings key naming one of these five now stops the launch**, at any
  scope, naming both the key you wrote and the key that *drives* the variable. `GOOSE_MODE` is
  derived on **every** goose launch, so any `env.GOOSE_MODE` will refuse unconditionally — set the
  `access` key, or use `-S` / `-A`. The other four refuse only when their driving key resolves to a
  value: set `model`, `provider` or `endpoint` instead, or pass `-e VAR=value` for one launch.
  Nothing kanibako ships declares any of the five as a key, so a default install cannot hit this.
  See [MIGRATION.md](MIGRATION.md) § *Realized variables are settings entries, and setting one
  by hand now refuses*.

- **BREAKING: an environment variable may be declared at one scope only.** Declaring the same
  variable at two scopes — `system.env.EDITOR` and `box.env.EDITOR`, say — used to start the box
  with the innermost scope's value and say nothing about the declaration it discarded. **That
  arrangement now refuses the launch, naming both keys and the cure.** A variable is a slot with
  one value, and kanibako assembles a box by letting each scope act in turn from the outside in,
  the first to claim a place keeping it — the same rule two bindings at one destination have
  always followed. Give the variable one owner and delete the other key. **Overriding a value is
  unaffected and works exactly as before:** the *same* key written in more than one file is the
  ordinary cascade, so a system file may set `box.env.EDITOR` as a default for every box and a
  box's own file may set `box.env.EDITOR` and win. Nothing kanibako ships declares an `env` entry
  at two scopes, so a default install cannot hit this. See
  [MIGRATION.md](MIGRATION.md) § *An environment variable may be declared at ONE scope only*.

- **A `synced` copy may now share a destination with a binding, and both are delivered.** Until
  now, declaring a `synced` copy whose destination was exactly a binding's destination refused the
  launch outright: *"a 'synced' copy and a 'binding' mount target the same destination"*. That
  refusal is gone. The arrangement was never broken — a `synced` copy is written *through* the
  binding that covers its destination, into that binding's host source, so a copy at the exact
  destination lands in the bound directory itself. **It overwrites content there; it does not
  replace the mount, and the rest of the binding is untouched.** Copying onto a binding is a thing
  you may legitimately want, so kanibako no longer second-guesses it. A `synced` copy under a
  `masks` destination is still skipped (a tmpfs has no host source to write into), as is a copy of a
  *directory* at a mask's own destination — it would leave the mask half-populated. **A single
  *file* copied at a mask's own destination is delivered, and that mask is then not mounted for the
  box at all**: one file filling one void is total, so nothing is left half-hidden. A copy whose
  covering binding is read-only is still skipped with a warning. See
  [MIGRATION.md](MIGRATION.md) § *A `synced` entry lands inside the bind that covers it, and is
  applied later in the launch*.

- **BREAKING: the environment variables an agent plugin sets are now ordinary settings, and you
  can override them.** Each plugin used to hand its variables straight to the container —
  claude's `DISABLE_AUTOUPDATER`, goose's `GOOSE_DISABLE_KEYRING` and `CONTEXT_FILE_NAMES`, the
  per-agent `KANIBAKO_DIRECTIVE_FINAL` slot — on a private path that sat above your whole
  configuration. **They are now declared defaults at the agent scope**
  (`agent.<agent>.env.<VAR>`), so you can override one by writing the same key in a settings file
  the way you would any other setting. **The breaking half:** because they are ordinary keys, they
  take part in the one-owner rule above. If you had set the *same* variable at another scope — say
  `box.env.DISABLE_AUTOUPDATER` — your value used to be silently discarded in favor of the
  plugin's; that configuration now **refuses the launch and names both keys.** The cure is the
  same one owner: drop your key and override the plugin's key instead, at whatever scope you like.
  See [MIGRATION.md](MIGRATION.md) § *An agent's own environment variables are settings now,
  and you can override them*.

- **BREAKING: an agent's own environment variables are ordinary settings now, resolving where the
  agent scope resolves — and arrangements that launch today will refuse: a twin of a variable at
  another scope, an unexpanded `$NAME` in a value, and an `env:` or `secret_path:` table nested
  under a second `<agent>:` level.**
  A variable set in an agent's settings file — `kanibako agent set claude env.EDITOR=vim`, or an
  `env:` block in `agents/<node>/agent.yaml` — was delivered to the box on a path of its own,
  *underneath* every `<scope>.env.<VAR>` value instead of at the position an agent-scope key has in
  the cascade. Four things followed from that, none of them announced: a `system.env.EDITOR` beat
  it, though the agent scope outranks system; the plugin's own declared default beat it, so
  `agent set` could not in fact override one; a persona's stored value beat it, though the agent
  file is meant to win as the only place your own edits live; and a `~` or `$VAR` in the value
  reached the box as literal text, while the identical value written in a system or box file
  arrived expanded. **The agent file's `env` table is an ordinary `agent.<node>.env.<VAR>` key
  now** — it resolves above `system` and below `workset`, it takes the same expansion every other
  setting takes, and it overrides a plugin default by simply being the same key in a nearer file.
  **Four arrangements that used to launch will now refuse.** An agent-file variable *and* a twin
  of it at another scope (`box.env.EDITOR`) are two keys for one slot, which is the one-owner rule
  above — the box used to take the other scope's value silently. An agent-file value containing a
  name kanibako's own namespace does not carry, `$HOME` being the likely one, is refused by name
  the way it always has been in a system, workset or box file; escape it (`\$HOME`) to have it
  delivered as written. And an `env:` or a `secret_path:` table nested under a second `<agent>:`
  level in an agent settings file (`self: claude: env:`, `self: claude: secret_path:`) is refused
  by name, with the key the spelling actually reads: **`self:` is not a key, it is an alias for
  `agent.claude`**, so a `claude:` level under it reads `agent.claude.claude.env` — the node named
  twice, which is not a key and never was. Both used to resolve as though written the short way,
  and in a file carrying both spellings the flat table replaced the nested one wholesale, so an
  entry spelled only there vanished without a word. Move them up one level, to `self: env:` /
  `self: secret_path:` (an all-agents entry to the system file's `agent: default: <category>:`);
  `kanibako agent set <agent> env.VAR=…` writes that shape for you. ⚑ `secret_path` is worth
  checking even if you never hand-edited an agent file — that nesting predates the move to the
  flat table. `bindings:` moved with them; the entry below has the whole file shape. See
  [MIGRATION.md](MIGRATION.md) § *An agent's own environment variables now resolve where an
  agent-scope key should*.

- **BREAKING: an agent's settings file has one level — every category is written directly under
  `self:`, and a nested `self: <agent>:` table refuses the launch.** `self:` is not a key: it is
  an alias standing for `agent.<that agent>`, and the file already belongs to one agent, so its
  root already *is* that node. A table under a second level therefore names the node twice —
  `self: claude: bindings:` reads `agent.claude.claude.bindings`, which is not a key and never
  was. `env` and `secret_path` were flattened first (above); **every remaining category follows:
  `bindings`, `caches`, `seeded`, `common`, `synced` and `masks` are read flat now, and the
  agent's behavior keys (`model`, `access`, `endpoint`, …) sit directly under the root beside
  them.** The nested spelling is **refused by name**, with the key the spelling actually reads and
  the flat table to write instead. This affects files you may never have hand-edited: `bindings:`
  was the last table still written the nested way, so an agent settings file untouched since
  v1.7.2 will carry it. Two more consequences, both of arrangements that used to launch: **the
  all-agents `self: default:` level has no agent-file spelling at all** — that tier is written in
  the system file as `agent: default: <category>:`, which is what the refusal's cure names; and
  **a nested behavior key** (`self: claude: model:`) refuses too, where a flat `model:` in the
  same file used to beat it silently. The reason for refusing rather than continuing to accept: it
  was never one spelling but two, and a file carrying both lost the nested table *wholesale* —
  entries spelled only there were absent, not overridden, with nothing said. See
  [MIGRATION.md](MIGRATION.md) § *An agent's settings file has ONE level: everything sits
  directly under `self:`*.

- **BREAKING: the `agent` verbs joined the closed keyspace — `agent set`, `get` and `reset` refuse
  what is not a key, and an undeclared scalar in an agent file refuses the launch.** `agent set`
  used to accept nearly anything (`shell=zsh`, `self.model=opus`, `anything.at.all=x` — rc 0,
  stored), and two accepted spellings actively broke the file: a `bindings.*` write stored a shape
  the launch refuses, and a scalar `transform_settings` crashed every later `agent` command. Now:
  an undeclared key refuses by name with the file unchanged (the live keys — state, `name`,
  `run_args`, `env.<VAR>`, `secret_path.<VAR>`, plugin-declared leaves — still write); the
  bind-shaped categories refuse with the retirement message (hand-edit is the route, and the
  message shows the shape); a table-valued key given a scalar refuses naming the expected shape;
  `get` and `reset` speak the same vocabulary as `set` (one read carve-out: `agent get <agent>
  bindings.ro.<dest>` still answers, agreeing with `get`); and the launch snapshot's old
  "forward-compat" passthrough is closed — an undeclared scalar already in the file refuses the
  launch by name, while `agent list`/`info` still display the file and `agent reset --all`
  remains the recovery. Also fixed: a dotted destination reads back whole (`agent get claude
  "bindings.ro.~/.cache/uv"`), where it used to print "(not set)". See
  [MIGRATION.md](MIGRATION.md) § *The `agent` verbs joined the closed keyspace: `set`, `get`,
  and `reset` refuse what is not a key*.

- **BREAKING: the permission axis is a tier, not a boolean — `auto_approve` is now `access`.** The
  agent-scope `auto_approve: true|false` is retired and replaced by `access`, which takes
  `restricted` (everything prompts), `editing` (free for contained edit-class work, ask at the
  boundaries) or `full` (today's bypass, and the default). A boolean could not express the middle
  tier, and the middle tier is the one most people actually want. **Your stored value maps
  `true` → `full` and `false` → `restricted`**, and kanibako will not do it for you: a settings
  file whose cascade contribution still carries `auto_approve` refuses the launch, quotes your own
  value, names the tier it means and hands over the command to write it. What the file
  *contributes* is the whole of it — an `agent:` table in a `box.yaml` is dropped before the merge
  and set no tier to begin with, so it is dropped with a warning rather than refused, by the same
  rule the closed-keyspace entry below states. Refusing rather than ignoring is deliberate and
  specific to this key — an undeclared key is not read at all, so a box you had deliberately set
  to `auto_approve: false` would otherwise have come up at the permissive default with nothing
  said. An unrecognized tier is rejected at both ends, `set` time and launch, and never treated as
  permissive. See [MIGRATION.md](MIGRATION.md) § *Settings keys renamed or retired*.

- **BREAKING: an undeclared key in ANY settings file now stops the command, naming every one it
  found.** The keyspace is closed, and *setting* a key kanibako does not declare was already an
  error that named it (so was *reading* one at `system get`) — but *resolving* one was not, at any
  scope. A `box.yaml` carrying `box: {zippity: wibble}` parsed, merged and came out of the cascade
  as `wibble`, after which nothing read it: no error, no warning, and nothing in `box show`
  marking the line as dead. Every command that builds the resolved snapshot now refuses —
  measured: `start`, `shell`, `box info`, `box show --effective`, `system show --effective`,
  `rig list` — with one message listing **every** offending entry, the reason for each, and the
  settings files that resolve loaded (which of them carried the entry is not knowable from the
  merged snapshot). `box show` without `--effective` never resolves and so never carries THIS
  message — it marks the line instead (see the `box get` / `workset get` entry below), and
  `setup`/`system diagnose`/`rig diagnose` print it in full, `setup` stopping at rc 1 (see the
  `kanibako setup` entry under **Fixed**) — see [MIGRATION.md](MIGRATION.md) § *An undeclared
  key in a settings file now stops the command, and the cure is a hand-edit* for which is
  which. **The cure is a hand-edit and the message says so**: `box reset` cannot remove what is
  not a key, and `box show --effective` resolves through the same seam, so it refuses as well.
  Two deliberate non-refusals: an agent whose plugin is not installed here is not judged at all —
  neither its table nor the keys under it, because an agent's keys are its plugin's to declare and
  without the plugin there is no list to check them against — and data addressed inside a
  declared key (a bind or copy destination, a `masks` entry) is a value rather than a key path of
  its own and is not judged as one. The first one is bounded by what could *be* an agent, not by
  what is installed: `agent: common:`, `agent: env:`, `agent: seeded:` and every other category
  spelling are judged wherever an `agent:` table is read at all, because kanibako declares that
  list itself and an agent can never be named from it. (Which files read one is a separate
  question with its own answer — see [MIGRATION.md](MIGRATION.md) § *Housekeeping: renames you
  almost certainly don't carry*.) **The cost that remains, stated: a name kanibako has simply never
  heard of is
  indistinguishable from a harness you have not installed**, so both `agent: goose: zippity:` and a
  typo'd `agent: clade: zippity:` resolve on a machine without goose, and `zippity` refuses on one
  with it. There is no list of every agent that will ever exist to check a name against.
  `agent: default:` is judged everywhere. [MIGRATION.md](MIGRATION.md) § *The `agent` verbs joined the closed keyspace: `set`, `get`, and `reset` refuse what is not a key* closed this same
  passthrough for the per-agent `agent.yaml` file; this is the same rule over every settings file
  and the whole resolved snapshot. See [MIGRATION.md](MIGRATION.md) § *An undeclared key in a
  settings file now stops the command, and the cure is a hand-edit*.
  **A key kanibako RETIRED still gets the message written for it**, not this generic one: before
  printing, the refusal asks whether the files it loaded carry a spelling it has a cure for — asking
  only of the tables those files actually contribute, so a table your settings drop before the merge
  (an `agent:` block in a `box.yaml`, a `pref:` block outside a workset or box file) cannot answer
  for a key it has nothing to do with. **Every seam that judges a settings file for a retired
  spelling reads it that way** — the launch's permission check and the agent-selection check as
  well as this one, so a dropped table produces no cure at any of the three.
  Without that, arming the resolve took the tailored refusals away from the users they were
  written for — the retired agent-selection keys (`box.agent_name`, the scalar and table spellings
  of `box.agent`, `system.default_agent`) and the retired permission boolean `auto_approve`, each
  of which explains what changed and hands over a command to paste. One thing is lost at this
  earlier seam and is stated rather than hidden: it runs before kanibako settles which box it is
  looking at, so a cure that names a `box set` / `workset set` subject carries the `<box>` /
  `<workset>` placeholder instead of the name. See [MIGRATION.md](MIGRATION.md) § *Settings keys
  renamed or retired*.

- **BREAKING: `box get` and `workset get` refuse a name that is not a key, and the stored view
  lists the entries your settings file carries that are not keys.** Both verbs answered
  `(not set)` at rc 0 for anything at all — a typo, a key this release retired and a real key you
  had not set were one answer. That was the last hole in the *reading* third of the closed
  keyspace, which `system get` and `agent get` already enforced (`MIGRATION.md` § *The `agent`
  verbs joined the closed keyspace: `set`, `get`, and `reset` refuse what is not a key*): an
  undeclared name is now refused at rc 1, naming the key and the reason the keyspace gives for it. `(not set)` at rc 0
  now means what it says — a **declared** key with nothing stored at this noun. Three reads are
  deliberately untouched: `pref.*` and `config.*` keys, and the hand-authored bind and category
  entries `<scope>.bindings.{ro,rw}.<dest>` and `<scope>.{caches,seeded,common,synced}.<dest>`,
  whose CLI write route retired in 1.8.0 but whose read spec §0 keeps — *"refuse the write; keep
  the read honest"* — because the retirement message prescribes a hand edit and a hand edit is
  only checkable if the read-back works. (`<scope>.masks.<dest>` is not in that group and never
  was: `masks` never had entry names, so it takes the ordinary refusal.) **Paired with it, and in
  the same change because one is unusable without the other**: `box show` / `workset show` /
  `system show` — the stored view, no `--effective` — now print any entry the keyspace does not
  declare under their own heading, naming the file to open. The cure for such an entry is a hand
  edit and nothing else, so a user who cannot see the line cannot follow the cure. That block
  displays FILE CONTENT rather than reading a key: nothing is resolved, no default is invented,
  and the value is echoed as the file spells it. It marks only what the keyspace refuses — data
  inside a declared key stays unmarked, and so does a table that is declared but that this file's
  tier may not set (an `agent:` table in a `box.yaml`), which is a different fact.
  See [MIGRATION.md](MIGRATION.md) § *`box get` and `workset get` refuse a name that is not a
  key, and `show` marks the entry*.

- **BREAKING: the four `KANIBAKO_*` variables kanibako sets for itself are ordinary settings now,
  and a twin of one at another scope will refuse the launch.** `KANIBAKO_NAME`, `KANIBAKO_AGENT`,
  `KANIBAKO_DIRECTIVE_SEED` and `KANIBAKO_AGENT_MARKERS_DIR` — the box's name, the agent it runs,
  the in-box path of your kickoff file and the directory agent sessions write liveness markers to —
  used to be written onto the container after your settings had been resolved, above every settings
  file and above `-e`. **They are `system.env.<VAR>` keys now**, derived at launch and entered at
  the system scope's floor, reaching the box through the same channel as every other variable; they
  appear in `kanibako box show --effective` among the box's environment variables, listed as `env
  KANIBAKO_NAME = …` (the bare variable name — those rows report the merged environment, not a
  key). **The breaking half:** because they are ordinary keys, they take part in the
  one-owner rule above, so a `box.env.KANIBAKO_NAME` alongside kanibako's own key is two keys for
  one slot and **now refuses the launch and names both** — where it used to launch with your value
  overwritten a moment later and nothing said. The cure is the same one owner: drop the other key
  and write `system.env.KANIBAKO_NAME` instead. **Two things that were impossible now work:**
  overriding one by writing the same key in a nearer settings file (the ordinary cascade, no
  refusal), and `-e` — `kanibako start -e KANIBAKO_NAME=scratch` wins for that launch, where the
  flag used to be accepted and silently have no effect. ⚑ Three of the four are read back by
  kanibako itself (`kanibako stop`, `kanibako code` and the credential watcher inspect
  `KANIBAKO_AGENT`; the in-box supervisor watches `KANIBAKO_AGENT_MARKERS_DIR`; the flatten step at
  agent start opens `KANIBAKO_DIRECTIVE_SEED`), so overriding one is telling kanibako something
  about the box that has to be true. See [MIGRATION.md](MIGRATION.md) § *The four `KANIBAKO_*`
  variables kanibako sets for itself are settings now*.

- **BREAKING: `-e` overrides the key that owns the variable, and a malformed `-e` item now stops
  the launch.** `kanibako start -e VAR=value` used to be pasted onto the container's environment
  after your settings had been resolved — a last layer on top of the finished result, above every
  file and outside the settings system entirely. **It is the CLI level of the cascade now**:
  the value overrides *the key that owns that variable*, for that launch only, applied while
  kanibako is deciding the box's variables rather than after. A working `-e` behaves exactly as
  before, at any scope, the `system.env.KANIBAKO_*` stamps above included; a `-e` naming a variable
  no key owns still injects it for the launch, as an ephemeral CLI-level entry belonging to no
  settings file. It writes nothing and `kanibako box show --effective`, which reports stored
  configuration, does not show it. **The breaking half:** a malformed item used to be dropped in
  silence — `-e JUST_A_NAME` (no `=`) was skipped, `-e =value` set a variable whose name was the
  empty string, and an illegal name (`-e 2FA=x`, `-e A-B=x`, `-e A.B=x`) went straight to the
  container runtime. **Each of those now refuses the launch, naming the offending item, before the
  box is touched** — a flag that overrides a key must not look accepted and do nothing. A variable
  name is a letter or underscore followed by letters, digits or underscores, the same shape an
  `<scope>.env.<VAR>` key is held to; an empty value is still legal (`-e QUIET=`). See
  [MIGRATION.md](MIGRATION.md) § *`-e` overrides the key, not the environment*.

- **BREAKING: a bare-relative host source is refused where it is declared, and an abstract
  category's bare leaf is rooted where it is declared — at all four scopes and in your own settings
  files.** v1.8.0 announced this rule ("category sources are rooted at their declaration, not at
  assembly", in the 1.8.0 notes below) and exactly one loader implemented it: the one that reads an
  agent plugin's own bundled file. Every other path stored what the author typed and handed it to
  podman unchanged — and **podman reads a source beginning with neither `.` nor `/` as the name of
  a named volume, and creates it**, which `--rm` never removes. So such an entry bound nothing: it
  made an empty volume in the user's rootless store and mounted that at the destination instead of
  their directory, and the `rw` arm additionally created the relative path as a directory in
  whatever directory `kanibako` was run from. The two copy categories (`seeded`, `synced`) never
  reach podman, so theirs went the quieter way: read as a path under the process CWD, and usually
  not there at all. **The three concrete categories — `bindings.ro`, `bindings.rw`, `synced` — now
  refuse such a source by name**, at every scope, a `./x` spelling included, because they take no
  declaration root anywhere and so no later layer may supply the one a relative source needs.
  **The three abstract categories — `common`, `caches`, `seeded` — root a bare leaf under the
  declaring scope's store instead** (`@config.data`, `@meta.agent.<agent>.path`,
  `@meta.workset.path`, `@meta.box.path`, each plus the category's own subdirectory), so what is
  stored resolves on its own and those entries start reading a real directory. A source that
  already resolves — absolute, `~`, `$var` or an `@`-ref — is stored exactly as written; the root
  is a default for a relative source, not a prefix applied to everything. `masks` and `secret_path`
  are untouched: a mask declares no source and a secret pointer is a scalar, so neither goes
  through this rule. ⚑ **This refuses input that was accepted before**, and nothing kanibako ships
  teaches the spelling — no shipped default, example or doc; claude's own `common` entries are the
  one place a bare leaf appears, and they go through the loader that already rooted it — so it
  reaches only a settings file written by hand. See
  [MIGRATION.md](MIGRATION.md) § *A bare-relative host source is refused, and a bare leaf is
  rooted where it is declared*.

- **An ambiguity at a destination that is also masked is no longer silent.** When two of `caches`,
  `common` (or one of each) target the same destination in ONE scope, kanibako keeps the existing
  ordering and warns — every launch — so the ambiguity stays visible until you fix it. A `masks`
  entry at that same destination used to suppress that warning entirely, from any scope: the mask
  takes the destination over, so nothing was said about the two declarations underneath it. It is
  not suppressed now. They are still ambiguous, and a mask over them says nothing about which of
  the two you meant. **No warning was removed and none is duplicated** — one ambiguity is still one
  line per launch. (A launch that is refused because two mounts claim one destination may now print
  this warning before the refusal; what is refused, and its message, are unchanged.)

- **Two of the refusals for a key that collides with a reserved name are reworded.** A settings key
  may not be named after a Python dunder (`__init__`) or after a dictionary method (`get`, `keys`,
  `items`, …); both would shadow part of the structure the resolved settings live in, so both are
  refused when the value is validated. The two refusals are shorter now. Nothing about what they
  refuse has changed and neither was removed — only the wording. As with the path messages below,
  this is called out because the text is what you see, and because anything matching on these
  strings (a script grepping output, a test pinning a message) will need updating:
  `is reserved: dunder-pattern names (__x__) are not allowed (they are Python data-model
  attributes)` is now `is reserved: dunder names (__x__) not allowed (dict attributes).`, and
  `is reserved: it shadows a dict method. Reserved names: …` is now
  `is reserved: (dict method name). Reserved names: …`.

- **The warnings and errors from path resolution are reworded.** The messages about XDG variables,
  workset and box discovery, vault location, and the refusals that protect `$HOME` from being used as
  a project root are shorter and more plainly punctuated; a few name their subject more precisely.
  No message was removed, and with one exception nothing they report has changed — the exception is
  the missing-vault warning, whose `(expected at …)` path was wrong and is corrected under *Fixed*.
  This is called out because the text is what you see, and because anything matching on these strings
  (a script grepping output, a test pinning a message) will need updating. The one that is most likely
  to be matched on: `Refusing to create a project rooted at $HOME` is now `Refusing to create project
  rooted at $HOME`.

- **A mount set that cannot be assembled now stops the launch instead of being quietly abandoned.**
  A box's mounts are assembled by folding every scope's declarations over the box home in scope
  order, and that fold has always had rules about what an arrangement may be: a binding may nest
  inside another but not take its point or sit above it; a binding may not sit inside a mask; a mask
  may not land on another mask, nor at or above home; a `seeded` destination must be inside home; a
  `synced` entry may not take a binding's exact destination; and a binding's options may not
  contradict its arm. Until now, breaking one of those abandoned the fold silently and the launch
  fell back to the older mount-resolution route — so the rule was not a rule, and which mount set the
  box received depended on which route ran. Each of them is now a launch error naming the
  participants and the cure. **A default install cannot reach any of them**: every one requires a
  binding, mask, seed or sync entry you wrote yourself. `kanibako box show --effective` reports the
  same refusal without starting anything. Relatedly, nothing may now be bound at the box home — home
  is the foundation the rest of the set folds over rather than a binding among them, so an entry at
  `~` is a second claim on one place and refuses (see the next entry). The refusal for two bindings
  at one destination also states the cure the same way its sibling does — suppress the entry you do
  not want, since an override is not enough. See [MIGRATION.md](MIGRATION.md) § *A mount set
  that cannot be assembled now stops the launch*.

- **A box's home is no longer a binding, and can no longer be repointed with one.** Writing an entry
  at `~` in a settings file used to override the home binding kanibako ships and win — the
  documented way to give a box a custom home. There is no such binding any more: the box home is the
  *foundation* the whole mount set folds over, established from the box's own store before anything
  else is considered, so an entry at `~` is a second claim on that one place and **the launch now
  refuses it by name**. Nothing else moves — a binding at a destination *inside* home (`~/work`) is
  unaffected, and the mount a box actually receives at `~` is byte-identical to before. **The cure
  is `workset.boxes`**, the workset-scope key naming where box stores live; a box's home is derived
  from it. Home also leaves the per-scope `bindings.*` listing in `kanibako box show --effective`
  and appears at the top of that block as a labeled foundation line, so the one mount every box has
  is still visible in the view that exists to show what a box gets. See
  [MIGRATION.md](MIGRATION.md) § *You can no longer repoint a box's home with a binding*.

- **A mask now hides the binds nested under it.** A box's mounts are assembled by folding every
  scope's declarations over the box home in scope order, and in that fold a `masks` entry clears
  everything at or inside its destination — which is what a mask means. Until now a bind declared
  *inside* a masked directory was mounted anyway and stayed visible through the mask, so the mask hid
  only whatever nothing else had claimed. **This changes what a box with a mask over a bind sees at
  your next launch, with no config change.** Nothing else about the mount set moves: the same
  destinations, from the same sources. One ordering note: the whole mount set is now emitted
  shallowest-first — the agent's own delivery binds (its binary, launcher and shared install dir)
  included, where they used to be emitted ahead of everything else — so a nested mount always
  follows the mount it sits inside. Mount options for read-write binds now
  spell `rw` explicitly (`Z,U,rw` rather than `Z,U`) — podman's default either way — and a bind
  dropped for a missing source names its destination rather than the destination as you spelled it
  (`/home/agent/canon`, not `~/canon`) — as do the two warnings on the create-time seed path, which
  is assembled by the same fold. See [MIGRATION.md](MIGRATION.md) § *A mask hides the binds
  nested under it*.

  A mask and a bind that name the **same** destination are decided by that same fold now: the one
  declared at the more specific scope takes the destination (`system` → `agent` → `workset` → `box`),
  so a bind declared for your box replaces a mask inherited from the agent or the workset, where the
  mask used to win that destination outright. The tmpfs masks a box receives come from the assembled
  mount set itself, so a mask that lost its destination is no longer mounted over the bind that took
  it. ⚑ The reverse nesting — a mask declared at a *broader* scope than the bind sitting inside it —
  is not enforced: that arrangement still delivers both, as it always has. Treat it as unsupported
  rather than as a way to keep a bind inside a mask.

- **A missing bind source is handled by destination, not by who declared the bind.** There are three
  answers to "the host source is not there at launch": the launch stops with a clean error (the
  agent's own delivery binds — its binary, launcher and shared install dir — and kanibako's
  packaged core canon), the bind is dropped silently (every handbook chapter except
  `SYS_CONTENTS.md`, and the agent's best-effort shares, and a plugin's charter chapter when the
  plugin ships none), or the bind is dropped with a warning (everything else, `SYS_CONTENTS.md`
  among them). Which one a bind got used to depend on how it was declared rather than on where it
  lands: the agent's delivery binds were emitted by a separate emitter carrying its own rule, and
  the silent case was a flag on the declaration. The whole mount set is assembled in one place
  now, so the answer follows the **destination** and applies to whichever declaration wins that
  destination, at any scope. The practical difference: if you point one of the agent's delivery
  destinations at a source of your own (`box.bindings.ro` at `~/.local/bin/<agent>`, say) and that
  source is missing, the launch now stops with `Error: <agent> mount source disappeared before
  launch` instead of warning and starting a box with no agent binary in it. Over kanibako's
  packaged core canon the refusal *A missing, empty, or incomplete packaged canon stops
  `start`/`create` with an error naming the path* carries two recoveries: for a box
  `kanibako create` made, repair the install and re-run `kanibako create`, and that re-run recovers
  the interrupted create; a named workset box refused at its first launch is left without its
  canon skeleton, and no command recovers it yet. No canon `optional:` declaration remains — what
  a canon bind does about an absent source follows its destination. See
  [MIGRATION.md](MIGRATION.md) *A missing bind source is handled by destination, not by who
  declared it*.

- **A `synced` entry lands inside the bind that covers its destination.** `<scope>.synced` files are
  re-copied into the box on every launch — this is how host credentials get there — and their
  destination is written box-side (`~/…`). Until now exactly two destinations resolved correctly:
  anything under `~/workspace` went to the project directory and everything else under `~` went to
  the box home. A synced destination inside any *other* bind — a vault path, a channel path, one of
  your own — was written underneath that mount rather than into it, so the box never saw the file and
  nothing said so. The destination now resolves through the assembled mount set, and the copy lands
  in the covering bind's host source. Where there is nothing to deliver to — the covering bind is
  read-only, or is a `masks` entry, or no bind covers the destination at all — the entry is skipped
  with a warning naming the bind that decided it, in place of the single `guest_dest … is outside
  /home/agent` message. Synced entries are also applied later in the launch now: after the mount set
  is final, after the plugin's credential sync (so a `synced` entry aimed at the same host file wins
  where it used to lose), and after the three checks that can abort a launch, so a launch that fails
  one of them no longer refreshes your synced files on the way out. See
  [MIGRATION.md](MIGRATION.md) § *A `synced` entry lands inside the bind that covers it, and is
  applied later in the launch*.

- **`synced` entries are now written once when the box is created, and a `seeded` entry at the same
  destination is no longer discarded.** Two changes that only make sense together. A `synced` entry
  is re-copied on every launch, but only when the host source is newer than the copy already in the
  box — and that comparison only means anything if the copy in the box was written by the sync in the
  first place. Nothing made that true: `seeded` files are written once when the box is created, with
  the source file's own timestamp preserved, so a seed source that happened to be newer than the sync
  source pinned the *seed's* content at a synced destination for the life of the box, silently, and
  most often at a credential. `box create` now writes every `synced` entry once, unconditionally,
  immediately after seeding — into the bind that covers the destination, exactly as a launch does.
  Because the destination then holds sync-written content from the start, the launch-time check
  compares against the sync's own previous write and the problem cannot arise. The consequence you
  may notice: a destination declared under **both** `seeded` and `synced` now keeps both entries —
  the seed is applied first and the sync overwrites it — where the seed entry used to be dropped
  outright. See [MIGRATION.md](MIGRATION.md) § *`synced` is written once at box creation, and a
  `seeded` entry sharing that destination is kept*.

- **`agent.<agent>.transform` now decides whether a binary transform runs.** The key names WHICH
  transform an agent uses; until now nothing read it, and the tweakcc patch ran for any agent whose
  settings merely carried a `transform_settings` dict — including agents tweakcc cannot patch.
  `transform_settings` is that transform's CONFIG INPUT, never the switch. The claude plugin
  declares `tweakcc`, so a claude box behaves exactly as before; a goose or codex box that had
  picked up a `transform_settings` table no longer has claude's patcher run against its binary. Set
  `agent.claude.transform` to the empty value to turn patching off, or set it at any scope
  (`pref.agent.claude.transform` in a box or workset) to override. A transform named that this
  kanibako cannot run, and a `transform_settings` set with no transform named, are both reported at
  launch rather than passing silently.

- **New fixed box directory `~/.kanibako/`; the helper socket and message log moved into it.**
  Inside a box they are now mounted at `~/.kanibako/state/helper.sock` and
  `~/.kanibako/state/helpers.jsonl` instead of under `$XDG_STATE_HOME/kanibako/`. A mount
  destination has to be concrete before the box is running, so honoring a box's XDG settings
  host-side meant guessing at them in four separate places — and those places had already
  drifted apart. `~/.kanibako/` is one fixed location for anything in that class.
  **XDG still works:** once the box is up, `$XDG_STATE_HOME/kanibako` is symlinked onto
  `~/.kanibako/state`, so the old path keeps resolving. ⚑ One exception, for boxes created
  before this release: they already have a real `~/.local/state/kanibako` directory, which
  kanibako will not delete — remove it inside the box once to get the symlink. See
  [MIGRATION.md](MIGRATION.md) § *New fixed box directory `~/.kanibako/`; the helper socket and
  log moved into it*.

- **Every bind-shaped category entry is now written keyed by its DESTINATION, and entry names are
  gone.** `caches`, `seeded`, `common` and `synced` join `bindings.ro` / `bindings.rw`: the category
  is a single key whose value is a map from box destination to `[host_src]`, so
  `<scope>.<category>.<name>` is no longer a key at any scope. **This is a stored-format change —
  every settings file, and every plugin that declares agent-scope defaults, has to be re-spelled.**
  There is no shim and no deprecation window; a file still in the old shape is refused loudly,
  naming the entry. A `get` of `<scope>.<category>` now reads the whole map (it also reads
  `<scope>.bindings.{ro,rw}` and `<scope>.masks`, which had silently answered `(not set)` since
  they went dest-keyed). See [MIGRATION.md](MIGRATION.md) § *Bind entries are keyed by
  DESTINATION; entry names are gone*.
  ⚑ `seeded` and `synced` are still **copies**, not mounts. Sharing a way of writing an entry down
  says nothing about what is done with it.

  **⚠️ Known limitation.** A dest-keyed category is one key with many facets inside one value, and
  there is no settled surface yet for reading or writing *one facet* of such a key. The category
  read above works at all three file-scope nouns when you name the subject
  (`kanibako box get <box> box.caches`, `kanibako system get system.caches`). A per-agent
  category table is read at the **agent** noun instead (`kanibako agent get <agent> caches`);
  asking a file-scope noun for `agent.<agent>.caches` is refused and points there. A readable
  form is planned and its shape is not decided, so treat today's behavior as provisional. See
  [MIGRATION.md](MIGRATION.md) § *Bind entries are keyed by DESTINATION; entry names are gone*
  for how to verify an edit meanwhile.
- **Seed and sync destinations are spelled guest-side.** The three template seed layers target
  `~/` rather than a host path under the box store, and kanibako resolves that to the box store when
  the copy runs. Nothing about *where the files land* changes; the spelling is now the same one
  every other category uses. See [MIGRATION.md](MIGRATION.md) § *Bind entries are keyed by
  DESTINATION; entry names are gone*.

- **BREAKING: a box no longer names its agent with a key of its own — it REQUESTS one.**
  `box.agent_name` is retired; the replacement is `pref.system.agent`, a request written
  in the box (or workset) settings file to set a key that resolves *earlier* than the
  file making it.

  ```yaml
  # box settings.yaml
  pref:
    system:
      agent: goose        # was:  box: {agent_name: goose}
  ```

  - `kanibako box set pref.system.agent=<name>` writes it; `kanibako create --agent
    <name>` persists the request, so a plain `kanibako start` runs that agent —
    unchanged behavior, new storage.
  - Selection now runs once, early, through one seam: a narrow lenient pre-pass resolves
    `system.agent` with prefs applied, and the resolved selection is installed at the top
    precedence level *whatever chose it* (a pref, `--agent`, or the single-installed
    autopick), so the snapshot's `system.agent` equals the agent that actually runs and
    everything derived from it derives from the truth. (Prefs are new in 1.8.0; the state
    being contrasted here is an earlier point in this release, not anything 1.7.2 shipped.)
  - **A box that still carries `box.agent_name` REFUSES TO LAUNCH**, naming the key, the
    file and the one-line fix. It is not migrated automatically and it is not ignored:
    guessing would launch a *different* agent and seed that agent's credentials into the
    box.
- **BREAKING: `system.default_agent` → `system.agent`**, and it moves out of the reserved
  `agent.default` table into the `system:` table of the same settings file
  (`<data>/global/settings.yaml`). `kanibako setup` writes the new location; `kanibako
  system set system.agent=<name>` now works as an ordinary setting (it was
  previously special-cased). A stale `agent.default.default_agent` is refused by name,
  like the key above.
- **BREAKING: the settable `box.agent.*` mirror is retired.** A box tweaks its agent's
  settings with `pref.agent.<agent>.<key>` (including `null` to suppress an inherited
  bind); the effective values are readable at the read-only `meta.box.agent.<key>` via
  `--effective`. `box set` / `reset box.agent.<key>` refuse with the replacement
  spelling, and a bare `box set model=…` now points at `pref.agent.<agent>.model`.
- **BREAKING: the `shared` mount category is renamed `common`, and agent keys must be
  discriminated.** `<scope>.shared.<name>` becomes `<scope>.common.<name>`, with no
  alias. Separately, the plugin-defaults readers emitted bare `agent.<category>.<name>`
  keys that a launch-time re-root patched onto the active slot — the bare form is not a
  key at all under the closed keyspace. Readers now build the discriminated
  `agent.<agent>.<category>.<name>` key directly, and the bind/mask/env key patterns
  refuse an undiscriminated agent scope, so `set` rejects it instead of quietly
  accepting a non-key.
- **BREAKING: the `commons` channel type-root is renamed `common`** — one word now names
  both the mount category and the channel, discriminated by the `channels.` segment.
  This moves the host directories (`<channelroot>/commons` and each workset's
  `channels/commons`), the settings keys (`system.channels.commons`,
  `workset.channels.commons`) and the in-box paths (`~/channels/commons` and
  `~/channels/workset/commons`) at once. Move the directories before your first launch:
  an empty `common/` is otherwise guarantee-created beside your populated `commons/`,
  silently.
- **BREAKING: contested mount destinations are resolved by an explicit collision table,
  and a working configuration can start failing.** Reconciliation used to resolve a
  contested destination by a fixed rank (seed < cache < binding < shared < synced <
  masks — `shared` being the category this release renames to `common`), which was wrong
  in both directions at once: that entry silently beat a user's real binding while a
  `caches` entry silently lost to one. Now:
  - two concrete bindings at one destination **refuse the launch**, with a message that
    says the rule changed and prints the exact suppress-then-add YAML;
  - an abstraction (`common`/`caches`/`seeded`) extending onto a destination an explicit
    binding already occupies is an **error**; across scopes the nearer scope still wins
    silently; within the winning scope an ambiguity **warns on every launch**;
  - a mask overrides, but contradictions are judged *before* the mask override;
  - `secret_path` is carved out (same variable at one destination is the documented
    per-variable cascade), and mount vs copy destinations are judged separately.

  Default installs cannot hit this — all twelve shipped configurations are verified
  collision-free with standing tests. `kanibako box show --effective` reports collisions
  without launching.
- **BREAKING: category sources are rooted at their declaration, not at assembly.** A bare
  relative `host_src` used to become a real path only because the launch built a table of
  scope roots and prefixed the stored value at assembly time — so the stored key never
  resolved on its own and what a user read in their file was not what mounted. That
  mechanism is deleted:
  - the agent `common` loader now emits self-resolving
    `@meta.agent.<agent>.path/common/<leaf>` sources;
  - **claude's commons move into the agent store's `common/` subdir** —
    `<data>/agents/claude/{plugins,cache}` → `<data>/agents/claude/common/{plugins,cache}`.
    Move them before your first launch or the box binds an empty `common/plugins` over
    `~/.claude/plugins` and every installed plugin appears gone, with no message;
  - `workset share add` absolutizes a relative source against the workset root **at write
    time** and stores the result (on the default workset, whose bindings never had a root
    to join, it refuses with the reason); `set` on a bind category refuses a bare
    relative source outright and prints the correctly rooted form. **Already-stored
    relative sources are not rewritten** — they now resolve against the process CWD;
  - a value sitting at a category root, at a `bindings` arm, or under an arm no binding
    declares is refused with the discriminated tier named, instead of being silently
    dropped.
- **BREAKING: `system.base_template` → `system.template`, and it names a template ROOT.**
  The packaged template tree takes its canon shape — per-scope templates under
  `data/templates/{box,workset}`, the default agent's content under
  `data/templates/agent`, plus the system handbook —
  replacing the flat `playbook/notebook/workbook` layout, and the box-home seed now lives
  at `global/template/box/home/`. Agent-level and workset-level template dirs restructure
  the same way (`<data>/agents/<agent>/template/box/home/`,
  `<workset>/template/box/home/`). Host stores materialize through **one** copier with
  one discipline: per-scope whitelists that deny by default, symlink and traversal
  refusal on every path component, containment checked before anything is created, and
  per-file create-if-absent wherever user content lives. `kanibako setup` self-heals the
  store *layout*; content you placed at the old flat paths needs a hand-move.
- **BREAKING: a symlink anywhere in a template directory now fails loudly.** The
  template/seed copier refuses, rather than follows, a symlink on either side of a copy —
  a symlinked source could otherwise reach outside its subtree. If your template dirs
  symlink config files into a dotfiles repo, `box create` / `kanibako setup` now fail
  naming the offending path; replace the symlink with a real file, or deliver the content
  through a `bindings.ro` / `bindings.rw` key.
- **BREAKING: system-scope config writes now go to the file the cascade reads.** At
  system scope, `set` and `reset` for the `secret_path` and mount-category families wrote
  `kanibako_config.yaml` while `get` and the launch read the system settings file — a
  `get` could not see what `set` wrote, and a category write survived `system reset
  --all` untouched. All three verbs, reset-all and the launch now agree on
  `<data>/global/settings.yaml`. A hand-placed system binding that exists only in the
  config file now gets a must-exist refusal; the cure is to move the sub-table.
- **BREAKING: a persona's values are resolved LIVE and never written to disk.** The persona-grata
  store used to be reparsed at every start, verified, and PERSISTED into
  `agents/<node>/settings.yaml`, which the launch then resolved. It is now read fresh on every
  launch and resolved directly, as a cascade level below the agent settings file. Nothing is
  written; a launch leaves that file byte-identical and `create` imports nothing. **A value the old
  sync wrote there still OUTRANKS the live store** — delete persona values you did not write
  yourself, or edits to the store will silently do nothing (see `MIGRATION.md` § *Personas: the
  store is read live, and stray values in the agent file now win*). A broken
  store config is now a hard error naming the cause instead of a silent fall back to stale values,
  and a token the endpoint rejects (401/403) refuses the launch. An unreachable endpoint only warns.
  ⚑ A `start` that merely **reattaches to an already-running box does not probe** — the box's agent
  is already running and authenticated, and a rejected verdict would otherwise refuse to reattach a
  user to a working box.
- **A persona's whole `env` block now reaches the box.** The reader took exactly three values
  (endpoint, model, token var) and discarded the rest of a persona `settings.json`'s `env`; every
  string-valued entry is now exported inside the container, minus `ANTHROPIC_BASE_URL` and
  `ANTHROPIC_AUTH_TOKEN`, which have their own channels. A non-string value is named rather than
  dropped in silence. Review those blocks before upgrading. Claude personas only.
- **A generated agent settings file no longer carries a model default** (was `model: opus` for
  claude, `gpt-5.5` for codex). A stored default outranks the defaults floor, pinning every seeded
  install to whatever was current when it was made. Not persona-only: `kanibako agent get <agent>
  model` on a fresh install now reports `(not set)` where it reported `opus` — resolution is unchanged, the
  file simply no longer restates what the floor supplies. Existing files are untouched. ⚑ One real
  change: a fresh CODEX-persona box whose store names no model now refuses at the pre-flight
  instead of silently running against `gpt-5.5`.
- **BREAKING (plugin authors): three persona surfaces on `Target` changed shape**, and one fails at
  IMPORT. `probe_verdict` is removed in favor of `probe_outcome`; it was public in 1.7.2 and the
  published 1.7.2 claude plugin imports it at module scope, so an old plugin wheel against the new
  base raises `ImportError` from any command that resolves an agent. `read_persona_settings` now
  returns a tri-state `PersonaReadOutcome`, `verify_persona` a four-way `PersonaProbeOutcome`.
  ⚑ **The module-level helper `http_probe_status` is removed the same way**, in favor of
  `http_probe`, which answers with a `ProbeResponse(status, body)` rather than a bare status so a
  refusal can quote the provider's own words. It was public in 1.7.2 too, and both released 1.7.2
  plugins import it at module scope, so an old wheel fails on it exactly as it fails on
  `probe_verdict`. `MIGRATION.md` lists which published wheels hit which of the two.
  Upgrade the plugins with the base — see `MIGRATION.md`, *For plugin authors*.
- **`resolve_data_leaf` is removed from `kanibako.settings.paths`.** It answered with the *last
  segment* of `config.data`, and by the time it went its only caller was the cache defect listed
  under *Fixed* below — a leaf rejoined to an XDG base, which a repointed store silently
  dropped. A caller that wants the configured store wants the whole path: `resolve_data_path()`
  for the data root and `resolve_state_path()` for the state root, both public and both total.
  ⚑ **Listed because it was published, not because it is known to have reached anyone**, and not
  marked breaking for the same reason. It was public in exactly one published artifact,
  `1.8.0rc2` — absent from `1.7.2` and from `1.8.0rc1` — and `rc2` is a pre-release, so a plain
  `pip install kanibako-cli` never resolved a version carrying it. No published plugin imports it
  either: all four plugin wheels on PyPI were checked (`kanibako-agent-claude` 1.7.2 and
  1.8.0rc2, `kanibako-agent-goose` 0.5.0, `kanibako-agent-codex` 0.5.0) and none names it.
- **BREAKING: the legacy claude host-dir credential path is GONE.** A persona used to be
  able to resolve its endpoint, bearer token and model-map env by auto-adopting
  `~/.config/claude/<persona>/settings.json` + its sibling `token` file when nothing was
  configured for it in the keyspace. That was a second ingestion route for values the
  persona-grata store now carries for every harness, and it fired only while nothing was
  configured — so once a persona had adopted and persisted a host dir, later edits to
  that directory never reached it again.
  Nothing reads that directory any more; a persona with no configured endpoint is a hard
  error naming the `kanibako system set agent.<node>.endpoint=<url>` route. The plugin
  descriptor field that gated it, `persona.host_dir_adopt`, is removed — a `persona:`
  block that still declares it is ignored. Cure: set the endpoint and
  `secret_path.<TOKEN_VAR>` for the persona, or give it a persona-store entry.
- **The command line is its own cascade level.** Ephemeral launch flags are no longer
  post-resolve patches: a declared flag-to-key table spells them as level entries — `-M`
  as the active agent's `model` key (the only spelling under which a flag outranks a
  stored per-agent value), and `-N`/`-C`/`-R` as its `continue_mode` — with one guard
  ahead of the snapshot splice refusing undeclared keys, the `meta`/`config`/`pref` heads
  and the locator closure. No resolve whose output is written to disk sees a flag.
- **The instruction flattener moved and got louder.** It now ships at
  `kanibako/scripts/import-directives.py` (reached in-box through the existing package
  bind), strips HTML comments from the flattened artifact — comments are authoring
  guidance for whoever edits the source, and an example `@path` inside one used to
  resolve as a **live import** whenever the target happened to exist — and warns on any
  unresolved import (previously silent) and on a file ending inside an open HTML comment.
  Comments inside fenced code blocks survive.
- **Standalone box reads got truthful.** On a standalone box whose `box.*` values sit in
  the project-root file (every one created before v1.8.0), `kanibako box get box.<key>`
  now prints `(not set)` where it used to print the value — a plain `get` reports what is
  stored *at box scope* — and `box show --effective` drops the `(override)` marker on
  such values. The value still resolves and the launch still uses it. Also:
  previously-inert `workset.{boxes,vault_ro,vault_rw,logs}` entries in a standalone root
  file become **live**.
- **Reading effective config no longer creates vault directories** — the guarantee-create
  is gated to launch. Set-time validation likewise probes only values that actually reach
  the expander, so an `@` or `$` in the verbatim docker `env` family is data (an email
  address is not a dangling reference), and an unknown key is named as such before any
  probe judges its value.
- **BREAKING: flags that a RUNNING box cannot adopt are now refused by name instead of silently
  ignored.** Starting a box that is already up reattaches to it, and a container's creation-time
  inputs and its agent's argv are both fixed at launch — so `--rig`/`--image`, `-e`/`--env`,
  `--no-helpers`, `--no-auto-auth`, `--browser`, `--share-images`, `-N`, `-C`, `-R`, `-M`, `-A`,
  `-S`, and an explicitly typed `--persistent`/`--ephemeral` now produce an actionable error with a
  nonzero exit. ⚑ The one that bit hardest was silent: **`kanibako start -N <running box>`
  reattached you to the OLD conversation** rather than starting a new one, and `--image` was even
  recorded as the box's image before being ignored. The error names every offending flag and the
  cure (`kanibako --restart`). An explicit session-shape refusal leaves the running session
  completely untouched — nothing is signaled, killed, or attached. Exempt because they are
  genuinely honored against a live box: `--attach`, `--detach`, `--print-container`, `--warm-only`,
  `--entrypoint`, and `-e`/`--env` whenever the invocation starts a second process in the box that
  will apply it (`--entrypoint`, or `kanibako shell --persistent` at a box that is running an
  agent) — env is refused only where nothing would consume it. ⚑ **`--detach` and `--warm-only` are
  not such a door:** nothing runs, so a `--entrypoint` or `-e` passed with either is now refused by
  name. It used to be accepted and dropped at rc 0 — the gate read the flags that pick the exec arm
  while `--detach` closed both of them further down. The refusal is now driven by *which* of the
  running-box regime's exits a launch will take, resolved once, so the gate and the regime cannot
  disagree. ⚑ **Check scripts that
  pass flags to `kanibako start` without knowing whether the box is up** (`MIGRATION.md` §
  *Reattaching to a running box: flags are now refused instead of ignored*).
- **BREAKING: a launch no longer rebuilds a box whose directory has been deleted — it refuses.**
  If a box's registration survives but its box directory is gone, `kanibako start` used to
  silently re-create the directory and re-seed the home, reporting nothing. That is a *repair*,
  not a launch, and a repair has to be asked for by name. The launch now errors before touching
  the filesystem, names the box and the missing directory, and prints the one command that
  rebuilds it: `kanibako create <workspace>` for a default-mode box, `kanibako workset
  disconnect <workset> <box> && kanibako workset connect <workset> <workspace>` for a workset
  member. Unaffected: `create`, `box extract`, and the first launch of a box added with `workset
  connect` (connect registers the box without seeding it, so that launch is a genuine
  materialization). ⚑ **Check anything that deletes box directories and relies on the next
  `start` to put them back** (`MIGRATION.md` § *A launch never rebuilds anything*).
- **BREAKING: a box-config verb run from a directory that is not a box now errors.** `kanibako
  box set box.<key>=<value>` (and `get`/`show`/`reset`) with no box named, run from a cwd with no
  box, used to write `boxes/__unregistered__/settings.yaml` and report success at rc 0 — a
  settings file for a box that does not exist, which nothing ever reads. It now refuses, naming
  the directory and the two ways forward: name the box (`kanibako box set <box>
  <key>=<value>`) or make one (`kanibako create`).
- **BREAKING (plugin authors): `Target.default_category_binds()` declares a bindings ARM keyed by
  destination, not one key per entry name.** A `bindings.{ro,rw}` default used to be
  `agent.<agent>.bindings.ro.<name>` → `(meta_ref, box_dest[, "ro"])`. It is now the *terminal*
  key `agent.<agent>.bindings.ro`, whose whole value is `{box_dest: (meta_ref[, "ro"])}` — the
  destination is the key and the entry name is gone. The four name-keyed bind categories
  (`common`, `caches`, `seeded`, `synced`) are **unchanged**. A plugin still returning the old
  dotted key is **refused by name** when the launch floor is assembled, not silently ignored;
  there is no shim and no deprecation window. ⚑ The declared return type widened to
  `CategoryBindDefaults`, and `dict` is invariant in its value type, so an override still
  annotated `dict[str, BindDefault]` fails **type checking** even if it declares no bindings at
  all — the three first-party plugins each needed the annotation moved. Plugins that build the
  table from their `<agent>-defaults.yaml` `category_binds:` section get the new shape for free,
  but a `key:` line under a `bindings` category is now refused rather than ignored. Destinations
  must be normalized (`normalize_bind_dest`): arm keys merge as strings but resolve to paths, so an
  unnormalized `~/x` neither matches nor is matched by an override written `/home/agent/x` — the
  two survive as separate entries and then collide at launch as two bindings on one destination.
  See `MIGRATION.md` § *For plugin authors* item 7.

### Removed

- **`Target.refresh_credentials`, `Target.writeback_credentials`, and `kanibako.utils.cp_if_newer`.** The hooks
  ran only for a target with no descriptor, and discovery skips every such plugin, so they never ran; credential
  sync is the descriptor's `cred_files`. The claude plugin's overrides and its `refresh_host_to_project` and
  `writeback_project_to_host` go with them. See `MIGRATION.md`, "`refresh_credentials`,
  `writeback_credentials`, and `cp_if_newer` are removed".

- **Helper peer links.** A helper no longer gets a `~/peers/` directory of links to its siblings, and the parent no
  longer creates `helpers/channels/`. The links never worked: their targets were not mounted into the helper.
  Helpers talk to each other through the hub, `kanibako box helper send N "..."`. `box helper list` drops its
  `PEERS` column, `box helper spawn` no longer prints a `peers:` line, and a helper's `state.json` no longer
  records `peers`. See `MIGRATION.md`, "Helper peer links are gone; helpers talk through the hub".

- **File-drop plugin directories.** A `.py` file in `{config.data}/plugins/` or in a box store's
  `plugins/` (`<workspace>/box_data/plugins/` for a primary or named box; the store's own
  `plugins/` for a standalone box) was imported during agent discovery on most commands, with no
  install step. Both directories are gone as discovery routes: plugins load only from installed
  packages, through the `kanibako.agents` entry-point group (the `kanibako.plugins.*` namespace
  scan is unchanged). A `.py` left in either directory is never imported. See *File-drop plugin
  directories are no longer a discovery route* in [MIGRATION.md](MIGRATION.md).

- **`$KANIBAKO_SHELL`.** kanibako no longer reads this host environment variable when it picks the
  shell for a launch that runs no agent program. The shell is now `box.shell`, else the image's
  recorded login shell, else `sh`. See *`$KANIBAKO_SHELL` is no longer read; set `box.shell`
  instead* in [MIGRATION.md](MIGRATION.md).

- **The agent settings file's `name:` field, and the allowlist that kept it working.** It was the
  agent's human-readable description and it was not a settings key — a field of the record, outside
  the keyspace, carried past the closed-keyspace gate by a check written for that one tail. Without
  that check every agent file `kanibako setup` has ever written would already have been refused, so
  the carve-out was the reason the breach did not show. `agent.<agent>.label` (above) carries the
  description now, and the three shipped plugins declare their own — `Claude Code` unchanged,
  `Codex CLI` for what setup wrote as `OpenAI Codex CLI`, and `Goose Harness` for `Goose`, the two
  moving to the strings the spec states. Removing the field removes the carve-out with it: `agent set` /
  `get` / `reset` refuse `name` by name the way they refuse any other non-key, and the `agent` verbs
  no longer have a tail they write by hand instead of through the one shared setter.
  ⚠️ **Every existing install carries a `name:` line, and the next launch refuses on it** — an
  undeclared entry in a settings file stops the command, by name, and there is no compatibility
  read. See `MIGRATION.md` § *An agent's description is a settings key, and the agent file's
  `name:` is gone* for the one-line edit per agent. `agent info`, `agent list` and `agent show`
  still display such a file, so the line can be found before it is deleted.
  ⚠️ **This is a plugin-API break:** `AgentConfig` has no `name` field, so a
  `generate_agent_config()` that still passes one raises `TypeError`. Two more user-visible
  consequences: `agent info` prints `Label:` where it printed `Name:` (and `agent show` lists
  `label = …`), showing the **resolved** value rather than a raw file field; and
  `agent reset --all <agent>` clears every setting under `self:`, where it used to preserve `name`.

- **`Target.apply_state()`, the last of the per-method launch hooks.** A target used to translate
  its agent-state values into `(cli_args, env_vars)` in Python: claude's turned `model` into
  `--model <value>`, goose's turned `provider` and `model` into `GOOSE_PROVIDER` and `GOOSE_MODEL`.
  The descriptor took that job over — a state key reaches the box as the `SettingArg` the plugin
  declares for it, carrying the value the settings cascade resolved — and core stopped dispatching
  the hook before v1.8.0, leaving a concrete method on the `Target` ABC that returned `[], {}` and
  that nothing called. Both translations still happen, from the descriptor: `claude-defaults.yaml`
  declares `model` on the flag channel as `--model`, and `goose-defaults.yaml` declares `model` and
  `provider` on the env channel. Nothing a box receives changes, and no exit code or printed line
  moves. ⚑ **If you maintain a target of your own and implemented `apply_state`, your translation
  was already not running** — the "For plugin authors" section of [MIGRATION.md](MIGRATION.md) says
  what to declare instead.

- **The launch-time notice about stale `env` files.** v1.8.0 stopped reading `<data>/env`, the
  workset's `env` and the box's `env`, and every launch checked all three and printed a stderr block
  naming any that still had content, with the cure for its tier. The reader it warned about was
  already deleted, so this was a migration notice and nothing more — and with no installed base to
  migrate, the file it looks for cannot exist. Launching no longer stats those three paths, and
  nothing is printed. ⚑ **If you are carrying a pre-1.8.0 `env` file, you now get no reminder:**
  [MIGRATION.md](MIGRATION.md) § *The `env` family: the `env` FILES are gone and `env.<VAR>` is
  refused* lists the three locations and what to move where. Exit codes
  are unchanged — the notice was informational.

- **The pre-1.7 `kanibako/` → `boxes/` workset rename, and the `Migrated workset:` line it printed.**
  Loading a registered workset renamed an old `kanibako/` subdirectory to `boxes/` on disk and said so
  on stderr. It was the last piece of kanibako that mutated your files on a plain read, it ran on
  every load, and it ran *before* the refusal that rejects a pre-1.7 workset identity — so a workset
  old enough to have such a directory was renamed and then refused anyway. v1.8.0 opens no migration
  path from that era. ⚑ **It also removes a hazard that had nothing to do with age:** the rename
  matched the literal name `kanibako` but compared against the *default* `boxes` leaf, so a workset
  that had legitimately repointed `workset.boxes` to `kanibako` would have had its live boxes
  directory renamed out from under it and then resolved to an empty one.

- **The legacy `data/template` location for a plugin's packaged agent-store payload.** A Target
  plugin ships the payload that seeds its agent store under `data/base`; before the rename it was
  `data/template`, and kanibako kept a fallback arm that accepted the old spelling and re-rooted the
  copy so an unconverted plugin still seeded correctly. All three bundled plugins have shipped
  `data/base` since the rename, so the arm was already unreachable — resolving `data/template`
  through the plugin loader returns nothing for every one of them. ⚑ **This is for third-party
  plugin authors, not for boxes:** a plugin that still ships `data/template` now contributes nothing
  to its agent store rather than being silently re-rooted, and nothing names the omission. If you
  maintain a plugin, rename the directory to `data/base`; the payload's internal layout is
  unchanged.

- **The stderr notice about a leftover `<data>/settings.yaml` is gone; a legacy settings file is now
  ignored in silence.** 1.7.0 moved the primary workset's settings to
  `@config.primary_workset/settings.yaml` and stopped reading the old path, and printed a one-shot
  warning naming the stale file whenever it sat there without the new one. Nothing else changes:
  the file was already never read and never touched, and it still is — you simply no longer hear
  about it. v1.8.0 renames every tier's settings file and opens no deprecation window for any of
  them (see [MIGRATION.md](MIGRATION.md) § *Each settings file is now named for its tier:
  `box.yaml`, `workset.yaml`, `agent.yaml`*, which lists each old path and its new name); a
  notice that survived for one of those paths alone would be a rule kanibako applies to one legacy
  file and refuses to the rest. If you have such a file, move the values you still want into
  `@config.primary_workset/workset.yaml` or re-set them with `kanibako workset set default
  <key>=<value>`.

- **The `kanibako.deprecation` module, and the two `SystemPaths` properties that survived only to
  explain themselves.** `kanibako.deprecation` held a registry, a `@deprecated` decorator and the
  CI gate that failed a build once a record's `remove_at` version arrived. Its registry has been
  empty since the clean break that emptied it, and v1.8.0 is itself a clean break with no
  deprecation window, so it was a mechanism with nothing to track; it is gone from the wheel.
  Separately, `SystemPaths.share_ro` and `SystemPaths.share_rw` — deleted in the `system.*` reorg
  and kept on as properties that raised `NotImplementedError` naming their replacements
  (`@workset.vault_ro` / `@workset.vault_rw`) — are gone too. ⚑ **Both are import-facing, so this
  is for plugin and script authors, not for boxes:** an `import kanibako.deprecation` now raises
  `ModuleNotFoundError`, and `std.share_ro` raises a plain `AttributeError` rather than the
  sentence that told you what to use instead. Nothing at runtime consulted either.

- **BREAKING: the four flat compatibility shims are deleted — `kanibako.agent_config`,
  `kanibako.agent_defaults`, `kanibako.settings_resolve` and `kanibako.vscode_config` no longer
  exist.** Package-ification moved them to `kanibako.settings.*` / `kanibako.vscode.*`, and
  development builds briefly kept re-export aliases at the old flat paths that worked and emitted
  a `FutureWarning`. **Those aliases do not ship.** v1.8.0 is a deliberate clean break, and an
  alias that keeps working *is* the deprecation window this release declined to open; the removed
  code is preserved in git history, not in the wheel. Importing a legacy path now raises
  `ModuleNotFoundError`. **This reaches users, not only plugin authors:** the agent plugins pin no
  upper bound on `kanibako-cli`, so an old plugin beside a new core is what an unpinned upgrade
  produces by default. Two independent breaks are in play, and together they catch every
  published wheel but goose `0.4.0` and `0.5.0`. A middle band of wheels imports one of the four
  removed paths. The rest fail
  on the *other* break: `kanibako.targets.base` kept its path and lost **symbols**, which catches
  the oldest wheels and the newest pre-release ones alike — so being clear of the removed paths
  proves nothing on its own. **No published agent plugin wheel loads on v1.8.0.** Both goose wheels
  hit a third refusal: their `goose-defaults.yaml` spells `$GUEST_HOME` bare. Nothing crashes — a
  plugin that cannot import is reported by name on standard error and skipped, and every other agent
  plus `kanibako setup` keeps working (see the discovery fix below). The cure is to upgrade that
  plugin, or to install the `kanibako` meta package, which
  pins a compatible set. The version-by-version matrix is in *Core module paths moved
  (package-ification) — the flat compatibility shims are DELETED* in [MIGRATION.md](MIGRATION.md).

- **`set` / `reset` on every bind-shaped category.** `caches`, `seeded`, `common` and
  `synced` join `bindings.ro` / `bindings.rw` in refusing a write at every scope, including the
  source-only repoint that changed an entry's host source without touching its destination. All six
  are now **YAML-only**: edit the settings file for the scope you want and re-launch.
  The categories are *not* retired — they are still declared, still read by the launch cascade so
  every existing entry keeps being delivered, and **`get` still reads them** (at the
  category key; see the dest-key entry above). Only the write verb is gone.
  See [MIGRATION.md](MIGRATION.md) § *Bind entries are edited in the settings file, not from
  the CLI*.
  Rationale: these categories are now a single key whose value is a map keyed by the mount
  destination, so there is no per-entry key left for `set` to name — and keeping the route for four
  categories while two refused would have been two rules for one shape.

- **BREAKING: the `set` / `reset` route for bind entries** —
  `{system,workset,box}.bindings.{ro,rw}.<name>` and `agent.<node>.bindings.{ro,rw}.<key>`
  are both refused from the CLI. `kanibako box set box.bindings.rw.home=/newhome` and
  `kanibako system set agent.claude.bindings.ro.launcher=/newsrc` used to succeed; they now
  print a refusal naming the key and the settings file to edit. ⚑ **The keys themselves are
  NOT removed** — they are still declared, still read at launch, still written by hand in the
  settings YAML, and **`get` still reads them**, so a binding you set is never reported
  as `(not set)`. There is no replacement CLI spelling: a bindings arm is becoming a single
  key whose value is a map keyed by mount *destination*, and the destinations inside that map
  are values rather than keys, so there is no per-entry key left for `set` to name. The other
  mount categories (`caches`, `seeded`, `common`, `synced`) are unaffected and still settable
  at every scope.
- **BREAKING: `box.agent_name` and `system.default_agent`** — replaced by
  `pref.system.agent` and `system.agent`; both are refused by name at launch (above).
- **BREAKING: the `shared` mount category** — renamed `common`, no alias. A leftover
  `shared` entry is not a key, so it stops the resolve rather than quietly dropping the
  bind it declared.
- **BREAKING: `system.base_template`** — replaced by `system.template`, which names a
  template *root* (above).
- **BREAKING: the settable `box.agent.*` mirror** — replaced by
  `pref.agent.<agent>.<key>` for writes and read-only `meta.box.agent.*` for reads.
- **`meta.runtime.ws_settings`** — cut from the keyspace; `meta.workset.settings` now
  spells `@meta.workset.path/settings.yaml` directly, one hop instead of two. Replace the
  reference in any settings file of your own (the resolved value is identical).
- **`meta.box.helper_log`** — never a declared key, only a way around the reference parse
  limit that braced references now remove. The helper-log bind spells its source
  `@workset.logs/@{meta.box.name}.jsonl`. One consequence: the old key was a whole-value
  reference, so an absent referent *dropped* the bind; the spelled form is embedded, so
  an absent or null `workset.logs` yields a degenerate path — and a read-only mount whose
  source is missing is dropped with a warning naming it, which is more visible than the
  silent drop it replaces.
- **The per-file rom keys (`rom_<slug>_<hash>`)** — replaced by the canon binds. A rom
  root with leftover files but no `canon/COLLECTION.md` now refuses to launch
  (fail-closed) where it previously emitted per-file binds. The dead rom `clear.py` /
  `start.py` wiring is deleted with them.
- **`<data>/agents/<agent>/share/`** — the join root died with assembly-time rooting. It
  was verified empty on inspection; if yours has content it belongs to a hand-set
  relative agent binding, which needs absolutizing rather than deleting.

### Fixed

- **A duplicate gets an empty vault, as `create` does.** Its first start no longer warns "cannot find
  vault"; the source's vault still does not travel.
- **A new workset box with the vault disabled gets no vault folders.** `create --workset --no-vault`, or
  `box.enable_vault: false` in the system or workset settings, used to make them anyway.
- **A long move no longer looks hung.** `box move`, `box convert`, and `box duplicate` print a line
  to stderr as each copy, removal, or undo starts.
- **An unprotected canon skeleton says why.** The "left writable" warning now quotes podman's error
  (such as an NFS home refusing the chown), or names a runtime with no rootless user namespace.
- **A box with a live socket or FIFO in it moves.** `box move`, `box convert`, `box duplicate`, and a
  snapshot no longer fail on a socket (such as gpg-agent's `S.gpg-agent`) or FIFO in the box: each is
  skipped with a warning, since its program recreates it.
- **A failed rollback names the cure that works.** When a `box create` of a workset box or a `workset connect`
  fails and leaves a box folder behind, its Note no longer says to remove the folder: the create's says
  `kanibako create --recover` finishes it, and the connect's says the same connect adopts it. The create's
  `Error:` line names that `--recover` line too, not a re-run that is refused.
- **A `box move` or `box convert` of a default-workset box names why it could not free the box's name.** It
  said `Name '<name>' is already registered`; it now prints the error that stopped the name's release, such as
  `Permission denied`.
- **`box helper stop` stops the helper's whole subtree.** A stopped helper's own helpers kept running, and the
  director's `box helper list` did not show them. Each one now stops through the hub, deepest first, and is marked
  stopped; one the hub refuses is reported, keeps its state, and makes the command exit non-zero.
- **`box helper cleanup` stops every descendant before removing it.** It stopped only the helper named, so a
  descendant's container could keep running with its directories gone, with or without `--cascade`. Each one
  now stops through the hub, deepest first; if the hub refuses any, no directory is removed and the command
  exits non-zero. `--cascade` is now the default behavior; the flag is still accepted.
- **Boxes and their helpers read the in-box kanibako binds from one table.** A helper kept its own copy of the
  package and `kanibako` command binds; it now gets the box's set, which adds the secrets profile snippet
  `/etc/profile.d/kanibako-secrets.sh`, a no-op in a helper with no secret mounted.
- **`workset connect --force` absorbs a standalone box reached through a link or a linked directory.** The
  box's registry row is found under any spelling of its root and moves to the workset, so the box is registered
  once. The member records the row's path, or the path given; a link at the last component is resolved, so the
  real root is recorded. Before, through a link, the member recorded the link, and a row spelled another way
  was kept beside the new member. Without `--force`, the connect is refused and the message names `--force`, as
  at the root's own path.
- **`box convert --workset` refuses, unless `--force`, a box whose workspace is another standalone box's root.**
  The convert absorbed that box and dropped its registry row, without asking.
- **An in-place `box convert --workset` refuses, unless `--force`, a workspace inside another box's workspace,
  root, or store, or one holding another box's workspace.** Inside a member it was refused whatever the flag; inside a primary box's workspace it passed.
- **A `workset connect` inside another workset's member names that member and its path,** not "already
  connected", and the refusal names `--force`. With `--force`, the connect, and `box convert --workset --move`
  into such a path, share the member's tree; before, both were refused whatever the flag.
- **`box move` and `box convert --move` refuse, unless `--force`, a destination inside another box's
  workspace, root, or store,** as `create` and `remap` do. All four now also refuse a path inside another box's
  workspace reached through a link, and one inside a standalone box's store repointed outside its root. A link
  to the workspace itself is still a twin. See `MIGRATION.md`, "`move`, `convert`, `duplicate`, `workset create`, and
  `workset connect` on another box's path are refused".
- **A standalone root whose workspace lies in another box's store, and a path inside a member that holds the
  remapped member's own directory, need `--force`.** `box create --standalone`, `box remap`, and the verbs that
  run their check tested only the root against stores, so a root whose `workset.workspaces` named a directory in
  a primary or standalone box's store passed. `box remap` of a member into its own external directory stopped
  there, so another member's directory holding it went unseen. Both are now refused unless `--force`, naming
  the other box. See `MIGRATION.md`, "`move`, `convert`, `duplicate`, `workset create`, and `workset connect` on
  another box's path are refused".
- **A standalone root whose workspace is another standalone box's root is refused even with `--force`.**
  `box remap` of a standalone box, `create --standalone`, and `box convert --standalone --move` onto such a root
  passed with `--force`, while a primary box onto that root was refused whatever the flag. See the same `MIGRATION.md`
  section.
- **`workset create` and `workset connect` refuse, unless `--force`, a path inside another box's workspace,
  root, or store,** as `create` and `remap` do; `connect` also refuses one holding another box's workspace or root.
  `workset create` checked nothing, and `workset connect` checked only a member's workspace and a standalone root.
  `workset create --force` already accepted a shared `workset.logs`; it now also accepts the shared tree. A
  `workset connect` of a standalone box's own workspace is refused even with `--force`; a `workset.yaml` planted
  there no longer passes it as a standalone root. See the same `MIGRATION.md` section.
- **`box move` and `box convert --move` refuse a box whose tree holds another box, even with `--force`.** The
  other box's workspace, root, or workset root was copied along and deleted from where that box records it.
- **`box move` and `box convert --move` refuse a destination inside the box's own store when the op moves or
  retires that store, even with `--force`.** `convert --default` and `--workset` lost the workspace, and
  `convert --standalone` recursed. A move that keeps the store (same mode, workset, and name) needs `--force`.
- **Every `$HOME` guard knows `$HOME` by its spelling and by its target.** Starting in a new directory that is a
  link to `$HOME`, or at `$HOME` when `$HOME` is itself a link, no longer creates a project there. On Python 3.11,
  registering a workset or box name at a symlink loop, and `box rm --purge` of a deregistered box whose recorded
  folder is a loop, no longer crash on the loop. The search for a workset above a project now stops at a link to
  `$HOME`, as it does at `$HOME`.
- **`system info`'s `Data:` line and `system diagnose`'s Storage check read `config.data` from
  `/etc/kanibako/base.cfg` too.** They read only your own config file, so a site-wide `config.data` showed the
  default path there while every command used the site one.
- **The top-level `create`, `list`, `ps`, `rm`, and `register` take the same arguments and help as their `box`
  verbs.** `list` now accepts `--orphan`, and `list --all` no longer claims to add orphaned boxes. `rm --force`'s help
  now says it also lets a `--purge` remove a box that may be running, as `box rm`'s description does too. `box ps -q`
  and `box list -q` now say they print box names.
- **`agent reset <agent> --all` reports what it removed the way every other `reset --all` does.** It counted an
  undeclared entry, or a setting spelled under both `self:` and `agent: <agent>:`, as an override. It now says, for
  example, *"Reset 1 override(s); also removed 1 undeclared entry."* What it removes is unchanged.
- **`agent reauth` and `box info` check codex credentials.** For a box with its own credentials, `agent reauth` said
  "no credentials found" for codex even when `~/.codex/auth.json` was there, and `box info` showed no credential
  age. Every agent now checks the first credential file its plugin declares for syncing.
- **A confirmation that cannot be answered now aborts instead of crashing.** With stdin closed or unreadable,
  a "Type 'yes'" question (`box rm --purge`, `workset rm`, `restore`, `box vault prune`, and the rest) printed a
  traceback; it now aborts as a "no" does and changes nothing.
- **A box can no longer grow the host's helper hub without bound.** A helper-socket frame over 16 MiB (no
  newline in sight) now ends that one connection with a logged error; the hub keeps serving every other
  helper. The largest frame a real exchange makes is under 1 MiB.
- **A registry write prints any section it drops.** The global `registry.yaml` already dropped every top-level
  section kanibako does not read, without a word; it now prints each one's text with a warning naming the file. A
  workset's `registry.yaml` used to keep such sections; it now drops and prints them the same way. Both files are
  written under a header that says so, and a comment in either file does not survive a write.
- **Template headers are read in any letter case.** A `# Kanibako-Template:` description or
  `# KANIBAKO-TEMPLATE-CHECK:` smoke check is now shown and run. `rig add` already took such a file as a template,
  but its description and checks were ignored.
- **An empty or malformed packaged defaults file is refused as a broken install.** `core-defaults.yaml` or a
  plugin's defaults file that is empty or not a YAML mapping now stops with an `Error:` naming the file, as
  `keyspace-manifest.yaml` already did; before, every default it holds went missing without a word.
- **A helper's unreadable spawn document names its cure.** A symlink loop says to remove or repair the link, and a
  permission failure says to make the path readable; before, both printed only the system error.
- **A fork copies links as links.** A link in the workspace or the box metadata used to be followed, so a link
  the box planted (`~/workspace/x -> /home/user/.ssh`) pulled the host directory into the fork as real files. Each
  link now lands as written, and a dangling link no longer fails the fork.
- **`helper stop` and `helper cleanup` stop only a helper the hub launched.** The hub used to stop and remove any
  container a box named, including another box or the director. For a name it did not launch it now only asks
  the runtime: a running one is refused, as is one the runtime cannot answer for, and one not running is reported
  as nothing to stop. The CLI reports a refusal: it prints the hub's reason, exits 1, and leaves the helper's state
  and directories as they were.
- **`helper respawn` works after the hub was killed.** The dead helper's exited container kept its name, so the
  relaunch failed on the name; the hub now removes an exited container of that helper's own name first.
- **The tweakcc patch container runs tweakcc** (entrypoint, keep-id user, config dir, `--yes`); `baseline verify` no
  longer reports every executable missing on a rig. tweakcc 4.4.0 still cannot patch claude 2.1.296 (runs unpatched).
- **`workset disconnect --remove-files` names a workspace it keeps behind a symlink loop.** When the workset's
  `workspaces/` folder is a looping link, the box's workspace cannot be reached, so it is kept; the command used to
  say only "Removed project". It now names the kept path and why.
- **`box remap` re-points a standalone box whose root you moved.** After `mv` it said "Project path … does not
  exist". A new root holding the box's own `workset.kuid` is now recorded as the box, under the name its new
  folder composes, and nothing there moves. An empty folder or a dangling link left at the old path does not stop
  it. While the old root still holds the box's `workset.kuid` or store, such a root is a copy and is still
  refused, now with a cure that works: move the original away, or delete it and register the copy. Onto another
  registered standalone root, it names that box. The confirmation for a standalone remap now says the files at
  the new path move into its workspace directory, not "no files moved"; an interrupted standalone remap names
  the root it is registered at again, not its workspace.
- **`box remap` and `box move` of a standalone box no longer drop another box's registration.** A `cp -a` copy
  under a new folder name composes the original's name, and moving or remapping the copy deregistered the
  original. Only the row at the source's own root is dropped now.
- **Credential writeback checks what it copies.** A box's claude, codex, or goose credential file replaces the
  store copy only if it parses as that agent's format; garbage, a wrong format, or a symlink keeps the store copy
  and logs a warning naming the file, and a link inside goose's `custom_providers/` is skipped. Any synced file a
  writeback changes keeps its previous content as `<file>.bak` (0600). See `MIGRATION.md`, "Credential writeback
  checks the box's file and keeps a backup".
- **The credential sync never follows a symlink in a box.** The credential files and directories synced into a box,
  the box's `~/.claude.json` read for the account merge, codex's `~/.codex/config.toml` (the panel's
  `sandbox_mode`), and the `.kanibako/creds-dirty` flag are reached without following a link at the path or at any
  directory above it in the box home. A link skips that path with a warning naming it, and the start goes on. A
  link in the host's credential store is still followed.
- **A `KANIBAKO_DOCKER_CMD` naming a missing program is an `Error:` that names it.** `kanibako stop` and every
  other verb that needs the container runtime used to end in a traceback, and `setup`, `system diagnose`, and
  `system info` reported no runtime installed. Each now names the bad value, and `box create` names it as the
  reason the canon books stay writable.
- **The refusal for an image without the bootstrap program names the box in its cures.** It offers
  `kanibako shell <box>` and, for an attached start, `kanibako start <box> --ephemeral`, which does not run the
  bootstrap program. A `--detach` start or `kanibako code` cannot run ephemeral, so there it offers only the install.
- **A purge names the box's inbox and share folders it keeps.** `box rm --purge`, `box purge` (`--all` too), and
  `workset disconnect --remove-files` left the box's mailbox and share folders in place without a word. They are
  still kept, since they lie outside the box's folder; each one present is now listed as kept before the
  question and named after the run; one that cannot be checked is named as such.
- **A deregistered standalone box is refused at a hard-linked copy of its root.** After `box rm`, a `cp -al` copy
  of the box's tree started as a second box, because the check for a parked box compared directories only. A
  copy that shares the box's `workset.yaml` file is now refused as another path to that box, as it is while the
  box is registered.
- **`box rm` refuses a box that may be running.** A plain `box rm` deregistered a running box, so its container
  ran on with no box name to reach it. It now asks the runtime first, as `box rm --purge` does; a box that runs
  or holds its lock is refused, with its `kanibako stop` command. `--force` does not override it; see
  `MIGRATION.md`, "Removing a running box is refused, and `--force` does not override it".
- **`workset rm --force` and `workset disconnect --force` refuse a running box.** `workset rm --force`
  deregistered every member without asking the runtime, and `workset disconnect --force` deregistered a running
  member, so their containers ran on with no box name to reach them. Each running member is now named with its
  `kanibako stop` command, and nothing is removed. `workset disconnect --remove-files --force` still goes ahead.
  A `registry.yaml` that is a looping or dangling link, or sits under a dangling one, no longer reads as "no
  members": `workset rm` refuses and names the file, whatever its flags.
  When a lock file is on disk and the runtime cannot answer, every running-box refusal also names the `rm` of
  the lock that `kanibako stop` prints, since `stop` finds no container then.
- **tweakcc patching works again with current claude binaries.** Current Linux builds keep their bundle in an ELF
  `.bun` section and split it into chunks, so every start failed with "Bun SEA marker not found" and ran unpatched.
  Kanibako now reads both layouts, and the image pins tweakcc 4.4.0, the first release that patches such builds.
- **`box purge` of a named-workset box leaves a primary box of the same name alone.** Purging `<workset>/<name>`
  unregistered a primary box called `<name>`, leaving its data unreachable by name. A named box's purge now
  changes no primary registration, and a purge that keeps something no longer files the named box as a
  deregistered primary box.
- **`box purge --all` refuses while a box may be running.** It deleted a running box's vaults and box folder
  without asking the runtime. It now checks every box before its question, as `box purge <path>` does; if any box
  runs or holds its lock, nothing is deleted and each such box is named with its `kanibako stop` command.
  `--force` purges anyway.
- **A helper launched by the hub starts again.** It exited 127 (`helper-init.sh` not found) because the hub bound
  no home into it. Its home, workspace, and vault are bound again, at the same places and with the same options
  as the director's.
- **A helper registers with the hub and stays registered.** `helper-init.sh` called `kanibako helper register`,
  which does not exist, and hid the error, so no helper ever registered. It now calls `box helper register`,
  which holds its connection for the helper's life: the hub drops a registration when that connection closes,
  so a dead helper still drops out. A refused registration prints its reason in the helper's output.
- **`box helper spawn` and `respawn` refuse in a box with no helper hub.** A persistent start runs no hub, so
  they printed `Spawned helper N` with exit 0 and launched nothing. They now refuse, say why, and write nothing.
  A socket file with no hub listening on it (the mount stub an ephemeral start leaves, or a dead hub's socket)
  counts as no hub.
- **A helper launch that fails is no longer reported as a success.** `box helper spawn` and `respawn` printed
  `Spawned helper N` (or `Respawned`) with exit 0 when the container did not start. They now print why and exit 1;
  the helper's directory stays, marked `failed`.
- **A helper's own helper launches as its own container.** It took the director's helper slot (the same name and
  directories). Helper numbers are now unique across the director's whole tree, and the hub launches each helper
  under its parent's home.
- **`reset --all` removes a value where a table belongs.** A hand-edited `workset: null` or `workset: 3` in the
  system settings file (or `box:`/`agent:` written the same way, at any scope) survived `system`, `workset`, and
  `box reset --all` under "No overrides to reset." It is now removed and counted, as `agent reset --all` does.
- **A plugin's Python `TargetSetting(default=None)` is refused when `agent.default` already leaves the key
  `<None>`.** The same row written in a defaults file (`default: null`) was already refused; the Python
  spelling slipped through and shadowed a user's `agent.default.<key>`. Both refusals now come from one check
  and name the key, and the Python one names the plugin. Omit `default` so the key inherits instead.
- **A failed `workset connect` no longer leaves an interrupted connect behind.** When the connect failed on a
  disk error and undid its own work, `system diagnose` still reported an interrupted connect that nothing would
  finish. It now does so only when the undo itself failed.
- **`workset connect` names a symlink loop instead of crashing on it.** A source path, or the working set's
  `workspaces` directory, that runs through a symlink loop crashed the connect on Python 3.11 and got a misleading
  error on newer versions. The connect is now refused with the looped path named, before anything is written. A
  loop in a store directory no longer crashes the check for a case-variant store.
- **A standalone purge names the kept snapshot folder truthfully.** After `box rm --purge` or `box purge` deleted
  the box's snapshots, it named `vault/.versions` as `Note: left the vault at <path> in place — it is not a vault
  arm of this box`, and when the output was piped the Note came out before the list of paths it deletes. It now
  prints, after the run, `Note: left the snapshot folder at <path> in place — it holds only kanibako's snapshot
  layout marker and is yours to remove.` (or `it holds nothing`, or `it holds snapshots this purge did not
  delete`), and the plan lists the folder as `kept snapshot folder`. Piped, the Warning and Kept lines of a
  `box rm --purge` run also stay below the list of paths it deletes.
- **A box log that cannot be deleted no longer crashes a purge.** `box purge`, `box purge --all`, and
  `workset disconnect --remove-files` stopped with a traceback when a box's log file could not be deleted.
  They now print `Warning: could not remove the log <path>: <reason> — left in place.` and go on. `box purge`
  then keeps the box's metadata, parks the box, and exits 1.
- **`create` inside, or holding, another box's tree needs `--force`.** A workspace (a standalone box's root)
  inside another box's workspace, standalone root, or store, or a directory holding another box's workspace or
  root, was created silently; it now exits 1 naming the other box, and `--force` creates it with both boxes
  sharing the tree. Another box's workspace or standalone root, or a standalone root whose `workspace/` is
  another box's workspace (which made two boxes on one workspace), is refused even with `--force`. See
  `MIGRATION.md`, "`create` on another box's path is refused".
- **`box duplicate` onto another box's tree is refused before anything is written.** A copy inside, or
  holding, another box's workspace, standalone root, or store now exits 1 naming the other box, and `--force`
  makes it with both boxes sharing the tree. `duplicate --force` onto another box's workspace, a standalone
  root, or a link to one overwrote that box's files or rewrote the standalone's identity; it is now refused
  whatever the flag, as is a copy landing in a workset it is not a member of, and a standalone copy rooted
  in its source's own store, which copied that store into itself. `--to named` checks the member's
  `workspaces/<name>`.
- **`box remap` onto another box's workspace or standalone root is refused before anything is written.**
  Onto a primary box's workspace, a workset member's, or a standalone box's `workspace/`, it recorded two
  boxes at one path; onto another standalone box's root it dropped that box's registry row, or, for a
  standalone source, left two boxes at one root; onto a member's external directory it was refused only after
  the prompt and a rolled-back release. Each is now refused up front, with or without `--force`, naming the
  other box and the cure: `box rm --purge` (which keeps that box's workspace) or `workset disconnect`. A
  standalone root counts directly, through a link, or with its `workset.yaml` gone. A standalone box is
  checked by the workspace its new root records. A standalone box remapped onto its own root is unaffected.
- **`box remap` into, or above, another box's tree needs `--force`.** A path inside another box's
  workspace, standalone root, or store (a primary box's store, the remapped box's own included, or a
  standalone box's `box_data`, directly or through a link), or a directory holding another box's workspace
  or standalone root, is refused and names that box. `--force` records the path and keeps both boxes.
  A standalone box is the exception: its layout moves what sits at its new root into `workspace/`, so with
  `--force` it moved the other box's files and broke that box. It is now refused with or without `--force`.
  A link at the new root moves as a link, so a link to another box's tree does not trigger this refusal.
- **`box convert --standalone` in place refuses to move another box.** It moved every entry in the
  workspace into `workspace/`, so another box's workspace, standalone root, store, or workset root there
  moved and that box went `missing`. It is now refused before anything moves, with or without `--force`.
- **`box remap` onto a path it cannot read is refused by name.** A destination kanibako could not search
  into failed with `the relocation failed: [Errno 13]`; it now names the path and says nothing has moved.
- **A standalone box cannot be remapped into itself.** Into its own root (its `workspace/` included) it was
  re-rooted inside itself. That, and a remap into its own store, are refused with or without `--force`.
- **`box remap` records the path as given, not its symlink target.** A remap onto a link to another
  box's workspace now records the link: the two are twins that share content, and both keep their rows.
  A link to another standalone box's root or store is still refused, since those hold the box's own data.
- **A rollback that fails says so.** When a `box move`, `box convert`, or `box remap` failed or was stopped
  with Ctrl-C and a rollback step then failed, the command printed nothing about it, or said the move was
  undone while a partial destination or a new workset leaf stayed behind. It now prints a Note for each step
  it could not undo, then `Interrupted: the move was not fully undone; check '<name>' at <source> and at
  <destination>` (`Note: the move failed and was not fully undone; …` for an error). Ctrl-C still exits 130.
- **`workset create`, `workset connect`, and adding a box to a workset say when their rollback fails.** When
  `workset create`, `workset connect`, `box create` of a workset box, or `box duplicate` into a workset failed and
  a folder it had created could not be removed, or a record could not be put back, nothing was printed. Each now
  names the folder (`Note: could not remove <path>, which this operation created; remove it before you run it
  again`) or the step, then `Note: the workset creation failed and was not fully undone; check '<name>' at
  <root>` (`the workset connect failed …`, `the box creation failed …`, `the duplicate failed …`). A step
  that fails after a `box move`, `box convert`, or `box remap` has landed, such as linking the box into its
  workset, now prints `Note: could not finish a step of the move: <error>` instead of nothing.
- **A failed `box create` of a workset box gives one account of its rollback.** After the rollback's own Notes,
  it also printed `Warning: could not undo the member '<name>' this create added: Project '<name>' not found in
  workset '<workset>'`, about a member the rollback had already removed. That Warning is gone. A box folder a
  later failure's rollback cannot remove is now named too.
- **A failed `box duplicate` and a source row a move cannot drop are named.** When a `box duplicate` in the
  default workset failed and its rollback could not unregister the new name or remove the copied folder, nothing
  was printed; each is now named, then `Note: the duplicate failed and was not fully undone; …`. When `box move`
  or `box convert` cannot drop the source's old registry row after the box has landed, it now prints ``Note: could
  not drop the old registry row '<name>': <error>; remove it with `kanibako box rm <name>` `` instead of nothing.
- **A symlink loop in a vault no longer crashes `box move` or `box convert`.** A loop at the vault link or
  anywhere above it (a looped `vault` folder or a workset's shared `vault/rw`) stopped the command with a
  `RuntimeError` traceback on Python 3.11. The loop is now left in place with a Note saying so, as `box purge`
  already does, and the rest of the box moves. `box rm --purge` now keeps a looped `vault` folder too; before, it
  crashed on 3.11 and removed the folder on 3.13.
- **A purge that fails partway can be re-run to finish.** `box rm --purge` and `box purge` now delete the box's
  metadata folder and the root `workset.yaml` last, and only when everything else was removed. Before, a failed
  delete could leave the box with no record, or a re-run that read default paths and deleted a folder it had
  kept. `box purge` now exits 1 when something was kept and leaves the box deregistered, and running the
  purge again finishes the job.
- **`box rm --purge` and `box purge` refuse a running box.** A box whose session holds its lock, or whose
  container the runtime reports as running, is refused unless `--force` is given. This includes detached boxes
  and deregistered primary boxes.
- **A purge by path refuses a path that more than one deregistered box names.** It lists them and asks for a
  purge by name, rather than picking one. `box rm <path> --purge` on a registered standalone box notes any
  deregistered box still at that path, and leaves it alone.
- **Purging a standalone box keeps folders its `workset.yaml` points at, inside the project too.** A
  `workset.canon`, `workset.vault_ro`, `workset.vault_rw`, or `workset.boxes` pointed at a folder other than the
  default was deleted when it sat inside the project, so `canon: src` took your source tree. It is now kept, and a
  note says why. `box rm --purge` lists every kept folder before it asks.
- **Purging a standalone box removes its leftover default `canon/` and creds watcher lock.** A `canon/` folder that
  `create` made and that holds only what `create` put there is removed when `workset.canon` points elsewhere, and
  both `box rm --purge` and `box purge` say so. "Only what `create` put there" means every file matches the
  installed workset template byte for byte. Any other folder is kept and named, and its note says why: it holds
  files the template does not, it differs from the template, or kanibako cannot check it because no template is
  installed or a file cannot be read. The creds watcher lock file at the project root is removed when no
  watcher holds it.
- **A purge takes a symlinked vault folder as a link.** It removes the link, leaves the target untouched, and
  says so; `box purge` used to leave a symlinked primary vault folder behind without a word. A vault folder that
  is a symlink loop is kept and named; the purge could crash on it.
- **A `box move`, `box convert`, or `box remap` stopped with Ctrl-C says it was undone.** When the rollback
  completed, the command exited 130 and printed nothing. It now prints
  `Interrupted: the move was undone; '<name>' is back at <path>` (a convert says "the conversion was undone"; a
  remap says "the remap was undone; '<name>' is registered at <path> again"), and still exits 130. The line is
  left out when any part of the rollback failed.
- **`box move` removes an old workspace that became a non-directory mid-move.** It was left behind with a Note
  that it "still holds entries it could not list"; it is now removed, and a failed removal names the path.
- **Moving or converting a standalone box no longer leaves its root files behind.** A move to a new standalone
  root carries the `canon/` folder there; it used to stay at the old root and the new root had none. Kanibako's
  `box_data/` line leaves the old root's `.gitignore`, and a `.gitignore` holding only that line is deleted. A
  convert out of standalone keeps `canon/` and names it as yours to remove. A repointed
  `workset.channels.mailboxes` or `share_global` is now the folder that moves; the default one moved instead. A
  standalone box registered under a legacy name no longer keeps that registry row at the old root after a move.
- **A rebuilt standalone box keeps its name.** `create --standalone` on a root whose `workset.yaml` already stores
  a kuid now keeps that kuid; it minted a new one, so the box came back under a new name.
- **`create --standalone` refuses a second link to a registered standalone root.** Given another spelling of the
  root (a symlinked parent, or the real path of a box registered through a link), it made a box with a fresh kuid
  that the registry did not match. It now refuses, as a launch does, naming the registered path to work from.
- **A launch's "no box" error names the path as given.** `start <link>/p` and a launch from `cd <link>/p` printed
  `no box at <real>/p`; they now print `<link>/p`, the path the suggested `create` acts on. A pending `create` at a
  link spelling is now found and named the same way; one journaled at the real spelling is no longer found from a
  link spelling.
- **A standalone box whose box data is gone is offered `create --standalone`.** A launch of an unregistered one (by
  path, through a symlinked parent, or from inside its tree), or of a registered one through a symlinked parent,
  suggested a plain `create`, which makes a PRIMARY box over it.
- **A launch by a standalone box's directory name names the box.** `start plain` said nothing is registered under
  that name; it now prints the registered `<kuid>_plain` box and the command that reaches it.
- **`box diagnose` reports a box whose store is gone.** Any box (standalone, primary, or named) whose store was
  missing, including a standalone whose `workset.boxes` points at a missing folder, passed every check and was told
  its home would be `created on first run`, but a launch refuses it. It now prints
  `[!!] Box store: missing (<path>)`.
- **A codex panel in a box started with `--warm-only` no longer gets a second codex beside it.** The box judged the
  running panel to be a codex helper rather than the session, dropped its liveness marker, and then started
  `codex resume --last` in tmux as if the panel had died. The box now recognizes the panel, and still starts a CLI
  agent when the panel really dies while VS Code stays connected.
- **A directive flatten that cannot write prints one line, not a traceback.** When the box home's `.kanibako`
  is a file, or the instruction slot cannot be written, the start printed a Python traceback twice. It now
  prints `import-directives: manifest not written: <path>: File exists` (or `directives not flattened: …`). The
  box still starts.
- **The claude statusline keeps its per-session file in its state directory.** It used the session
  id as the file name unchanged, so an id holding `../` wrote outside it. Characters other than
  letters, digits, `.`, `_`, and `-` now become `_`. A payload with an empty or missing session id
  shifted every field by one: the line read `[?/???]` and `context-usage.txt` held `0.00 0.00`.
  It now reads the payload as usual and writes no state file.
- **Printed cures for a box with a broken name now run.** The "give it a valid name" `box move` line names the
  box's path even when the box has no workspace directory; it used to omit the old path, which `box move` rejects.
  `shell` and `code` at a name that breaks the naming rules now print their own verb with the box's path, not
  `kanibako start`. The "Rebuild it" line for a standalone box whose `box_data/` is gone names the box root in
  both commands and no longer passes `--name`, which `create` refuses for a standalone box.
- **A failed or interrupted `box move`, `box convert --move`, or `box duplicate` leaves no half-copied
  destination.** A copy that hit an unreadable entry, or was stopped with Ctrl-C, used to leave a partial copy,
  and every retry then failed with "Destination already exists". The copy's destination is now removed,
  read-only folders included, and anything that cannot be removed is named in a Note. A folder that already
  existed is never removed. A primary box moved under its own name keeps its vault when a later step fails;
  the unwind used to delete it. A box store that `workset.boxes` points at an existing folder is kept when a
  convert fails; the unwind used to delete it with the user's files. What a failed operation added to a folder
  that already existed is now named in a Note as yours to remove.
- **An interrupted `box move` or `box convert` no longer deletes the box.** Ctrl-C after the old box was
  removed rolled back the new one too, deleting the box's home and vault, and sometimes left it in no
  registry. The old box is now removed only after the move is complete. Ctrl-C before that point leaves the box
  as it was, still registered, and running the command again works. Ctrl-C after it leaves the box at its new
  place; a Note names what is left of the old box, and any channel mailbox or vault snapshots that were not
  moved. A box that keeps its name when moved, and a standalone box converted into a workset, are registered
  again when the move rolls back.
- **A failed in-place `box convert --standalone` can be run again.** It used to leave `workset.yaml`, the vault
  folders, and the workspace folder at the project root, and every retry said "Nothing to do". A convert that
  fails before it removes the old box now leaves the root as it was found, root files it rewrote included. A
  read-only folder in the project no longer stops the convert in either direction; it used to fail and leave the
  folder copied into the workspace.
- **A move names what it could not delete at the old place.** When a read-only folder stops the removal of
  the old workspace, the Note now says the move is complete and lists what is left. A convert from primary to
  standalone that cannot fully remove the old vault folder now says so; it used to leave it silently.
- **A retried `box move` that already finished says "Nothing to do".** When `<old>` holds no box and `<new>` is
  already the registered box, matching any `--name` or target flag given, the error now reads `Nothing to do: no
  box is at <old>, and <new> is already box '<name>'.` instead of saying no project data was found.
- **A move cleans up the old place fully.** A standalone box moved to a new root no longer leaves the old root
  behind as an empty folder; it is removed once nothing else is in it, and a started box's leftover
  `.kanibako-creds-watcher.lock` no longer keeps it. A primary box's old vault folders are removed like every
  other mode's: a folder that is a symlink loses only its link, and a Note names the target it left, where the
  link used to stay and be reported as "could not remove"; a read-only folder that stops the removal is named
  in a Note instead of being left without a word. A primary vault folder that links outside its vault
  directory, which the move does not carry, is kept, as its Note says; the move used to unlink it.
- **`workset connect` refuses a name that differs from a member's only in case.** `workset connect --name Proj`
  beside member `proj` replaced `proj`'s entry and orphaned its store. It now refuses before writing anything,
  naming the member, and offers another `--name` or `kanibako workset disconnect <workset> proj`. A new member
  whose vault folder already exists, such as a leftover or a symlink, now adopts it with a `Warning:` naming the
  folder. A box connected again after a plain `workset disconnect` adopts its own kept store silently.
- **A new member whose name case-varies a store its working set kept is refused.** After a plain
  `workset disconnect` of `proj`, `workset connect --name PROJ` built a second store beside the kept `proj` one
  and orphaned it, with no warning. `workset connect`, `create` inside a named workset, `box duplicate` into a
  workset, and `box move` or `box convert` into a different workset now refuse before writing, naming each kept
  directory; use the kept spelling to adopt that store again, or remove those directories first. A move within
  one workset, a case-only rename included, is not refused, and a folder that a live member of any workset uses
  as its store does not count as kept.
- **`box convert --standalone` on a primary or named box stamps `canon/` as `create --standalone` does.** The
  converted box got no `canon/` folder at its root. A `canon/` already there is not written into, and a failed
  convert takes the stamped one back.
- **An in-place `box convert` out of standalone keeps the lines of both `.gitignore` files.** Your
  `workspace/.gitignore` still becomes the root's, but any lines the root file held beyond kanibako's
  `box_data/` were lost; they are now appended to it, and kanibako's line is removed as before. A failed convert
  lost the root file; it now puts both files back as they were.
- **An in-place `box convert` refuses names that would collide at the root, before changing anything.** Out of
  standalone, a workspace entry named like an entry at the root, or like a name the standalone layout
  reserves (`box_data`, `box.yaml`, `workset.yaml`, `.kanibako.lock`), would overwrite kanibako's entry or
  land inside it, and could be lost. Into standalone, a project entry named `box_data`, `box.yaml`, or
  `.kanibako.lock`, or your data at the default `canon/` path, would be adopted as kanibako's own and deleted
  by a purge; an entry whose name the workspace folder already holds would overwrite or land inside it.
  Each refusal names every entry: `Refusing: <names> in <dir>: <why>. Rename or move them out of <dir>, and
  run it again.`
- **Files the box's root user created no longer stop a convert or a move.** Such entries are owned by a
  subordinate uid on the host, which the user cannot rename or delete directly. An in-place convert now renames
  them through `podman unshare`, only within the box's own tree and never by copying; anything else that refuses
  the rename fails with nothing copied. The old workspace's removal after a move escalates the same way. A
  failed move between worksets that finds a read-only folder of the box's own store at the old place replaces
  it from the saved copy, so the box is restored. A box or vault folder that is a symlink loses only its link
  when kanibako deletes it; the delete could leave the link and open the permissions of folders behind it.
- **`workset disconnect --remove-files` fails when the box's own tree cannot be deleted.** It printed `Removed
  project` with exit code 0, released the box, and left its `boxes/` tree behind. It now exits 1 with the path and
  a `podman unshare rm -rf` cure, and keeps the box registered so the same command can be re-run. A move between
  worksets that cannot delete the old tree now fails and restores the box where it was.
- **`workset rm --purge` fails cleanly when a box's tree cannot be deleted.** It printed a traceback after it had
  already unregistered the workset and deleted most of its files, so it could not be re-run. It now exits 1 with
  the path and a `podman unshare rm -rf` cure before anything is unregistered, and the same command can be
  re-run. If the workset folder itself cannot be removed, it exits 1 and names that folder.
- **`box list` shows a deregistered primary box once, under "Deregistered boxes".** It was also listed in the main
  table as `unknown (no breadcrumb)`, and `box list --orphan` called it an orphan.
- **Purging a standalone box deletes its `canon/` folder.** `box rm --purge` and `box purge` left the `canon/`
  folder that `create` made at the project root. `box rm --purge` now lists it with the other paths and deletes
  it. A `workset.canon` pointed anywhere else is kept, and a note names it.
- **A detached box starts even when its fallback log cannot be written.** If `~/.kanibako` in the box
  home was a file, or the log could not be opened, the box's first process exited at once and neither the agent
  nor the fallback shell started; now the log is skipped and the box starts as usual.

- **A foreground agent that fails shows its last output.** When the agent exits non-zero, `kanibako start` prints
  the agent's final screen before the box is removed; before, the box closed the agent's pane first and the output
  was lost. If the box fell back to a bare shell because its supervisor would not load, the end of
  `~/.kanibako/supervisor-fallback.log` is printed too. A clean exit prints nothing new.
- **A standalone box whose `workset.yaml` does not parse is refused by name.** `box purge` printed "No session data
  found" and exited 0, and `box rm --purge` called the box unregistered. Both, and every other command given that
  directory, now print the YAML error with the file's path and exit 1; nothing is deleted. A directory the
  registry already holds as a primary or working-set box still resolves as that box.
- **Purging a standalone box with `workset.canon: null` names the `canon/` folder it keeps.** The folder was left
  without a word; a note now names it.
- **Purging a standalone box removes kanibako's line from the project `.gitignore`.** `create` adds `box_data/`
  to it, and purge left that line behind. `box rm --purge` and `box purge` now remove that line only, and delete
  the file if nothing else is in it. Your own lines stay. A linked or unreadable `.gitignore` is left alone, with a
  note.
  `~/.kanibako/supervisor-fallback.log` is printed too. A clean exit prints nothing new. A box that falls back
  shows the same log tail, which ends with the warning that the agent will not start, in its shell before the
  first prompt; before, the user attached to a bare prompt and the warning reached only `podman logs`.

- **`box duplicate` to a primary box takes its `--name`.** It was ignored, and the copy was named after its
  directory. A taken name is refused before anything is written.

- **A deregistered box whose `box rm --purge` fails partway stays deregistered.** While its metadata folder
  remains, the box is still listed as deregistered and the printed `box rm <name> --purge` retries the delete.

- **A `box rm --purge` that fails partway leaves the box deregistered.** While its metadata folder remains, the
  box is listed as deregistered, as after a plain `box rm`, and the printed `box rm <name> --purge` retries the
  delete. Before, a registered box was dropped from the registry with nothing to find it by, and an already
  deregistered box lost its entry.

- **A refused `box move --workset <ws>` prints a cure that still moves into `<ws>`.** The printed command kept
  only `--default`, so it moved the box into the primary workset instead.

- **A failed in-place `box convert` of a standalone box keeps an empty `workspace/` folder.** The rollback put
  back the folder's files but not the folder itself when it held none.

- **Launching a registered standalone box that lost its standalone mark names the mark.** The launch said nothing
  was registered under the name, or blamed where the box's data was stored; it now says the standalone marker is
  missing and how to put it back.

- **A refused `create <path>` no longer leaves `<path>` behind.** When `create` made the directory and then refused
  (an out-of-root `workset.canon`, an invalid `--agent`, `--recover` with nothing to resume), the empty directory
  stayed. Now a create that refuses before the box exists removes the directories it made, while they are still
  empty; a directory that already existed, or that something else made meanwhile, is never removed.

- **A `create` that hits a filesystem error now prints an `Error:` line, not a traceback.** A folder it cannot write
  (a read-only box store, for one) exits 1 with the error and the cure: fix it, then run the same `create` again, or
  `create --recover` when the error came after the box was made.

- **`workset rm --purge` no longer deletes the boxes behind a symlinked box store.** When the folder `workset.boxes`
  names is a symlink, only the link goes; what it points at is kept.

- **Every command that looks a box up by name names the path of a registered box whose name the box-name rule no
  longer allows.** Such a name, like `my project`, `my-box`, or `ws.1/mem-1`, reads as a path, so `box rm 'my
  project'` said the box was not registered and `box info my-box` said the path did not exist. Each such command
  (`start`, `shell`, `code`, `stop`, `box info`, `box move`, `box rm`, and the rest) now says the name breaks the rule,
  names the box's path to give in its place, and prints the command that gives it a valid name. A registered
  standalone box's cure registers it again (`box rm <path>`, then `box register <path>`), which re-derives its name
  from its directory. A workset member connected from outside its workset is renamed in place (`box convert <path>
  --workset <workset> --name <new-name>`), since `box move` does not relocate it; `start` and `stop` print that cure
  too. An existing directory at the typed path wins.

- **The rename command printed for a box with a legacy name offers a free name.** `box move ... --name a_b` was
  offered for a box `a-b` even when a box `a_b` existed, and that command was refused. The offer now takes the next
  free name the way a box named after its directory does: `a_b2`, then `a_b3`.

- **`start`, `shell`, `code`, `box config`, and `box diagnose` no longer suggest a `create` that would be refused.**
  When no box is found and the directory's name breaks the box-name rule, the suggested `create` now carries
  `--name <new-name>`, or the name's ASCII spelling when it has one, and names the directory when one was given.

- **The rename command printed for a standalone box with an invalid name now works.** `start` and `stop` printed
  `box convert <path> --standalone --name <new-name>`, which is always refused because a standalone box is named after
  its directory. They now print `box move <path> <new-path>`.

- **A foreground box stops when its agent exits.** An agent that exited while attached sometimes left its box behind
  as an `Exited` container, because `start` returned before the box had stopped and took it for a detach. `start` now
  tells the two apart by whether the agent's session still exists, and waits for the box to stop. When a supervised
  agent exits before `start` can attach, `start` returns the box's code, not 1, and prints the box's logs.

- **A refused `create` on a fresh install no longer leaves the first-run setup behind.** An invalid `--name`
  and the `$HOME` guard now refuse before setup writes `kanibako.cfg` and the data tree.

- **The cures `box rm` prints for a box with a legacy name now work as printed.** A name the box-name rule no longer
  allows, such as `my project`, reads as a path, so `box register 'my project'` and `box rm 'my project' --purge` did
  not find the retained box. Both now fall back to it after every path lookup. Printed commands (`box register`,
  `box rm --purge`, `rig prep`, the `workset connect` and `box create` refusals' `box convert`/`move`/`rm`/`show`
  cures, and the settings refusals' read-back commands) now stand on their own lines instead of inside quotes that
  nested around a quoted name; a read-back key or entry name is shell-quoted where it needs it.

- **`box move` and `box convert --move` to an in-tree path print a cure that runs when the box already stands at its
  leaf.** Both printed cures targeted that leaf and failed with "Destination is the project's current location";
  the refusal now prints the refused command with `--name <name>`, a name no member holds. Its cures stand on their
  own lines.

- **Registering a standalone box again through a link drops its stale `deregistered` entry.** After `box rm <name>`
  and `box register <link>`, the old entry stayed: `box register <name>` refused, and `box rm <name> --purge` could
  delete the live box's metadata. Registration now drops a retained entry for the same directory, and both commands
  drop such an entry already left behind without touching the box.

- **`set` now refuses a stored binding whose destination does not resolve**, as `show --effective` does. With
  `box: {bindings: {rw: {"@box.env": ["/h"]}}}` in a file the command reads, `system set`, `workset set`, `box set`
  and `agent set` wrote at rc 0; they now name the entry, write nothing, and accept `--force`.

- **A binding whose source or destination `@`-references a map or a number is now a named refusal**, not a
  bare `AssertionError` traceback. A settings file storing `box: {bindings: {rw: {/c: ["@box.env"]}}}`
  crashed every `set`; the error now names the entry and says the reference resolved to a map, not a path.

- **`box duplicate --to standalone --bare` onto a `<dst>` whose `box_data/box.yaml` holds a scalar `box:` now refuses
  before writing anything.** Before, it laid down the new home and then refused, leaving those files in `<dst>`.
  `--force` rebuilds `box_data/` and is not refused.

- **`stop --all` now removes stopped kanibako containers, which still held their box's name and blocked the next
  launch.** It lists containers in every state whose name starts with `kb-`. Before, a container whose name merely
  contained `kb-` (such as `xkb-y`) was matched, and `stop --all --force` stopped and removed it. The prompt marks each container `(running)` or `(stopped)`, a stopped one is reported as
  `Removed stopped container: <name>`, and a removal that fails prints `Failed to remove <name>` on stderr. The final
  line is now `Stopped <n> container(s); removed <m> stopped container(s).`, and with nothing listed the command
  prints `No kanibako containers found.` The `--all` help reads "Stop all running kanibako containers and remove
  stopped ones".

- **`stop --all` now exits 1 when any stop or removal failed.** It still handles every other container and prints
  the summary line before it exits; before, it exited 0. Each `Failed to …` line on stderr now follows the stdout
  lines before it when both go to one pipe.

- **`box convert --move` into a workset or into the default workset now re-points a vault link whose target lies in
  the workspace or the box store it carries.** The link names the landed tree instead of leaving a second copy that
  diverges.
- **A vault link whose target the convert leaves in place, such as a directory in a standalone root, is now carried as
  a link to that same target.** Before, its bytes were copied and the warning wrongly said the move removed it. Bytes
  are copied, with a warning naming the removed tree, only when the target is in a tree the convert deletes and
  nothing carries it.
- **A workset or external-connected project duplicated `--to standalone` now lands its workspace in the destination's
  resolved `workspace/` subdir instead of the box root.** A symlinked workspace root is carried there as a link
  sharing its target, but only when that subdir does not exist yet.
- **`box duplicate --to primary` of a box whose workspace root is a symlink now lays the same link at the destination
  instead of copying the target's contents.** The new box shares the files and keeps its own name, store, home, and
  journal entry.
- **`kanibako code --remote` says what pointing `dev.containers.dockerPath` at its wrapper costs.** VS Code applies
  that user setting in Remote-SSH windows too, so a container attach through a Remote-SSH window fails on any host
  where the wrapper's path does not exist. The prompt and the manual snippet now say so and give the undo (set it
  back to `"podman"`); a wrapper path from another machine or an older location is named as such. `kanibako system
  diagnose` flags an absolute `dockerPath` that does not exist on the machine it runs on, and its wrapper `[ok]` line
  carries the Remote-SSH caveat. The wrapper is now installed before the setting is offered, so the setting never
  names a missing file.

- **A command printed in an error or hint now pastes as printed.** Cures and hints that name a box, a working set,
  a box-derived path, a box reference, or an image now shell-quote it. A box created from a path keeps that basename
  verbatim, so a name with a space or `$( )` used to print a line that split into extra operands or ran the embedded
  command (including the `podman unshare rm -rf` cleanup cures). Placeholders such as `<path>` stay bare, and plain
  names print unchanged.

- **Launching a box whose `create` was interrupted before registration names `create --recover`.** Such a box has no
  registration to launch, and the launch's "no box" refusal offered `create` — which that same path then refuses for the
  pending entry, so the remedy took two commands. It now names `kanibako create --recover <workspace>` plus
  `kanibako box diagnose`, for the path form and the cwd form alike (and for `kanibako code`). Registration still decides
  whether a box exists, and a launch still does not adopt the half-built box; only the cure changes. A bare-name launch
  is unchanged — a name resolves through the registry, which holds no workspace to match.

- **`kanibako create --standalone [<path>]` refuses a per-owner `workset.` key before it writes anything.** A
  system-tier value that reaches no working-set identity refused the standalone create at exit 1, but only after
  writing. A new `<path>` was left behind: empty for `workset.canon` and `workset.workspaces`, and holding a whole box
  (`.gitignore`, `box_data/`, `canon/`, `vault/`, `workset.yaml`, `workspace/`) for `workset.channelroot` and every
  `workset.channels.*` leaf. For those channel keys, a directory that already existed (`<path>`, or the current
  directory when no `<path>` is given) had that box written beside the user's own files. The create now refuses first
  and leaves the directory as it found it. `workset.template` is still accepted: a standalone box's canon stamp
  reads `workset.canon` alone.

- **`box convert --standalone` in place refuses a `vault/` at the project root that the box
  does not own.** A standalone box's vault IS the root's own `workset.vault_ro`/`vault_rw`
  arm, with no per-box leaf under it. Your own `vault/rw` used to be taken for that arm: the
  convert merged the box's store into it, and a later `box rm --purge` deleted the directory
  with your files in it. It is now refused before anything is written, and `--force` does not
  override this. The vault the box already owns and an empty `vault/` arm are unaffected.
  Naming the same directory as the vault in the root's `workset.yaml` does not protect it —
  that makes it the box's own arm, which `box rm --purge` deletes; move it aside instead.

- **`box duplicate --force` no longer overwrites the destination's files before it refuses.** A duplicate that was
  going to be turned down — the destination already a registered box, its new box home retained by `box rm` or left
  as an orphan, or a destination root whose `workset.yaml` holds a scalar `workset:` — could first replace the
  destination's workspace files with the source's, so the refusal left your data changed. Every such route, from a
  primary or a workset source and with or without `--to`, now refuses before writing anything.

- **`box vault restore` refuses a snapshot name that resolves outside the snapshots directory.** A traversal name
  (`../…`), an absolute path, `.`, `..`, an empty name, or a symlink in `.versions/` pointing out of it previously
  replaced share-rw with whatever it resolved to — rc 0, and without a prompt for every case but the symlink. Each is now
  refused with an `Error: Refused snapshot name …` line (rc 1) before share-rw is touched. `box vault prune` no longer
  counts or deletes any symlink in `.versions/`: a link to a real snapshot used to take the newest slot, so `--keep 1`
  could delete every real snapshot.

- **A printed cure now quotes the box name it names.** `box rm` and `box create` printed `kanibako box register <name>`
  and `kanibako box rm <name> --purge` with the name interpolated raw, and a box created from a path is registered under
  that path's basename verbatim — `kanibako create 'q$(id)'` exits 0 and leaves a box named `q$(id)`. Pasted as printed,
  that is a command substitution, not a cure. `start`'s name-shaped miss had the same shape. `code --remote`'s
  `ssh … kanibako create <box>` hint now quotes the box for the remote shell as well as the local one, since ssh hands
  its trailing words to the remote shell to parse again. A `box` or `start` cure whose name needs no quoting is
  unchanged; the `ssh` hint now also carries `--` before the host.

- **`box move` and `box move <primary> --standalone` no longer land a user's own `<workspace>/box_data/` on the standalone
  store path.** It previously merged into the store, so a colliding file was silently overwritten and a later
  `box rm --purge` deleted the user's content; the copy now aims at the workspace the target resolves. An in-place
  `box convert --standalone` whose root already holds a non-empty `box_data/` is refused rather than merged into.

- **`start` no longer tells a standalone box whose `workset.boxes` points at a directory that does not exist that
  "nothing is registered under it"** or suggests `kanibako create`; it names the repoint and prints a move cure. A null
  `workset.boxes` now carries its own refusal.

- **The "Not registered" hint after an unregistered standalone `create` now shell-quotes the box root,** so its
  `kanibako box register` command runs as printed. An unquoted root with a space was rejected as extra arguments,
  and one holding `;`, `$( )`, or a backtick ran that text as a second command when pasted.

- **`workset ls` no longer shows a registry entry that fails to load as an empty workset.** It names the entry and
  the reason on stderr, shows `ERROR` in the PROJECTS column, and keeps listing the other worksets.

- **A bare `box duplicate <src> <dst>` refuses a source whose `box` setting is not a table,** naming the file and
  section, before anything is copied, named, or registered. Before, the value was copied into the new box at rc 0.

- **`box rm` and `box duplicate` refuse a `box:` that is not a table, naming the file.** They used to drop the bad
  value silently (`rm` parked a deregistered entry with no image) or copy it into the new box. The refusal comes
  before the registry, the workspace, or the name is touched, so fixing the file and retrying works. A bare
  `box duplicate` (no `--to`) still copies the file as it is.

- **A box whose `box:` is not a table is refused before setup, not after.** `box extract --name` onto such a box
  and `start` of a workset member used to leave a new `home/` beside the bad `box.yaml`.

- **`stop --all` no longer hides every mode's skip lines when one registry will not parse.** Each registry
  read is now separate, so an unreadable file warns and costs only the skip lines of the modes it feeds.
  The global `registry.yaml` feeds both standalone and named boxes, so it still costs both and is warned
  about once for each.

- **`box vault restore` and `box vault prune` now confirm before they delete.** Both documented `--force`
  as skipping a prompt that did not exist. Each now asks you to type `yes` and exits 2 on any other answer
  or a closed stdin; `--force` skips only the prompt. A snapshot name that does not exist still fails with
  exit 1 without asking. Not covered: a name that resolves outside the snapshot store still restores unprompted.

- **`create`'s cure lines now quote the box root they name.** The `create --recover`, `start`, plain
  `create`, and `box register`'s `--recover --register` lines a refusal prints pasted a root holding a
  space as two operands. A root without one prints as before. The post-create "Not registered; run
  'kanibako box register <root>'" line still prints the root unquoted.

- **`agent get`, `agent show`, and `agent info` print a stored bool as `true`/`false`**, as `system get`
  does, not as Python `True`/`False`. A stored string such as `"True"` still prints as written. What the
  launch receives is unchanged: an `env` bool still reaches the agent as `True`/`False`.

- **An in-box `box fork` no longer refuses when the helper has no registry path.** The fork reads no
  registry file, yet its precondition required one.

- **`box extract` no longer writes an inherited `box.enable_vault` into a standalone box's settings.**
  Extracting into a standalone root with no box store wrote the system or workset value (`false`) into the
  box's own settings file, though the key stays absent there unless the user sets it. The extract still
  honors that value; it no longer stores it. `--no-vault`, move, duplicate, and convert are unchanged.

- **`workset create` now refuses a system per-owner value that reaches no working-set identity.** With a
  plain `workset.channels.chat: /srv/chat` in the system settings file, `kanibako workset create <path>` printed
  "Created working set …" and exited 0, though `create` refused the same file. It now refuses before
  anything is made or registered, naming the key and the file, as `create` does for `workset.boxes` and
  `workset.logs`. A value anchored with `{meta.workset.path}` still creates.

- **A refused `create <path>` no longer leaves an empty `<path>` behind.** When the system settings file set a
  per-owner workset key, such as `workset.canon` or `workset.channels.chat`, to a value that
  reaches no owner, `create` refused, but only after it had made the directory. It now refuses before making it.

- **`set` now refuses a whole-table reference whose table holds a broken key.** With a stored
  `agent.default.env.Y: '{agent.default.env.Y}'`, `system set box.env.B={agent.default.env}` was accepted and
  written, though launch refused it; it is now refused, naming the broken key inside the table. A table that
  holds its own referrer (`system set box.env.B={box.env}`) crashed `set` and launch with a Python
  `RecursionError`; both now refuse it as a cyclic reference.

- **`set` and `get` now treat a stored value that does not resolve as a bad entry (keyspec §2a).** A
  settings file the command reads could store a cycle, a dangling `{key}`-reference, an unknown
  `{$NAME}` variable, or a chain past the depth cap, and an unrelated `set` still wrote at exit 0.
  Now `set` refuses and names each such entry; `--force` warns and writes, `get` warns and reads on,
  and setting the bad key itself to a value that resolves is not blocked. A reference to a key this
  command's cascade cannot see, such as `{meta.workset.path}` in a system-file `box.*` default, is
  not reported. A file that stored such a value now needs `--force` or a repair before an unrelated
  `set` writes.

- **The `{key}`-reference depth cap (64) no longer depends on the order keys resolve in.** A reference
  that reached an already-resolved key skipped the depth that key stood on, so a chain past the cap passed
  whenever its tail had resolved first. With a stored 70-deep `box.env.V*` chain,
  `system set box.shell=/s/{box.env.V0}` was accepted and written, while a 200-deep chain was refused.
  Launch had the same gap: it accepted a chain past the cap whenever the chain's tail had already
  been resolved through a shorter path, by the same key or another. Both `set` and launch now refuse
  such chains, so stored settings that launched before can now be refused; shorten the chain below
  64 references.

- **A per-owner value refused in the system settings file now gives a cure that works on a first run.**
  The refusal said `kanibako stop --all` stops every running box even when a settings file is refused.
  On a first run (no `kanibako.cfg` yet), `stop --all`, `system set`, `system reset`, and `workset set` exit 1 with the
  same refusal, so the message now says so and tells you to edit the file by hand.

- **`agent set`'s warnings about the agent file name the real file.** A warning raised while checking the
  edit (a capitalized `agent.<Node>`, a dropped `pref` table) named a temporary copy under
  `/tmp/kanibako-agentset-…` instead of the agent's `agent.yaml`; its errors already named the real file.

- **A refused per-owner value now says who would share the path, and its cure adds only what it lacks.**
  `system set box.canon=/x/{meta.box.name}` said the value "names no box identity" and that every box would
  share the path; a box name alone is not box identity, because box names repeat across working sets, so it
  now says same-named boxes in different working sets would share it and the cure appends only
  `{meta.workset.path}`. An anchor the value already holds is no longer spelled twice: the cure for
  `/x/{meta.workset.path}` was `/x/{meta.workset.path}/{meta.workset.path}/{meta.box.name}` and is now
  `/x/{meta.workset.path}/{meta.box.name}`, and `/x/{meta.workset.name}` now gets
  `/x/{meta.workset.name}/{meta.box.name}`. A channel-partition value on the working set's path
  (`workset.channels.mailboxes=/srv/mb/{meta.workset.path}`) now says it leaves the partition unnamed,
  because a partition is keyed by `{meta.workset.name}`, not that boxes would share it. An agent-owned entry
  without `{meta.agent.<agent>.name}` says different agents would share it. The same holds for the read door and
  `start`.

- **A v1.7-era host is hard-blocked until its config file is renamed and `kanibako setup` runs.**
  v1.7.x kept its setup marker in `~/.config/kanibako_config.yaml`, which v1.8.0 does not read, so an
  upgrader got only the "isn't set up yet" advisory and could launch on a store setup never rebuilt.
  While that file exists and the system settings file holds no marker, `start`, `create`, and `agent
  reauth` now exit 1 with an error that names the file and says to rename it to `kanibako.cfg`, keep
  only its `config:` table, and then run `kanibako setup`. This is a migration guard for this release
  only.
- **A `channels:` row whose source probe answers `null` no longer stops the launch.** A packaged
  `channels:` row that reads its probed host path directly — the shape a row takes when it carries
  no `meta_ref` — left a `null` in the bind table when its source key was set to `<None>`, and the
  launch failed with `bindings.rw entry at '…/channels/common' declares a bare-relative host source
  'None'`. That row is a STANDARD bind whose source key is null, so the launch now omits the bind
  and warns once, naming the entry, the source key, and the file that set it — the same behavior
  every other standard bind gets when only its source is null. Setting the entry to `null` as well
  omits it without the warning. A row whose source is a literal path is untouched.

- **A `set` refusal names the reference that is really broken.** A value whose references include
  both a key this command's cascade cannot see and an undeclared key, such as `system set
  box.canon=/x/{meta.workset.path}/{box.nope}`, was refused naming `@meta.workset.path`. It now
  names `@box.nope`, directly or through a stored chain, as keyspec §2a requires. A cycle, the
  reference depth cap, or an unknown `{$NAME}` in the same chain is likewise named in place of the
  unseen key.

- **A retired-entry cure now prints the delete before the set.** Two cures told the user to run
  the `set` first and delete the stale entry afterwards. The `set` reads the file the stale entry
  is still sitting in, and keyspec §2a refuses a write that collides with it, so following the
  printed sequence top to bottom failed at step one. The retired-file-key refusal (`box.agent`,
  `box.agent_name`, `system.default_agent`) and an agent file's nested-table refusal whose fix IS
  a `set` now name the file to delete from first, then give the fix. A nested-table refusal whose
  fix is a hand edit — move the content up one level, or write it in the system file — keeps the
  fix first: a delete printed ahead of it would destroy what the user was just told to move. The
  delete now names the tables ABOVE the entry as well — `agent: default:` and `agent:`, say, when
  the entry deleted was `agent: default: default_agent` — because a table left with nothing under
  it parses as null, and a null there is refused in its own right. Naming only the leaf left the
  file stranded in a state the printed `set` then refused, with nothing pointing at the cause.
  The step's reason now says the `set` refuses wherever it does. When a nested table or a retired
  `box.agent` table sits in an agent's own file, the cure's `agent set` for that agent reads that
  file and refuses until the table is gone; both refusals used to say nothing blocks the write. A
  nested table stored in another agent's file is cured in that agent's file, and its refusal still
  says nothing blocks the write.

- **A stored `agent.default.auto_approve` is cured with a command that runs.** At the agent level
  the cure printed `kanibako agent set default access=…`, which the CLI refuses with exit 1 —
  `default` is the reserved any-agent tier and owns no persona store. That tier's default is
  written at the system scope as the bare key, so the cure now prints
  `kanibako system set access=…`. A `pref.agent.default.*` request is unchanged; it spells its
  node as data and needs no bare key.

- **A null path key refuses with one reason, not two.** The resolver's own null-path refusal
  (`config.*`/`system.*` path tiers, stored or derived) spelled its own sentence — "A `<None>` is a
  value: it does not fall back to the default" — while every other null-path door said it through
  `ERR_CONFIG_NULL_PATH_REASON` ("kanibako gives a null path key no meaning"). Both roads now say the
  shared sentence; the per-key default and the referent line a derived null names are kept, since those
  are the key's own information rather than a second copy of the reason.

- **`set` no longer refuses a reference to a computed sharing-state key.** A value naming a
  `meta.*.auth.*_active` key, such as `box set box.env.X={meta.box.auth.global_active}`, was
  refused as a dangling reference although the launch resolves it. The set-time check now computes
  those keys the way the launch does. `box set` of a reference to a `meta.box.agent.<key>` mirror
  key, such as `box.env.X={meta.box.agent.canon}/x`, now exits 0 where it exited 1 when the key is
  set only in the agent's own settings file or by a built-in agent default: the check reads that
  file and those defaults as the launch does. A reference to an undeclared key, or to a key nothing
  sets, is still refused.

- **`box duplicate` and `box archive` read a named member's recorded workspace when
  `workset.workspaces` is null.** Duplicate copies the files the registry names. When no
  workspace is recorded, or the recorded directory is gone, it refuses before the confirmation
  prompt. Archive runs its git checks on that workspace and records it as the project path, so
  `extract --all` restores the box there.

- **A bind whose destination has a symlinked parent is refused, naming the link and its target.**
  The check now judges every parent between the mountpoint and the box home or project directory,
  not only the one directly above the destination, so a link further up is found. A link that leads
  out of that root, one that does not resolve, and one that resolves to a file rather than a
  directory are each refused, and a symlink at the destination itself is still replaced by a real
  directory. A link resolving to a directory inside the root is stubbed where it points, as before.
  Before, a link above the immediate parent was never reached: a live link leaving the root was
  stubbed at its target, so a directory was created outside the box home, and a dangling one failed
  its `mkdir` at `[Errno 17]` with the error logged at debug and dropped, so the launch carried on
  and failed naming neither the link nor the destination. A link to a file failed the same way, at
  `[Errno 20]`. The trade: a link whose target exists only inside the box, such as one into the
  workspace bind, reads as dangling on the host and is refused with the same message.

- **A reference to `meta.box.agent.<key>` or to a computed `meta.*.auth.*_active` key now sees its
  value at launch.** Before, a value such as a bind source of `{meta.box.agent.canon}/q` resolved the
  reference as absent and mounted `/q`. An agent key whose value reaches its own mirror is now refused
  as a cyclic reference.

- **A launch no longer adopts a standalone box whose `create` was interrupted.** Before, the launch
  printed `Imported standalone box '…'`, dropped the pending create entry, and ran the half-built box.
  Now any launch of a box with a pending create entry exits 1 and names
  `kanibako create --standalone --recover <root>` (or the primary form, or for a named box
  `cd <working-set root> && kanibako create --recover <member>`, which runs from any directory); the
  entry is kept.
  `kanibako box register <root>` refuses such a box the same way and names
  `kanibako create --standalone --recover --register <root>`.

- **The warning for a standard bind set to null offers its source key as the cure only when that key
  can be set to null.** Before, nulling a canon or system channel bind told you to set `system.canon` or
  `system.channels.*` to null as well, and both `system set --null` and the settings read refuse that.
  The warning still names the bind, the file, and the source key.

- **`kanibako system get agent.<node>.<key>` no longer prints `(not set)` for a value the system
  settings file holds under `agent: <node>:`.** The launch applies a per-node value from either the
  node's `agents/<node>/agent.yaml` or the system file's `agent: <node>:` table, but `get` only read the
  node's file. It now also reads the system file's `agent: <node>:` table, never its `self:` table,
  when the node's file does not have the key. This covers `env.<VAR>`, `secret_path.<VAR>`, flat
  settings such as `model`, `label` and `run_args`, and the per-node bind read. The node's own file
  still wins when both files have the key. A key in neither file is still `(not set)`, and a
  non-scalar `env.<VAR>` in the system file is refused like one in the node file. `workset get` and
  `box get` are unchanged, because those files' `agent:` table is never applied. `kanibako agent get
  <node> <key>` is not covered.

- **`system set` and `system reset` refuse an agent node that `system get` refuses.** `kanibako system
  set agent.<node>.<key>=…` (with or without `--null`) and `kanibako system reset agent.<node>.<key>` at a
  node that is not a valid agent are now refused, and nothing is written or removed. That covers a
  persona on a harness no installed plugin provides, such as `agent.nav+zzz.model`, and an agent whose
  plugin is not installed. Before, `set` succeeded and created `agents/<node>/agent.yaml`, and `reset`
  answered "No override" or cleared the file, while `system get` called the same key *"not a valid
  agent"*. The refusal uses the same words as `get`. An existing store for such a node can still be
  edited with `kanibako agent set|reset <node> …`.

- **A `\@` in a box destination is a literal `@`, as documented.** Before, it stopped every launch and
  `box show --effective` with `unexpected unresolved @-reference in a box_dest`.
- **A `$`, `@`, `\` or `~` in a directory name is now kept as part of the path.** Kanibako passed
  the directories it finds itself (your home and XDG directories, the box, the name it takes from its
  directory, and its workspace, the workset root and name, its channel and inbox addresses, the
  packaged files and the agent install) to the settings resolver as expressions, so a character with
  meaning in a settings value was read that way. A `$` stopped `create` and every launch (`Unknown
  variable`). An `@` cut the path at the `@`, or silently dropped the key. A `\` was removed. Those
  directories now enter as literal text everywhere: in the launch, in `box show --effective`, at
  `set`, and when a `box_dest` refers to one of them. Values you write are not affected. A literal
  `$`, `@`, `\` or leading `~` in your own value still needs a backslash.
- **`box move` and `box convert` now carry a box's `workset.logs` files** (its helper log and
  credential-watcher log) when the box gets a new name or a new `workset.logs` directory; before, the
  logs stayed behind under the old name, where nothing wrote them. A move that rolls back puts them
  back. A log file already present under the new name is left in place with a warning naming both
  paths, and the box's own log stays where it was for you to reconcile.

- **A persona node spelled `persona+harness` in a settings file is read, and kanibako prints it that
  way.** In v1.8.0-rc2, a node such as `agent: {navigator+claude: …}` in the system file, or
  `pref: {agent: {navigator+claude: …}}` in a working set's or box's file, resolved to nothing, while
  `box show --effective` reported it unset. It is now read as that node, without a warning; a
  capital node still warns. `set` writes the node as `navigator+claude`, and `reset` clears it. A
  file holding the internal `navigator℘claude` keeps reading, and a later `set` reuses that
  spelling. A table that spells one node both ways is refused, naming both spellings, by `get` as
  well as `set` and `box show --effective`. `box show --effective`, `set` and `reset`
  confirmations, and the capital-node warning name a node as `navigator+claude`, the spelling you
  can paste back. Error messages and warnings name a node that way too: refusals from `get`, `set`,
  and `reset`, the agent settings file refusal and its `kanibako agent reset navigator+claude --all`
  cure, launch refusals, the edit a destination collision tells you to make, and the listing of
  entries that are not settings keys. Only the node changes: a value, a destination, or a segment
  you typed that contains `℘` is printed as written.

- **A foreground box whose session cannot be attached now says so.** When every attach attempt failed
  with the container still up, the retries stopped after `attempt 4/5` with nothing more said. The
  launch now exits non-zero with an error that names the still-running container and the cures
  (`kanibako shell <box>` to look inside, `kanibako stop <box>` to clear it). The box is left running
  so it can be inspected. The retry warning for a failed attach now reads *could not attach to the
  agent session* rather than *container not ready for exec*, because a box whose agent already exited
  fails the same way. The hint to use `kanibako start -N` after a failed launch without `-N` now
  prints for a persistent box too, not only an ephemeral one.

- **`--restart` now clears an exited container.** A container left in the `Exited` state still holds
  the box's name. `--restart` checked only for a *running* box, so a `--restart --ephemeral` or shell
  launch stopped at the "still holding its name" refusal. It now removes any existing container
  through `kanibako stop` before launching. `box info` shows such a container as `exited, still
  holding the name (<container>); clear it: kanibako stop <box>` instead of `stopped persistent`; the
  container need not be persistent.

- **`jq` is now part of the image baseline, so a box without it is reported instead of passing.**
  The shipped claude statusline parses its hook JSON with `jq` and has no fallback: with `jq` off
  `PATH` it still exited 0 and rendered a constant `—/0k $0.00`, which is a permanently wrong
  reading to the auto-loop because `context-usage.txt` is its gate input. `jq` reached the box from
  the droste base image, outside kanibako's contract, so `baseline verify` could not see its
  absence. It is declared in the baseline now, which means `baseline verify` names it missing and
  every image variant installs it — the shared Containerfile step derives its package list from
  `kanibako baseline list`, so this needs no per-image edit. The statusline script itself is
  unchanged.

- **The "no box" error's create command now pastes as printed.** `start`'s suggestion is
  `shlex.quote`d and no longer wrapped in single quotes, so `Error: no box at <path>. To create a
  new box, run:  kanibako create 'a b'` pastes as one argument; a spec with a space or a `'` used
  to paste as a different command.

- **A `null` at a box scalar whose default is a value is now refused, and it is no longer
  silently answered with that default.** `kanibako box set --null box.image` wrote the line and
  the next read handed back `ghcr.io/doctorjei/kanibako-oci:latest` — an image the file never
  held — so `box show --effective` reported a value no tier stored. `box.image`,
  `box.share_images` and `box.enable_vault` are now refused at the door that would write them
  and at the launch (and by `kanibako image`, `baseline verify` and `setup`; `system diagnose`
  reports it), each naming the key, the file and the cure. The refusal applies at every
  tier — system, agent, workset, and box — and names the file of the tier whose `null` won; a
  `null` overridden by a more authoritative tier or by `--image` is not refused, and the override
  wins. A key the files are *silent* about still resolves to its declared default, so an
  untouched box is unaffected. A `null` at `box.shell` is unchanged: its declared `<None>` means
  auto-detect. A box's unset `box.shell` is printed as `null`. A file that already stores one of
  these three keys as `null` is refused at launch until you delete the line; nothing is migrated
  for you.

- **`box show --effective` now reads the selected agent's own `box:` table.** An agent file
  carrying `box: {image: …}` was displayed as the built-in default while the launch used the
  agent's value. It does not cover any other scalar — only the ones an agent file may set.

- `create` refuses a path that a named box already holds as its workspace, at that path or anywhere
  under it, with or without `--standalone`, and names the box and its workset instead of making a
  second box that could not be reached from that path. `--force` does not override this. Connected
  directories that no named box owns, and paths beside one, are unaffected. See *`create` in a
  directory connected to a workset is refused* in [MIGRATION.md](MIGRATION.md).

- **Interrupting `box move`, `box convert` or `box remap` (Ctrl-C) now rolls the operation back.**
  An interrupt skipped every rollback step. A move between worksets could be left half-done: either
  registered in the new workset with its old vault and home already deleted, or not listed at all.
  Meanwhile the only intact copy of its store sat in a `kanibako-unwind-*` directory in the
  temporary directory, which may hold credentials. The rollback now runs on an interrupt as on any
  other failure, and the command still exits 130.

- **A malformed bind entry in an agent file is refused where the file is read, and two spellings
  of one destination are refused everywhere.** A sub-table where an entry goes, an entry of three
  elements, and a bare relative source, under the file's `self:`, `agent:`, `workset:` or `box:`
  table, used to pass `agent show`, `info`, `list` and `get` and refuse only when a box started.
  They now refuse in those verbs too, naming the category, the entry and the file. And because a
  destination is canonicalized on read, two spellings of one destination in one map (`/opt/x` and
  `/opt//x/`, `~/w` and `/home/agent/w`) used to resolve last-wins without a word. They are now
  refused, naming both spellings, in every dest-keyed map: `bindings.ro`, `bindings.rw`, `masks`,
  `caches`, `common`, `seeded` and `synced`, in any settings file.
- **A bare scalar where a bind entry goes is refused where the file is read.** A destination mapped
  to a plain value instead of a list (`caches: {/opt/c: /src}`) in `bindings.ro`, `bindings.rw`,
  `caches`, `seeded`, `common`, or `synced` was stored as written in the system file and in an agent
  file. In a workset or box file it was refused when the settings were resolved, without naming the
  file, and under a `pref.agent.<agent>.` request it was stored as written. It is now refused in
  every settings file and agent file, naming the category, the destination, and the file. A list
  entry and a `null` entry are unchanged, and `masks` values are unaffected.
- **A working-set box whose workspace sits under a repointed `workset.workspaces` directory, or
  whose `workspaces/<name>` is a symlink, is now treated as the working set's own workspace, not as
  a directory you connected from outside.** v1.8.0-rc2 read such a workspace as external.
  `box convert --default` or `--standalone` in place reported success and overwrote or emptied it.
  `box convert --workset <other>` in place recorded a workspace the other working set does not
  hold. `box convert --workset <other> --move` reported success with an empty workspace and left
  the files behind. `box move` to a directory outside the working set was refused with a message
  calling the workspace your own directory. The in-place conversions are now refused like those of
  any other box in the working set. `--move` copies the workspace, then removes the old directory,
  or for a symlink removes only the link and prints `Note: left <target>; it is yours`. `box move`
  now moves the box.
- **A default-mode box whose workspace sits under a working set's repointed `workset.workspaces`
  directory can now be converted into that working set or moved.** v1.8.0-rc2 looked the box up in the
  working set, which does not record it, so `box convert` and `box move` failed with `Project '<box>'
  not found in workset '<ws>'`; only `box rm` reached it. A member the working set does record there is
  still that member. Now `box convert <box> --workset <ws>` records it where it stands when its
  directory is the member directory for its name. When it is not, the in-place convert is refused,
  because it would copy the workspace and leave the old directory with no box; the refusal names
  `--move` and `box move` as the cure. `workset connect` on such a directory is still refused, and now
  names `box convert` (with `--name <directory name>` when the box has another name), `box move`, and
  `box rm` as the cures.

- **A workset's own `workset.yaml` that is not valid YAML, or is a list or a single value, is now
  refused by every command, not only by `start`.** `workset info`, `workset list`, `workset get`,
  `workset share` and the box commands read it as no file at all, so every workset path silently
  fell back to its default, including the vault paths a teardown deletes. They now stop with exit
  code 1, naming the file. `box list` warns, naming the file, and keeps listing the other worksets.
  `workset rm --purge --force` still removes a workset whose file is broken. A `workset.yaml` in a
  directory above the working directory that is not a registered workset is still passed over in
  silence, as before.
- **A retired `auto_approve` refusal now names, in its cure, the agent the entry is stored under**
  rather than the agent being resolved. Before, a box carrying another agent's retired entry was
  told to write the tier to the wrong agent. At the system level, the cure named no agent at all and
  set the any-agent default.
- **The retired-`auto_approve` refusal now prints its steps in an order that works when run as
  printed:** delete the stale entry first, then run the `set`. Before, at the box and workset levels,
  the `set` came first and was refused without writing anything, so following the message left the
  box on the default tier.

- **Ctrl-C during first-run setup now cleans up and exits 130, instead of printing a traceback
  and leaving a half-initialized tree.** An interrupt during first run is a `BaseException`, so it
  skipped the cleanup that removes `kanibako.cfg` when a step after its creation fails; the config
  file stayed, and every later run returned early at the "already initialized" check without
  finishing the data tree. The same cleanup now runs on an interrupt, and the run exits 130 with a
  newline — the code an interrupt during any command already produced — so the next run
  initializes from scratch. Does not cover an interrupt during the initial write of the config file
  itself, nor the pre-verb steps that run before that file exists.

- **An `image-baseline.yaml` entry whose value is not an executable name, or a list of them, is
  refused instead of read.** In v1.8.0-rc2 a package mapped to a number crashed with a bare
  `TypeError` traceback, and one mapped to a table or a nested list was accepted silently, so its
  keys or the stringified inner list were probed as executable names; a null or boolean list item
  (`git: [~, true]`, or a bare YAML 1.1 `yes`/`no`/`on`/`off`) was probed as an executable named
  `None`, `True`, or `False`; and a name carrying a control character (`\x00`–`\x1f` or `\x7f`,
  newline and tab included) was passed to the probe as-is, where a NUL in any one name made the
  probe report every baseline executable missing, so `rig diagnose` listed every package absent.
  Each is now refused with an error naming the file and the package. A number in a list is still
  read as a name (`[a, 2]` gives `a` and `2`), and so is a name with a space or a non-ASCII letter.

- **A box name that belongs to more than one workset is refused instead of silently resolving to
  the wrong target.** `box info`, `stop`, the box lifecycle commands (`remap`, `convert`, `move`),
  and the create path now refuse with `Ambiguous box name '<name>' … Qualify it as
  '<workset>/<name>'`, naming every candidate as `<workset>/<box>`, in each name's stored spelling,
  whatever case was typed. Candidates used to be listed by workspace path, and because
  `workset.workspaces` is settable that path need not contain the workset name, so the message did
  not show what to type. A candidate whose workspace directory is gone is marked
  `[workspace missing]`; it remains a candidate, and what resolves does not change. Previously a
  same-named folder in the current directory silently took its place (`stop` exited 0 against the
  wrong target), or the name was
  turned into a nonexistent `<cwd>/<name>` path. Unknown names still resolve as paths. `start` and
  `code` refuse it the same way; they used to print a generic "no box at <name>" message that advised
  creating a box the user already has.

- **`kanibako stop` stops a box whose `box.yaml` or global `settings.yaml` is not valid YAML or not
  a mapping, and prints the file's problem as a warning.** Before, it exited 1 and the box could
  only be stopped with `podman stop`. Neither file names the container — the name is the box's
  identity (mode, metadata root, registry name or project hash), which resolves without a settings
  file — so the stop now degrades the advisory reads instead of refusing. A file the retry itself
  needs, a malformed `registry.yaml`, still refuses and is reported as before.

- **`kanibako box rm <name>` no longer removes a workset of that name, or, with `--purge`,
  deletes the data of a box that shares it.** `box rm` now acts only on boxes: a box named `<name>` is unregistered
  (with `--purge`, its data is deleted too), and a workset of the same name is untouched. A name
  that is only a workset is refused with `Error: '<name>' is not a registered box.`; remove a
  workset with `kanibako workset rm <name>`.

- **A broken or incomplete kanibako install prints one `Error:` line and exits 1 instead of a
  Python traceback.** This covers missing or malformed rows in the packaged `core-defaults.yaml`
  and keyspace manifest: the behavior floor, the access tier's declared default, pseudo-agent
  tiers, the `env:` section, the kickoff entry and its loader, the core and internal bind rows,
  and a template seed that lands in the managed canon region.

- `kanibako start --agent shell` no longer prints the `start -N` hint when the shell exits
  non-zero.

- **kanibako no longer leaks a temporary directory on every run when `XDG_RUNTIME_DIR` is unset or
  unusable.** With no usable `/run/user/<uid>`, it now reuses one private
  `<tempdir>/kanibako-runtime-<uid>` directory; if that path is a symlink, not a directory, not owned
  by you, not writable by you, or open to group or others, it falls back to a fresh private temp dir.
  Either way it warns. Directories leaked by earlier versions are not removed.
- **A YAML file that refers to itself or nests without bound is refused instead of crashing, and
  two of them are no longer compared path by path.** In v1.8.0-rc2 a cyclic anchor
  (`a: &x {b: *x}`) in a settings file crashed with a raw `RecursionError` traceback, and a few
  hundred bytes of shared aliases could burn minutes of CPU. Any file read through kanibako's
  YAML loader, including a bundle's `rig.yaml`, now stops with an error naming the file. The
  comparison that decides whether two template files hold the same document is bounded the same
  way: it walks each pair of containers once instead of every path to the same leaf, so a staged
  file of shared aliases is still compared in milliseconds rather than minutes. The
  `image-baseline.yaml` overlays now go through the same loader: an overlay that is a list
  or a single value, or that repeats a package, stops `start` and is reported by `rig diagnose` as a
  `[!!] Baseline` settings error instead of being read as empty or keeping the last value; invalid
  YAML in an overlay is an `Error:` line (a `rig diagnose` settings error) instead of a traceback.
- **`kanibako <scope> set` on an undeclared key now names the key and the §0 reason** (e.g.
  `Error: 'agent.default.provider' cannot be set: 'provider' is not a declared agent key of
  'agent.default' (declared: …) (spec §0 — the keyspace is CLOSED).`), the same reason `reset`
  already gave, instead of `Error: unknown config key: …`. The same keys are refused; nothing is
  written.
- **A refused `reset` at the reserved `agent.default` tier now answers in its own verb**
  ("reset the any-agent default with the bare key (e.g. 'model') instead.") instead of telling you
  to "set" one.
- **The launch refusal for a plugin whose access realization has no tier rows no longer blames
  plugin version skew.** It names the real causes — an `access_realization:` block with a missing
  or empty `tiers:` table, or a hand-built `AccessRealization` with no rows — and says to upgrade
  the `kanibako-agent-*` packages, then report it to the plugin's author.

- **The comms hook's mail alert now reaches the agent, not only the user.** `check-comms.sh` put its
  alert only in `systemMessage`, which Claude Code shows to the user and never to the model; it now
  also sends it as `hookSpecificOutput.additionalContext`. It also ignores dot-files in the inbox
  (`.name.tmp`), which are messages still being written, and reports a file name containing a quote,
  a backslash, or any other control character (U+0001–U+001F) as written, including on a box without
  `jq`, instead of garbling it.
- **`--box <name>` picks the registered box over a same-named folder.** In 1.8.0-rc2, run in a
  directory holding a folder with the box's name, `--box <name>` used the folder; the README says a
  box name is resolved first. It now resolves the name first, and `./<name>` still names the folder.
- **A missing, empty, or incomplete packaged canon stops `start`/`create` with an error naming the
  path.** In 1.8.0-rc2 it surfaced as a Python traceback, or an empty canon root let the box start
  with no canon. It is now `Error: …` with exit 1, before any container runs.
- `kanibako start --agent shell -- <cmd>` no longer drops the command.
- `kanibako --agent shell -- <cmd>` runs the command instead of printing the `shell` usage. A
  leading option's value (`--agent shell`, `--box shell`) is no longer taken for a subcommand,
  and nothing after `--` is: `kanibako --agent claude -- ps aux` starts the agent with `ps aux`.
- `kanibako start -- <cmd>` at a box that is already running is refused by name instead of
  silently dropping the command, for every agent; `kanibako shell <box> -- <cmd>` still runs it
  there. See *Reattaching to a running box: flags are now refused instead of ignored* in
  [MIGRATION.md](MIGRATION.md).
- **An unreadable config file is refused with a clean error, not a Python traceback.** In
  1.8.0-rc2 a file that was not valid UTF-8, or was permission-denied, or was a directory
  where a file was expected, escaped as a traceback through `load_doc`'s unguarded
  `path.read_text()`. Each now raises `ConfigError` with the file named and tells you to
  fix or remove the file; an unreadable file (permission denied, directory) also names the
  OS reason.

- **`kanibako box rm --help` no longer refers to the retired `names.yaml`.** In 1.8.0-rc2
  the help text said "Remove a project from names.yaml without touching the workspace."
  The updated text names the three actual targets (default-workset box list, standalone
  registry entry, worksets index) and says the project's own files are never deleted; without
  `--purge`, metadata is retained so the box can be restored with `kanibako box register`.

- **A bad path setting on the very first run is refused with the usual message, not a Python
  traceback.** In 1.8.0-rc2, if the global `settings.yaml` set a `system.*` path key to `<None>`
  before kanibako had ever run, the refusal escaped as a traceback. It now prints the same
  `Error:` message a later run prints, naming the file and the key, and exits 1 as before.

- **A first run that fails partway no longer leaves kanibako half-initialized.** In 1.8.0-rc2 a
  first run stopped by a bad `system.*` path setting, or by a disk error while creating the data
  directories, agent settings, or packaged templates, left `kanibako.cfg` behind, so later runs
  never installed the templates or shell completion. The file is now removed, so the next run sets
  everything up, and a disk error during that first run prints `Error:` and exits 1 instead of a
  traceback.

- **A bind destination spelled with `.`, `..`, or a doubled `/` is the same destination as its
  plain spelling.** In 1.8.0-rc2 such a spelling in `bindings`, `masks`, `caches`, `seeded`,
  `common`, or `synced` was a different destination from the plain path. It is now resolved first.
  A destination containing an `@`-reference or `$VAR` is not resolved this way. If two entries in
  one map now resolve to the same path, the later one wins; remove one.

- **A canon import call that shares its line with other text is reported.** In 1.8.0-rc2 a line
  such as `See __IMPORTSECTION__("notebook.md").` was copied into the agent's instructions as
  text, so the file it named never loaded, and nothing was printed. The call is still not run, but
  each launch now warns on stderr, naming the file and line: a call must stand alone on its line.
  A call quoted in a code span, a code block or an HTML comment is not reported.

- **A leftover `agents/default/` folder is refused instead of read as an agent's store.** In
  1.8.0-rc2 a folder named for the reserved any-agent tier, sitting beside your real agents, was
  read at exit 0 by `agent get`, `agent show`, `agent info` and `agent list`; `agent set default
  <key>=…` then sent you to edit `self.<key>` inside that folder, while the same command with no
  folder names the system file's `agent: default:` table — and every write to that node was
  refused either way. `default` is the reserved all-agents tier, whose settings live in the
  system file, so a folder is never its store. Each of those verbs now stops and names the
  folder, and `agent reset default --all` still clears what the folder holds.

- **A launch reports an agent-selection problem before a problem in the box's settings.** In
  1.8.0-rc2, when both were wrong (for example no default agent, and a `config:` table in the working
  set's file), `kanibako start` reported the settings problem first. It now reports the selection
  problem first, and resolves the box's image and other box settings under the agent it selected.

- **`agent info` and `agent show` resolve a label that refers to an agent's own keys.** In 1.8.0-rc2
  a system-file `agent.<node>.label` such as `@meta.agent.claude.name` did not resolve, and both verbs
  printed the plugin's label instead. It now resolves as it does in the box.

- **`workset share list --effective` and `workset show --effective` say when a box decides a value.**
  In 1.8.0-rc2 a working-set binding whose source referred to a box setting or a box-only path
  (`/opt/@box.image`, `@meta.box.path/x`) previewed with that part left empty (`/opt/`, `/x`), a
  path no box would use. Such a row now reads `(depends on the box)`, since each box may set its own
  value.

- **A value that references a key a `pref:` request supplies is accepted by `set`.** In 1.8.0-rc2,
  with `pref: {agent: {claude: {model: opus}}}` in a working set's settings file,
  `kanibako workset set <ws> workset.env.X=@agent.claude.model/x` was refused as a dangling
  `@`-reference, although a launch in that working set resolves it to `opus/x`. `workset set`
  and `box set` now check a value against the same `pref:` requests the launch reads for that
  target.

- **A mask destination is canonicalized like every other box destination.** In 1.8.0-rc2 a
  `masks` entry kept its spelling as a key, so `/m/` and `/m` were two entries: a `null` at
  `/m` in a box's settings file did not unmask a working set's `/m/`, and the path stayed masked.
  A trailing `/` and a leading `~` in a mask destination now name the same path as the bare
  spelling, as they already did for binds.

- **`kanibako agent <verb> default` and `agent <verb> self` say why instead of "not found".** In
  v1.7.2 and 1.8.0-rc2, `agent set`, `get`, `show`, `info` and `reset` given `default` or `self`
  answered `Error: agent 'default' not found (…/agents/default/…)`, as if the agent were merely
  missing. `default` now reports that it is the reserved any-agent tier, with the cure for what
  was asked: `set` and `reset` of a key say to set the any-agent default with the bare key (for
  example `label`); an `env.<VAR>` or `secret_path.<VAR>` entry is named as the system-scope key
  `agent.default.<entry>`, with the `kanibako system get` command that reads it; a key with
  neither spelling is sent to the `agent: default:` table of the system settings file; `get`
  names `kanibako system get agent.default.<key>`; and `show`, `info` and `reset --all` name that
  same `agent: default:` table. A key that is not declared is refused as undeclared, with no
  cure. `self` reports that it is the per-agent settings file's alias, not an agent. An agent that
  simply does not exist still says "not found", and the exit status is 1 as before.
  `agent reset self --all` still clears a leftover `agents/self/` folder.

- **Setting `box.bindings.ro` to `null` no longer removes kanibako's own binds from the box.** In
  1.8.0-rc2, `bindings: {ro: null}` in a box's or working set's settings file dropped every
  read-only bind, including the ones kanibako delivers itself: the in-box `kanibako` command
  (`/opt/kanibako/kanibako` and `~/.local/bin/kanibako`), the secrets profile snippet, the kickoff
  file, the packaged charter and, with image sharing, the generated `storage.conf`. These binds are
  not settings keys, so a launch now always delivers them as shipped; an entry at one of their
  destinations is refused (see *Changed*). A `null` arm still omits every other read-only
  bind, and your own entries still merge.

- **`box set` and the other `set` verbs accept a reference to `@box.shell` instead of refusing it as
  dangling.**
  `box.shell` declares `<None>` as its default (spec §2b), but nothing supplied it, so a setting
  such as `box.env.SH=@box.shell` stopped `set` with `dangling @-reference '@box.shell' (no such
  config key in the keyspace)`. The default is now supplied, and `set` resolves the reference to
  `<None>`. A `box.shell` you set still wins, and an unset `box.shell` still auto-detects the
  login shell.

- **A launch resolves `@box.image`, `@box.share_images`, `@box.enable_vault` and `@box.shell` at
  their defaults when no settings file sets them.** The launch left all four out unless a file
  set them, so a reference inside a longer value rendered an empty string and a whole-value
  reference was dropped: `box.canon=@box.shell/sub` mounted `/sub/handbook` as the box's
  handbook. With `box.shell` unset, that value is now `<None>`, so the bind is left out and a
  warning names the file that set `box.canon`. A value you set for any of the four still wins.
  See `MIGRATION.md` § *A `null` setting inside a bind's source leaves the bind out instead of
  mounting a host path*.

- **A setting set to `null` inside a path no longer turns the path into one under the host's
  root.** A reference embedded in a longer value rendered a `null` key as an empty string, so
  `@workset.auth.path/x` became `/x`, and the shared-workset vault source
  `@workset.vault_ro/@meta.box.name` became `/<box>` when `workset.vault_ro` was `null`. A
  standalone box's `workset.auth.path` is `null` by default, so an entry naming it needed no mistake
  to hit this. A value that embeds a reference to a `null` key is now `null` as a whole (keyspec
  §0), and the ordinary rules for `null` apply:
  - a `bindings`, `caches`, `common`, `synced` or `seeded` entry whose source becomes `null` is
    left out; v1.7.2 and v1.8.0-rc2 mounted the host path when the reference was embedded in a
    longer source, and v1.8.0-rc2 stopped the launch with `… is NoneType, expected a BindEntry …`
    when the source was exactly one such reference;
  - a `seeded` layer whose destination references one is skipped; any other destination that
    references one refuses the launch and names it;
  - a `secret_path` is left out, so the box starts without that secret, and the launch warns once,
    naming the `secret_path` key, the `null` key it refers to and the file that set the `null`;
    v1.7.2 and v1.8.0-rc2 mounted the host path as the secret;
  - an environment variable is left out of the box, and any other setting reads as `null`.

  A binding you added yourself is left out without a warning; one of kanibako's own binds may warn
  (the next entry). A reference to a key that has no value at all still renders as an empty
  string. See MIGRATION.md, *A `null` setting inside a bind's source leaves the bind out instead of
  mounting a host path*.

- **One of kanibako's own binds now warns when a settings file makes only its entry or only its
  source `null`.** Such a bind (the workspace, vault, channel, canon handbook, helper-log and
  shared-image binds, and a plugin's binds) is left out silently only when its entry and its
  source key are both `null` (keyspec §2a). If a file makes only one of them `null`, or sets the
  whole `bindings.ro` / `bindings.rw` arm `null`, the bind is left out and the launch now warns
  once, naming both keys and that file; v1.8.0-rc2 gave no message for a lone `null` entry. A
  `null` that kanibako's own defaults supply does not warn. This warning names a bind entry as
  `box.bindings.ro[<dest>]` (keyspec §2c: the bracket is an index, not a key segment), and so now
  does every other place kanibako names a bind, `masks`, `caches`, `common`, `seeded` or `synced`
  entry: the rows of `box show`, `workset show` and `system show` (including a `pref.*` request's
  entries), the `--effective` blocks and their `binding_derivations.*` lines, `workset share list
  --effective`, the refusal of an entry that is not a bind, the refusals of two declarations at
  one destination, every `declared by '…'` clause, and the warning when a same-scope `common` and
  `caches` meet there. v1.8.0-rc2 wrote `box.bindings.ro.<dest>`, which is not a key. The spelling
  you type into `get` and `set` is unchanged. See MIGRATION.md, *One of kanibako's own binds
  warns when only its entry or only its source is `null`*.

- **The undeclared-key refusal no longer lists a `meta.box.agent.<key>` entry that no file
  carries.** `meta.box.agent.*` is the read-only copy of the running agent's settings, so an
  undeclared key written under that agent's table (or under `agent: default:`) was copied into it,
  and the refusal named the copy as well, under a cure telling you to delete it by hand from a
  settings file. The copy now takes only declared keys: the refusal names what you wrote, such as
  `agent.claude.zippity`, and nothing else. Where the running agent's plugin is not installed, a
  key under its table is accepted unjudged, as for any other agent; its copy is no longer refused
  in its place.

- **`workset share list --effective` and `workset show --effective` resolve a working set the way a
  launch does.** They read only the working set's own settings file, so they could print a listing a
  launch would not match. A share sourced at `@workset.auth.path/notes` listed `/notes`, and one
  sourced at `@meta.runtime.ws_root/r` listed `/r`. A `config:` table in `workset.yaml` and a
  bare-relative `pref:` request listed at exit code 0 in both views, and an undeclared key in the
  base or system settings file did in `share list --effective`, although every launch in the working
  set refuses them. Both views now read the base and system settings files, apply the working set's
  `pref:` requests, and resolve the `@workset.*` and `@meta.runtime.*` references a launch resolves.
  They exit 1 with the launch's refusal, naming the file that carries the entry. A box's own
  settings file and the agent file are still not read, since a working set names neither. See
  MIGRATION.md, *`workset show --effective` exits 1 on a working set file it cannot resolve*.

- **`set` validates a new value against the settings its command's box, working set, or system
  scope resolves at launch.** `box set`, `workset set`, `system set`, and `agent set` refused a value
  spelled against an anchor the launch resolves, such as `box set box.canon=@meta.box.home/canon`
  or `workset set <ws> workset.auth.path=@meta.runtime.ws_root/auth`, as a dangling reference. The
  check now resolves the value through the box's, the working set's, or the system scope's own
  launch resolve, so those values are accepted and the bare-relative refusal names the root that
  resolve gives. A working set names no box, so `workset set` still refuses a value that needs a
  `@meta.box.*` anchor. The `--private` and `--agent` settings that `box create` writes are
  checked the same way.

- **`box move`, `box convert`, and `box remap` report a failed file operation as an `Error:`
  line, not a Python traceback.** A permission, disk-full, or other file-system error during the
  relocation, or a copy that could not copy some entries, escaped all three commands as a
  traceback. They now print `Error: the relocation failed: <reason>` (for a copy,
  `Error: the relocation failed; N entries failed:` and a `source: reason` line for each of the
  first five entries, as `box duplicate` does) and exit with code 1. What the relocation does, and
  what it undoes on failure, is unchanged. The refusal to land a box inside a working set it is
  not joining also names that working set in its `--workset <name>` cure, where v1.7.0 and
  v1.8.0-rc2 printed the literal `{ws_name}`.

- **A `workset.logs` of `null` means no logs, not the default logs directory.** v1.8.0-rc2 read
  a `null` `workset.logs` as unset, so the helper hub still wrote its message log to the default
  directory and the box still got its `helpers.jsonl` mount. `null` is a value (spec §2a,
  standard binds): the hub now keeps no log, the helper-log mount is left out, the credentials
  watcher's output is discarded, and the purge commands have no box logs to delete. The helper
  socket is still mounted, and `""` still takes the default directory. The launch warns that the
  `box.bindings.ro[~/.kanibako/state/helpers.jsonl]` bind is omitted until that entry is set `null`
  as well (keyspec §2a). See `MIGRATION.md` § *A `workset.logs` of `null` means no logs*.

- **A `workset.boxes` of `null` is refused, naming the key and the file.** v1.8.0-rc2 read a
  `null` `workset.boxes` as unset: `workset connect` created the box under the default
  `<workset>/boxes/` directory, while starting a box refused with a message about the box root.
  Every box needs a box store, so `null` has no meaning here. `workset connect`,
  `box create`, `box list`, and every other command that resolves a box store now stop with
  exit 1 and say which `workset.yaml` sets `workset.boxes` to `null`. See `MIGRATION.md`
  § *A `workset.boxes` of `null` is refused*.

- **A `workset.workspaces` of `null` refuses to create a workspace or launch a box in it, naming
  the key and the file.**
  v1.8.0-rc2 read a `null` `workset.workspaces` as unset, so these commands created the workspace
  under the default directory: `workset connect` of a directory inside the working set;
  `box convert --workset <ws> --move`, and a `box move` or `box convert` (a `--name` rename
  included) that lands inside the working set; `box duplicate --to named`, with or without
  `--bare`; and, where the directory's own `workset.yaml` already has the `null`,
  `box create --standalone`, `box duplicate --to standalone` without `--bare`, and
  `box convert --standalone`.
  They now stop with exit 1 before changing anything. A directory outside the working set still
  connects, now without the `workspaces/<name>` link. Starting a box whose workspace comes from the
  `null` (`start`, `shell`, `code`, or `agent reauth` opening the box) refuses the same way, naming
  the box, where v1.8.0-rc2 mounted the default workspace directory; a box connected from outside
  the working set, and a primary box, still start. A standalone box under the `null` has no
  workspace at all: `box info` shows `Project: <None>` and `box show --effective` lists no
  `~/workspace` bind, where v1.8.0-rc2 showed `<root>/workspace` in both, and `box move`,
  `box remap`, and `box convert` of that box refuse the same way. See `MIGRATION.md`
  § *A `workset.workspaces` of `null` refuses to create a workspace or launch a box in it*.

- **`box move`, `box convert`, and `box remap` no longer delete a working-set box's workspace
  before the operation succeeds.** Moving or converting a box out of a working set released it by
  deleting `workspaces/<name>` first. The copy that should have read it then found it empty — a
  rename in place with `box convert --name` failed and left an empty workspace — and any later
  failure restored the box without its files. In v1.7.0 and v1.8.0-rc2 alike, the workspace was
  lost. The old workspace is now deleted only after the whole operation succeeded and its copy
  landed. If that delete fails, the operation still succeeds (exit code 0) and prints
  `Note: could not remove the old workspace <path>: <reason>`. An old workspace that is a symlink is
  unlinked, never deleted through, with `Note: left <target>; it is yours`. `box remap` of a
  working-set box deletes nothing: where the old `workspaces/<name>` directory is still there, it
  prints `Note: left <path>; remap deletes nothing`. `box move` into a directory inside the
  project being moved is refused with `Destination is inside the project being moved: <path>`; it
  used to report success and delete both the project and its copy.

- **A failed `box move` or `box convert` no longer destroys the box, and a failed
  `box duplicate --to named` no longer deletes what was already there.** Moving a box from one
  working set to another removed its box directory and vault before the move, and a removal that
  failed part-way (a file it could not delete in the vault) discarded the only copy: the box, its
  home, and its vault were gone and it was no longer listed. It is now restored, and the move
  exits 1. Moving or converting a working-set box to primary or standalone mode had the same flaw;
  its old box directory and vault are now removed only after the operation succeeded, and a
  removal that fails there leaves the new box complete, exits 0, and prints
  `Note: could not remove the old store of '<name>': <reason>; left <paths>`. The same Note, without
  a reason, names an old box directory a move between working sets could not remove. A rollback
  into a working set now removes only the directories the operation created: a duplicate, move, or
  convert that failed used to delete a `workspaces/<name>`, `boxes/<name>`, or vault directory that
  was there before it. Each restore step reports its own failure, with
  `Note: could not restore <what> at <path>: <reason>`, and the others still run; the temporary copy
  that a failed restore kept is named with `Note: kept <path>; it holds the box's store as it was
  before the move (it may hold credentials)`. That temporary copy (`kanibako-unwind-*` in the
  temporary directory) was left behind whenever the box home held a read-only directory; it is now
  removed, and `Note: could not remove <path>; it may hold credentials` names one that could not
  be. A directory the rollback created but could not remove is named with
  `Note: could not remove <path>, which this operation created`.

- **`box show --effective` and the `bootstrap` / `transform` reads resolve a behavior value the
  way the launch does.** These three reads built their own settings snapshot without the launch's
  workset, box and credential-sharing anchors, so a behavior value written against one of them —
  `agent.claude.template: @meta.workset.path/tpl`, say — did not resolve there as it does at
  launch. They now take the launch's own inputs. The `kanibako start` refusal of a stored
  `auto_approve` also fills its cure with the box's agent and, for a box that already exists, the
  box's name, where v1.8.0-rc2 printed the `<agent>` / `<box>` placeholders.

- **A config file that is one value or a list, not keys, is now refused, naming the file.** A
  `box.yaml`, `workset.yaml`, agent `agent.yaml`, system settings file or `kanibako.cfg` whose whole
  content is a single value (`hello`) or a list (lines starting `- `) was read as empty, in v1.7.2
  and v1.8.0-rc2 alike: whatever it said was ignored, with no message. The command now stops, exit
  code 1, with `the config file <path> is a single value, not a mapping of keys` (or `is a list`).
  An empty file, or one holding only comments, is still read as empty. See `MIGRATION.md` §
  *A config file that is one value or a list is refused instead of read as empty*.

- **A config file that writes the same key twice is now refused, naming both lines.** In v1.7.2
  and v1.8.0-rc2, `box: {a: 1}` followed in the same file by `box: {b: 2}` read as `box: {b:
  2}`: the last spelling won and the first was dropped with no message. This held at any depth
  (`box.env.A` twice, `self.model` twice) and in every file kanibako reads settings from. The
  command now stops, exit code 1, with `the config file <path> sets 'box' twice (line 1 and line
  2). Remove one of the two, then retry.` A key beside a YAML merge (`<<: *base`) still overrides
  the merged one. See `MIGRATION.md` § *A config file that writes the same key twice is
  refused instead of keeping the last*.

- **A `set` no longer replaces a section the file holds as a value.** In v1.7.2 and v1.8.0-rc2, a
  `set` whose key belongs under a section that the file held as a single value, a list, or an empty
  line replaced it with a table and reported success. In v1.8.0-rc2, with `system: /x` in the
  system settings file, `kanibako system set system.agent=shell` answered `Set` and left `system:
  {agent: shell}`: the `/x` was dropped with no message. The same held at any depth (`box.env:
  7`). The command now stops, exit code 1, with `the config file <path> holds /x at 'system',
  where a table of keys belongs`, and the file is left as it was. See `MIGRATION.md` § *A
  `set` refuses to write under a section the file holds as a value instead of replacing it*.

- **A box lifecycle door refuses a scalar section in the source box's own tier by name, before it
  builds anything.** In v1.7.2 and v1.8.0-rc2, `box duplicate --to standalone`, `remap`, `move`,
  and `convert`, given a source whose own `box.yaml` held `box:` as a single value rather than a
  table of keys, either stopped with a refusal naming the NEW box's `box.yaml`, a file the cure
  could not fix (on `move`, one that did not exist), or, for a number or a bool such as `box: 42`,
  raised `TypeError: argument of type 'int' is not iterable`. They now stop, exit code 1, naming
  the source file: `the config file <path> holds 42 at 'box', where a table of keys belongs, so
  'box.' keys cannot be written under it. Fix or delete 'box' in that file by hand, then retry`,
  and the file is left as it was. On `box duplicate --to standalone` the refusal lands before the
  confirmation prompt and before anything is created or copied, so the retry the cure asks for
  succeeds. A `box:` section held as `null` is refused the same way, like any non-table.

- **`kanibako workset show` and `kanibako system show` printed a declaration's sources as a Python
  list, under the destination as the file spelled it.** A `caches: {~/.cache/uv/: [uv]}` entry in a
  working set's file printed `workset.caches.~/.cache/uv/ = ['uv']`. It now prints
  `workset.caches./home/agent/.cache/uv = uv`: the source as written, followed by its mount options
  in brackets when it has any (`uv  [Z,U]`), under the destination kanibako resolves it to — `~`
  is the box's home and a trailing `/` is dropped — which is the key the `--effective` blocks name
  it by, so one declaration no longer carries two spellings in one command's output. This applies
  to `bindings.ro`, `bindings.rw`, `caches`, `common`, `seeded` and `synced`, plain and
  `--effective` alike, and to a `pref` request that carries one of those maps; `masks` rows are
  unchanged. The agent rows of `kanibako system show` printed such a map as a Python dict
  (`caches = {'~/c/': ['uv']}` for `agent.default.caches`) and now print it the same way
  (`caches./home/agent/c = uv`); any other table there, such as `env:`, prints one row per entry
  (`env.X = 1`) instead of a dict. Display only; nothing to do on upgrade.

- **Plain `kanibako workset show` and `kanibako system show` said nothing about a table kanibako
  drops, and other views repeated the warning.** A settings file may not set a containing scope's
  keys — a `system:` table in a working set's file is ignored — and the keyspace spec says such a
  table is dropped "with a warning naming the file and key". A `pref:` table in the system settings
  file is ignored the same way. The plain views printed no warning for either; they now print it. A
  view that reads the file more than once printed the warning each time (four times for one key in
  `kanibako box show --effective`); each dropped key in a file is now named once per command.

- **A `config.*` or `system.*` path key set to `null` is now refused by name.** A `null` under the
  Layer-1 `config:` table (`config.data: null`), or at a `system.*` path key in the system
  settings file (`system.backup: null`), became the text `None`. The command then stopped with a message about
  `None` as a bare relative path, a directory the user never wrote. The command still stops, exit
  code 1 as before, but the message now names the file and each key set to `null`. The cure is to
  delete the line to use the key's default, or set the path you mean. For a `system.*` key,
  `kanibako system reset <key>` also works. `system.agent: null` is not a path key and is
  unaffected.

- **An entry at a settings file's top level that names none of the keyspace's namespaces is now
  refused like any other undeclared key.** v1.8.0-rc2 already stopped the command on an undeclared
  key and named it, but only inside a namespace's table (`box:`, `workset:`, `system:` and the
  rest). An entry at the top level of a `box.yaml`, a `workset.yaml`, the system settings file or
  the site base file (`/etc/kanibako/settings_base.yaml`) was not checked: `zzz: foo`, a bare
  `template: foo`, or a dotted `box.env.X: 1` — which kanibako never splits into tables — let the
  box start, and the entry was carried along unread. It is now named in the same refusal, with the
  same cure: delete the line by hand, or move the setting into the table it belongs to. `meta:` and
  `binding_derivations:` are still dropped with a warning. See
  `MIGRATION.md` § *An undeclared key in a settings file now stops the command, and the cure
  is a hand-edit*.

- **A key at the top level of an agent's `agent.yaml`, beside `self:`, is now refused instead of
  ignored.** The agent settings file holds its settings under `self:`, and nothing else at its top
  level was read — nor in 1.7.2, whose `agents/<agent>/settings.yaml` was read the same way. So a
  `model: opus` written one level too high, or any other stray key there, let the box start and
  never reached it, with no message; the top-level check for the other settings files did not
  cover this one. It now stops the command, naming the key and the file: move the setting under
  `self:`, or delete the line. A top-level `system:`, `meta:`, `pref:` or `binding_derivations:`
  table is still dropped with a warning, and an `agent:`, `workset:`, or `box:` table is now read
  (next entries). See `MIGRATION.md` § *An agent's settings file has
  ONE level: everything sits directly under `self:`*.

- **An `agent:` table at the top of an agent's `agent.yaml` is now read, like the `agent:` table in
  any settings file.** In 1.7.2 (whose file was `agents/<agent>/settings.yaml`) and 1.8.0-rc2 the
  file's reader took `self:` alone, so `agent: {default: {model: sonnet}}` in
  `agents/claude/agent.yaml` reached no box, without a word.
  It is read now: `agent: default:` sets the every-agent defaults, applying only while that agent
  runs (its file is read only then) and beating the system settings file's `agent: default:` —
  the defaults only: a system-file `agent: claude:` value still beats this file's
  `agent.default.*` (a named agent's key beats a default). `agent: <this agent>:` sets the same keys
  `self:` does, and the `agent` verbs treat the two spellings as one: `agent list`, `get`, `show`
  and `info` display what either holds, and `agent set` / `agent reset` change a value where it is
  written (a new value goes under `self:`). Another agent's node merges but is never used, since
  that agent's own file is the one read when it runs. The same setting under both `self:` and
  `agent: <this agent>:` refuses, naming both spellings and the file, in every `agent` verb that
  reads the file as well as at a launch; so does a value in place of the table (`agent: 5`,
  `agent: null`, or a bare `agent:` line) or of one agent's table (`agent: {claude: 5}`), and a
  key in it that is not a setting of that agent (`agent: {claude: {bogus: 1}}`), as a key under
  `self:` already did. `agent reset <agent> --all` now clears this table too, and counts its settings. See `MIGRATION.md` § *An agent's
  settings file has ONE level: everything sits directly under `self:`*.

- **A `workset:` or `box:` table in an agent's `agent.yaml` is now read**, as defaults for the
  working set and box while that agent runs, below the working set's and box's own files. Until now
  it was ignored without a word. A `box: image:` there now sets the image a launch runs and the one
  `box info` shows. `box info` now reads the selected agent's file, so a malformed one refuses there
  as it does in `box show`. A value where the table goes (`box: null`, `workset: 5`) refuses, naming
  the file and key; `agent reset <agent> --all` removes it.

- **`self: null` (or any value) in an agent's `agent.yaml` now refuses**, as the system file's
  `agent: {claude: null}` does; it was ignored. **A null category under `self:` (`caches: null`)
  resets that category** for the agent, as in any other settings file. `agent reset <agent> --all`
  removes either.

- **tweakcc reads `agent.<agent>.transform_settings` from the resolved settings**: the system file's
  `agent: claude: transform_settings:` now applies (the agent file still outranks it), and the
  transform, bootstrap, and `box show --effective` lookups read the agent file's `agent: default:`
  table as a launch does.

- **A persona's token check counts the token the launch delivers, at every scope.** Before a persona box
  is created or launched, kanibako checks that its custom endpoint has a bearer token, or an explicit
  `null` for a keyless endpoint. That check read only the persona's own `secret_path` (for example
  `agent.navigator+claude.secret_path.ANTHROPIC_AUTH_TOKEN`), so a token the launch mounted from
  `agent.default` or from the `box`, `workset` or `system` scope was refused with "no usable auth
  token". The check now reads the launch's own per-variable cascade: a mounted token counts wherever
  it was declared; a token whose mount point is masked does not count, because the box would start
  without it; and a `secret_path.<VAR>: null` that wins the cascade at any scope declares the endpoint
  keyless. A broken path at the winning scope still refuses rather than falling through to a lower
  one, because it is the path the box would mount. A codex persona's `env_key` is still chosen only
  from the persona's own `agent.navigator+codex.secret_path` names, so a secret another scope delivers
  is never handed to its endpoint. A malformed settings category is now reported before the token
  check.

- **A `secret_path.<VAR>: null` now stops a lower scope's token from being mounted.** A `null` at the
  box, working set, or agent scope says the endpoint needs no token, and the persona token check
  already read it that way. The launch still mounted the token a lower scope pointed at, though (for
  example a `system.secret_path.ANTHROPIC_AUTH_TOKEN`), so the box received a token its settings had
  turned off. The `null` now wins its variable for the mount too: nothing is mounted at
  `/run/kanibako/secrets/<VAR>` and the variable is not exported. A `secret_path` whose value refers
  to a `null` key behaves the same way.

- **The `agent` verbs refuse an undeclared entry in an agent's `agent.yaml` as a launch does, down
  to what is inside a category.** In v1.8.0-rc2 `agent show`, `info`, `list` and `get` answered rc 0 for a file a
  launch refused over its contents — an environment variable name that is not one
  (`self: {env: {1BAD: x}}`) — and both readers dropped, without a word, a value written where
  `env`'s or `secret_path`'s table goes (`self: {env: 5}`, or a bare `env:`). Both now stop, naming
  the entry and the file: an undeclared entry inside a category (`self: {bindings: {zz: …}}`, an
  arm that does not exist), and a value in place of the `env` or `secret_path` table, under `self:`
  as already under the file's `agent:` table. One refusal names every such entry at once, as the
  launch's does. One agent spelled twice in that table (`agent: {Claude: …, claude: …}`) now
  refuses in these verbs too, naming both spellings, in a refusal of its own. `agent reset <agent>
  --all` still opens the file. See
  `MIGRATION.md` § *An agent's settings file has ONE level: everything sits directly under
  `self:`*.

- **`self` is refused as an agent name in a key.** It is only the name of an agent file's own
  top-level table. In v1.8.0-rc2 `system set agent.self.model=x` answered `Set` and created
  `agents/self/agent.yaml`, and an `agent: self:` table in the system settings file started a box
  without a word; both now refuse, naming the key, as `system get agent.self.model` already did.
  In an agent's `agent.yaml`, an `agent: self:` table refuses too, and a leftover `agents/self/`
  folder stops `agent list`, `info`, `show` and `get`, naming its path; `agent reset self --all`
  still clears it.

- **`agent show`, `agent info` and `agent list` refuse that stray key beside `self:` too.** In
  v1.8.0-rc2 they read an `agent.yaml` carrying one without a word, as a launch did. They now stop
  with the launch's message, naming the key and the file. `agent reset <agent> --all` does
  not refuse: it clears the settings under `self:` and in the file's `agent:` table, and leaves the
  stray line, which is not a setting, for you to move or delete. See `MIGRATION.md` § *An agent's settings file has ONE
  level: everything sits directly under `self:`*.

- **`workset share list --effective` now refuses a working set file that carries an undeclared
  key, as a launch does.** v1.8.0-rc2 already stopped a launch on an undeclared key and named it,
  but this listing resolved the same `workset.yaml` without that check: a `workset: {frob: 1}`
  listed its shares and exited 0 while every box in the working set refused to start. A working
  set with no shares at all was not resolved by it either, and answered *No bindings configured*
  at rc 0 whatever else its file carried. It now prints the launch's refusal, naming the entry and
  the file, and exits 1, shares or none; `workset show --effective`, which resolves the same way,
  does too. The message speaks of *this working set* and points at the `workset` verbs, not the
  `box` ones. See `MIGRATION.md` § *An undeclared key in a settings file now stops the
  command, and the cure is a hand-edit*.

- **The undeclared-key refusal no longer says `box reset` cannot remove the entry.** Its last
  line in v1.8.0-rc2 read *"'kanibako box reset' cannot remove what is not a key"*, and the rc2
  entry *"BREAKING: an undeclared key in ANY settings file now stops the command"* repeated it. That holds for the
  one-key form only: `kanibako box reset --all --force` removes the entry when it sits in the
  `box:` table of the box's `box.yaml`, together with every other setting there. The line now
  reads *"'kanibako box reset <key>' cannot remove what is not a key"*. Deleting the one line by
  hand is still the cure that keeps your other settings.

- **`reset --all` counts every setting it removes, in the same unit at every scope.** The
  printed *"Reset N override(s)."* counted each entry of a table as one in some places and each
  setting inside it in others. In v1.7.2 and v1.8.0-rc2, `kanibako agent reset --all` counted each
  key under `self:` once, and `kanibako system reset --all` counted each key under an agent's table
  in the system settings file once, so an `env:` table of three variables was 1; a table for a
  contained scope (`box:` in a `workset.yaml`) was counted setting by setting. All of them now
  count setting by setting: that `env:` table is 3. The count is now
  the number of lines `show` lists as overrides at that level. Anything else the reset removes is
  named after the count instead of being added to it: *"Reset 1 override(s); also removed 2
  undeclared entries."* for entries `show` lists as undeclared, and *"… unlisted entries"* for
  entries `show` does not list at all, such as an `agent:` table in a `box.yaml` or `workset.yaml`,
  which the launch ignores. Before, both were added into N, so `kanibako box reset --all` on a
  `box.yaml` holding one setting and an ignored two-key `agent:` table said *"Reset 3
  override(s)."* while `box show` listed one line. What is removed is unchanged.

- **`kanibako box reset --all` and `kanibako workset reset --all` now clear the `pref:` table
  too.** They asked *"Remove all config overrides?"* and then left every pref in place —
  `pref.system.agent` and each `pref.agent.<agent>.<key>` — so the box kept its agent choice and
  agent tweaks, and the printed *"Reset N override(s)."* did not count them. A pref is written only
  at the box or workset level, and `show` already lists it as an override, so `--all` now removes
  the whole table and counts each line `box show` lists for it (one per destination of a
  bind-shaped request). An entry in the table that is not a pref, which `show` lists as
  undeclared, is removed too, and the message names it as an undeclared entry rather than
  counting it as an override.
  `kanibako box reset pref.<key>` still clears a single pref.
  `kanibako system reset --all` is unchanged: a pref cannot be set at the system level.

- **`kanibako system show` lists an undeclared entry in the `agent: default:` table once.** It
  printed the entry both as an override and under the undeclared heading; it now appears only
  under the undeclared heading.

- **A `config:` table in a settings file now stops the command, and says where each entry
  belongs.** The `config.*` keys are the bootstrap paths, and they live only in `kanibako.cfg`
  (site-wide, `/etc/kanibako/base.cfg`). A declared one (`config.data: /elsewhere`), or an empty
  `config: {}`, in a `box.yaml`, a `workset.yaml`, the system settings file or the site base file
  (`/etc/kanibako/settings_base.yaml`) let the box start, and the store stayed where it was
  whatever the table said; anything else (an undeclared, nested, bare or non-table entry) already
  stopped it, as an undeclared key. The refusal now names the file and each entry with its cure: a declared key
  (`config.data`, `config.registry`, …) moves under `config:` in `kanibako.cfg`, whose path the
  message prints, and there it relocates that path for every box; anything else (`config.zzz`, a
  nested `config.box.image`, a `config:` that is not a table or holds nothing) is not a key
  anywhere and is deleted. `box show`, `workset show` and `system show` list the entries under a
  heading of their own, with the same cures; `system show` no longer prints them as overrides. See
  `MIGRATION.md` § *An undeclared key in a settings file now stops the command, and the cure
  is a hand-edit*.

- **A dotted name like `env.X` under `box:` is now refused like any other undeclared key.** Under
  `box:` in a `box.yaml` — or inside `workset:`, `system:`, `agent: claude:` or `box: auth:` — an
  entry spelled `env.X: "1"` or `zzz.q: 1` let the box start, and the entry was carried along
  unread: kanibako never splits a dotted name into tables, so `box: {env.X: "1"}` is not the
  `box.env.X` it spells. Each is named in the same refusal as an undeclared top-level entry (*"An
  entry at a settings file's top level that names none of the keyspace's namespaces is now
  refused"*, above), and `box show`, `workset show` and `system show` list it among the undeclared
  entries, spelled as the refusal spells it (`box | env.X`) rather than as the key it resembles.
  See `MIGRATION.md` § *An undeclared key in a settings file now stops the command, and the
  cure is a hand-edit*.

- **A `null` at a bare `bindings:` is now refused like any other undeclared key.** A bindings
  reset sits at the arm: `bindings: {rw: null}` drops the read-write bindings a higher level set.
  In v1.8.0-rc2, `bindings: null` under `box:`, `workset:`, `system:` or `agent: <agent>:` was
  instead taken as a reset of both arms, with no message, though `bindings` alone names no key. It
  is now named in the same refusal (*"'box.bindings' is a namespace, not a key: bindings are
  declared per ARM"*). To clear both arms, write `ro: null` and `rw: null` under `bindings:`. See
  `MIGRATION.md` § *An undeclared key in a settings file now stops the command, and the cure
  is a hand-edit*.

- **`box show`, `workset show` and `system show` no longer list lines from a table a launch
  ignores.** A settings file may not set a containing scope's keys (spec §0), so a launch drops
  an `agent:` table in a `box.yaml` whole, warning with the file's name — yet `box show` printed
  that table's settings as overrides (`model = opus`) and listed a dotted entry in it as
  undeclared (`agent | default | foo.bar`). `show` now reads a settings file the way a launch
  does, so a table the launch drops gets no line: that also covers an `agent:` or `system:` table
  in a working set's file, a `workset:` or `system:` table in a `box.yaml`, and a `pref:` table in
  the system settings file (a request may be written only in a working set or box file, spec
  §2h). `box show` still prints the launch's warning, as do `workset show --effective` and
  `system show --effective`; plain `workset show` and `system show` print nothing for such a
  table. `box show --effective` no longer marks an agent setting `(override)`: the mark came from
  that same `agent:` table. Nothing to migrate: the lines had no effect.

- **`box get` and `workset get` no longer read back a `pref.*` request that is not a key, and
  `box reset` answers a name that is not a key as `get` does.** A pref may target only
  `system.agent` or `agent.<agent>.<key>` (spec §2h), and the closed keyspace holds only those
  requests, but the key check accepted `pref.<key>` for any key: a hand-written
  `pref: {box: {image: …}}` read back through `box get pref.box.image` as if it were set, and
  `box show` listed it as a request. `get` now refuses the name, and `show` lists the entry once,
  among the undeclared entries it tells you to remove by hand. `box reset pref.box.image` (and
  `workset reset`) removed such an entry as if it were a request, or answered `No override`, and
  `box reset box.zippity` answered `Error: unknown config key: box.zippity`; both now refuse the
  name with `get`'s message, and a stored entry stays for that hand edit. Launches are unchanged:
  they already refused such a request by name. Nothing to migrate.

- **A bare relative path typed by hand into a settings file is now refused for every path key,
  not only some.** The v1.8.0-rc2 entry *"A path setting written as a bare relative path is now
  refused instead of being anchored somewhere"* promised this, but when kanibako read a settings
  file back it checked only the `config.*` and `system.*` path keys, the workset directory keys,
  the `workset.channels.*` leaves, and a path key that a bind source is built on (such as
  `box.canon` in `@box.canon/handbook`). A value none of those checks reached was used as
  written: `workset.auth.path: auth` in a `workset.yaml` made the workset credential store
  `auth/<agent>`, relative to whatever directory you ran the command from. A bare relative
  `secret_path.<VAR>` was caught only when kanibako built a box's mounts, and with a different
  message. Every path key a settings file stores is now checked when kanibako resolves a box's
  settings, with the same two-readings message `set` gives. This check names every offending key
  it finds in one refusal, each with the file that holds it. The earlier checks still run first
  and still stop at the first fault they find, so a file with several faults can take more than
  one pass. `workset share list --effective` and `workset show --effective`, which preview what a
  box in the working set would get, run this check too. ⚠️ **A hand-edited value that rc2 accepted
  can now stop the command** — respell it as `MIGRATION.md`, *A bare relative path in a settings
  key is refused*, describes.

- **A template set with `kanibako system set` or `kanibako agent set` was ignored at create.**
  Both verbs write `agent.<agent>.template` to the agent's settings file,
  `<data>/agents/<agent>/agent.yaml`, but the create-time seed read only that file's category
  tables, never its values. The value did nothing: a new box took the agent's default template
  instead (the agent store's `template/`, or none for a plain-shell box). 1.7.2 ignored the value
  the same way, in the file it wrote, `agents/<agent>/settings.yaml`. The seed now reads the file
  as a launch does, so the template you set seeds a new box's home and supplies the agent layer
  of its handbook chapter, and `kanibako system set --null agent.<agent>.template` skips that
  layer in both. Boxes that already exist are unaffected: seeding happens once, at create.

- **A box name with non-ASCII letters could overflow the helper socket path.** The host socket
  path was measured in characters, but the AF_UNIX limit is in bytes, so a name such as a CJK one
  could pass the check and then fail with `AF_UNIX path too long` when the helper hub started. The
  path is now measured in UTF-8 bytes: a path under 104 bytes keeps the name
  `<box>-<workset>.sock`, and a longer one gets the hashed name. A box with a non-ASCII name
  whose path was 104 to 107 bytes long, which used to keep the plain name, now gets the hashed
  name. The socket is recreated at every launch, and the path inside the box, `~/.kanibako/state/helper.sock`, is unchanged; see MIGRATION.md ("The host
  helper socket name is measured in bytes").

- **In a standalone box, a `seeded` entry naming `@workset.template` seeded from the host path
  `/box/home`.** The keyspec declares `workset.template` `<None>` for a standalone box, and a
  template layer whose source is `<None>` is skipped. But the box carried no `workset.template` at
  all, and an unset key inside a path renders as an empty string, so `@workset.template/box/home`
  became `/box/home` on the host. A standalone box now resolves `workset.template` to `None` and
  skips the entry. `workset.channelroot` and the four channel keys
  `workset.channels.{common,chat,broadcast,share}` were unset the same way and now resolve to
  `None`, as declared.
  ⚑ **Three changes against v1.8.0-rc2.** There, a `null` at `system.channels.common` or
  `workset.channels.common` silently dropped that channel's mount (`~/channels/common` or
  `~/channels/workset/common`). It now refuses the launch, as a `null` at `chat` or any other
  channel key already did. To go without the mount, suppress the mount itself:
  `box.bindings.rw: {"~/channels/common": null}`, or `{"~/channels/workset/common": null}` for the
  workset channel.
  A `null` at a non-key such as `box.bindings.<name>` or `agent.seeded.<dest>` used to vanish
  silently; it is now refused by name like any other undeclared entry. And a `null` at
  `<scope>.env.<VAR>` or `<scope>.secret_path.<VAR>`, where the VAR is spelled like a category
  (`common`, `seeded`, `masks`, `bindings`, `caches`, `synced`), was dropped, so the value from a
  lower scope still reached the box; it now resets the variable as written.

- **`kanibako-min` shipped without kanibako or the baseline tools.** Its base, droste-seed, has
  no pip, so the image build skipped the cli install in silence, and the baseline tool list it
  derives from `kanibako baseline list` came back empty (measured on the published
  `kanibako-min:1.6.0`). The build now installs pip where the base lacks it and fails loudly if
  either step does.

- **`box move` and `box convert` emptied the vault.** Every relocating path created the
  destination's `vault/ro` and `vault/rw` leaves empty, and teardown then deleted each source leaf
  the box owned — a per-box leaf under its vault directory, or a standalone box's removable vault —
  so those contents were gone. Leaves teardown keeps (shared or foreign ground, a standalone box's
  retained vault) were never lost, but the new box started without them. Owned leaves' contents now
  move before teardown on every relocating path of both verbs, the unwind restores the source on
  failure, and reuse-in-place relocations are untouched. A kept leaf that holds something now says
  so on stderr: `Warning: not carrying vault contents from <src> …` for a primary or named box
  whose leaf is not a per-box directory under its vault directory, and `Note: the new vault starts
  empty …` for a standalone box's retained vault; both name where the contents remain. A disabled
  vault (`box.enable_vault: false`) is unchanged. Every symlink in the vault is carried as a
  symlink with exactly the text it had, never followed, so a dangling one carries like any other.
  A vault entry that cannot be copied, such as an unreadable file, aborts the move or convert with
  an error naming the source and destination and the entries that failed, and the relocation is
  unwound.

- **A list or a map written at `<scope>.env.<VAR>` or `<scope>.secret_path.<VAR>` was coerced with
  Python's `str()` instead of being refused.** Both families hold one scalar, and the coercion was
  not a display slip: a list at `box.env.FOO` was exported *into the box* as the literal text
  `['--x', '--w']`, so the variable the box read was a Python repr; `kanibako system get` answered
  the same repr; and at `secret_path.<VAR>` the repr became the host path kanibako looked for,
  which then failed with a complaint that an absolute path was "a BARE RELATIVE path" — naming a
  defect the settings file did not have. Both families now refuse a non-scalar, naming the key, at
  launch and at `get` alike. ⚑ **Nothing to do on upgrade unless a settings file already holds
  one:** `config set` takes a single scalar and could never write a list or a map, so such a value
  is hand-authored. Quote it as the one value the variable is meant to hold — `"--x --w"` is one
  variable holding two words — or declare a second `secret_path.<VAR>` key for a second secret.
  ⚑ Scalars are untouched: a number, a bool, the empty string and a `null` reset all read back and
  deliver exactly as before.

- **`kanibako system set system.cache=<path>` was accepted and changed nothing.** The key is
  declared and settable, and it did resolve — into a field no consumer read. Both caches kanibako
  keeps under its cache root, the tweakcc patched-binary cache and the image digest cache, were
  placed instead under `$XDG_CACHE_HOME` joined to the *last segment of `config.data`* — a
  directory the setting could not reach and one `docs/tweakcc.md` has never named. Both now live
  under `system.cache`, and setting the key moves them together. ⚑ **Nothing to do on upgrade, and
  on a default install nothing moves**: `system.cache` defaults to `$XDG_CACHE_HOME/kanibako`,
  which is byte for byte where the old derivation already put it. If you have repointed
  `config.data` to a store whose last segment is not `kanibako`, your caches move to the key's
  value and the old directory is left behind; both are rebuilt on demand — the binary is
  re-patched at the next launch and the digest cache re-reads the registry — so there is nothing
  to copy and nothing is lost.

- **The tweakcc patched-binary cache moved into the agent store, and the box mounts it at
  `~/.kanibako/cache/tweakcc`.** It lived by default at `$XDG_CACHE_HOME/kanibako/tweakcc`, and
  only helper boxes saw it, read-only at that same host path. It is now the declared
  `agent.claude.caches` entry (spec §2d): host source `agents/claude/caches/tweakcc`, in-box dest
  `~/.kanibako/cache/tweakcc`, delivered by the category route like every other bind. The box and
  its helpers both mount it there, read-write. A persona launch shares one cache per harness
  through the persona symlink shim. Upgrade the claude plugin with core. ⚑ **Nothing is lost:**
  the first start re-patches the binary into the new host directory; delete
  `$XDG_CACHE_HOME/kanibako/tweakcc` by hand if you want the space back. ⚑ This supersedes the
  `system.cache` entry above for the tweakcc half: `system.cache` is the host cache root only, it
  holds the image digest cache, and it moves nothing in the box. See `MIGRATION.md`, "The tweakcc
  cache mounts at `~/.kanibako/cache/tweakcc` in the box".

- **A persona probe that `box create` or `box start` could not verify said so without saying where
  it had read the endpoint and model.** The message named the endpoint, the model actually sent and
  the provider's own words, and then left the user to guess which of their files any of it had come
  from — a persona can be configured in the persona-grata store, in an agent settings file or
  through the keyspace, and the message named none of them. All four messages — a refusal and an
  inconclusive one at each door, the launch refusal being the only arm that stops anything — now
  carry the line **whenever the endpoint answered**. When it never answered there is no evidence
  block to carry it, which covers the commonest inconclusive of all: the endpoint that could not be
  reached. At `create` the values are the store entry's own and the line names the store directory
  exactly; at launch they come off the collapsed cascade, so it names the keys and the places that
  can hold them instead. ⚑ The line names a *source*, never a cascade level. A caller that cannot
  answer prints nothing rather than guessing, and the settings merge does not retain the level a
  value won at, so the line says which mechanism produced the values, not which scope set them.
  ⚑ And it speaks only for what the lines above it actually show. Where the box resolves a tier
  alias through an env var, the line says the endpoint and the model it was *resolved from* came
  from that source, because the id printed on the model line is the one that went on the wire and
  not the one the source holds. Where the persona names no model at all — a valid configuration,
  and still probed, with the key left out of the request — the model line reads `(omitted)` and the
  line speaks for the endpoint alone, because an omission did not come from anywhere.

- **The `box create` warning has never named the endpoint when the probe came back without a
  status, and sharing the evidence block did not close that.** Each gate renders one message out of
  two pieces — an introducing sentence and an evidence block — and only the block was shared, so
  the two sentences stayed apart: on the one arm where there is no block to print, `create` said
  `the persona endpoint refused the probe` with no endpoint anywhere in it, while the launch gate
  named it — as it did before that change and after. ⚑ Nothing regressed here; the create door
  simply never had an endpoint in this sentence to lose, and single-sourcing the block left the gap
  exactly where it was. That arm is reachable only from a third-party plugin that builds a refusal
  by hand, which is exactly the caller least able to work out what was refused. Both pieces are
  single-sourced now.

- **`--null` answered with Python's spelling of nothing.** `kanibako system set --null run_args`
  replied `Set run_args=None`, and so did the confirmation for a scope secret pointer, a per-node
  secret pointer and a per-persona agent setting — four of the nine `set` confirmations
  interpolated the value raw, while the other five already said `null`. That is not only an
  inconsistency: `None` is not a spelling the CLI reads back as nothing. At a typed key it is
  refused outright (`expects a boolean (true/false/1/0/yes/no), got 'None'`), and at a
  string-valued key it is accepted as the literal three letters — so a user who retyped what they
  had just been shown stored `run_args: [None]` and was answered `Set run_args=None` a second time,
  with nothing to say the two messages meant different things. Every door now spells an explicit
  null `null`: the YAML the settings file holds, and what the other five confirmations already
  printed. ⚑ Only the message changed. `--null` writes the same real YAML
  null it always did, and it is still the only way to ask for one — `key=null` stores the literal
  string `null`, as it always has. ⚑ Nothing to do on upgrade: `--null` did not exist in 1.7.2, so
  no released version ever printed this.

- **The read verbs answered `None` for a value the file holds as `null`, and `(not set)` for one it
  holds as `""`.** `kanibako system get system.env.FOO` printed `system.env.FOO=None` over a
  settings file whose line really reads `FOO:` — Python's spelling of nothing, at the one door whose
  job is to read a stored value back. Like the `set` confirmation above it was not a display nit:
  `None` is not a spelling kanibako accepts, so retyping what `get` had just shown you stored the
  literal three letters at a string-valued key and was refused outright at a typed one. The empty
  string failed in the opposite direction — a `FOO: ""` you had deliberately written read back
  `(not set)`, the answer reserved for a key that is not in the file at all. Both now read back what
  the file says: an explicit null is `null`, a terminal empty string is `""`, and `(not set)` again
  means only that the key is absent. ⚑ **Nothing about what is stored changed, and no key changed
  meaning.** The keyspace has always kept the three states apart — an explicit null asks for a
  binding, a variable or a mask to be *omitted*; an empty string is a real terminal value; neither is
  "unset" — so this is the read verbs finally saying which of the three they found. ⚑ The same three
  spellings now reach every `show` block that lists what a file STORES — a noun's own overrides, its
  nested settings-tier entries, its `pref:` requests, and the agent noun's `info` and `show` — each
  of which had the defect independently of `get` and of each other: one stored null printed `None`
  in `kanibako system show` and `null` in `kanibako box show`, because each place spelled the rule
  out by hand and only some had been corrected. They now all ask one renderer. ⚑ One block is
  deliberately unchanged: the merged-config listing at the top of `show --effective` prints
  kanibako's internal field names (`box_share_images = False`), not keys, and keeps Python's
  spelling; the dotted `box.share_images = false` three lines below it is the line that names a key.
  ⚑ Worth knowing if you parse the
  output: a `get` that used to print `None`, or to take the `(not set)` path, may now print `null`
  or `""` instead, and an absent key is the only thing left that reports `(not set)`. ⚑ Unchanged,
  deliberately: `reset` still declines to name a blank, so `Cleared … effective is now` reports
  that the cascade fell through rather than naming an empty string as the winner.

- **Box and workset names collided only when the case matched exactly.** Every collision check in
  the tree was an exact-match `in` or `.get`, so whether two names clashed depended on which side
  of the comparison had already been lowercased — and only the box-`create` path lowercases. A
  workset named `Foo` therefore walked past the cross-kind guard protecting a primary box named
  `foo`, got registered, and then lost every bare-name lookup to the box it should have been
  refused for; the standalone-box resolver had the mirror-image defect, folding the query it was
  handed and not the keys it searched. Names now compare **without regard to case** wherever they
  are compared — creation, registration, resolution, removal and the shadow warnings — through a
  single helper that hands back the spelling actually stored, so the matched key is the one the
  registry holds, and `box register` readopts a deregistered box under its stored spelling, whatever
  case is typed. ⚑ **Nothing about what is stored changed**: a name is written in the case it was
  typed, and the one place that still lowercases on entry (`box create`) is unchanged here.
  Two consequences worth stating. A name that was accepted before may now be refused —
  `workset create Foo` when `foo` is taken, `box register FOO` when `foo` is registered — and the
  refusal names the stored spelling so the clash is findable. And the reserved workset names are
  now reserved in every case: `Default` hits the same reservation `default` does, and so do
  `__primary__` and `__standalone__` — a named workset's channel token is its own name emitted
  verbatim as a directory, so on a case-insensitive filesystem a workset called `__primary__`
  would land inside the primary partition's own mailboxes. Reserving the case variants costs
  nothing and closes that; the tokens themselves are still emitted exactly, because a path is
  never case-folded.

- **`kanibako box show` did not list a box's own `common`, `caches` and `seeded` declarations.**
  The abstract categories are real, declared keys — the keyspace spec says a user sets them in YAML
  and `config show` lists them — but the plain view at the box noun could not see a category table
  at all. A `box.yaml` carrying nothing but a `caches:` declaration was answered `(no overrides)`,
  so the one view that reports what you wrote at this noun denied you had written anything. The
  plain view now lists them under their real keys (`box.caches./home/agent/.cache/uv = uv`), from
  the same key listing the workset and system nouns print, and nothing else in the file changed: the
  scalars and the `pref` requests still appear exactly once each, and a declaration written for a
  *containing* scope — a `workset:` table in a box's file, which kanibako drops with a warning — is
  not listed as an override, because it is not one. `bindings`, `masks`, `synced`, `env` and
  `secret_path` entries stored at a box are listed the same way (`box.env.FOO = bar`); `secret_path`
  rows show the path, never the secret.
  `kanibako system show` likewise lists a persona's table in the system settings file
  (`agent.claude.model = haiku`, a composite node spelled `navigator+codex`). Before, both were left
  out, and `reset --all` reported them as *"… unlisted entries"*; they are now counted among the
  overrides it reset.

- **`kanibako workset show --effective` never showed the binding a working set's `common`, `caches`
  and `seeded` declarations produce.** The keyspace spec asks `--effective` to show both the
  declaration and the binding it derives, so that a user can see *why* a mount exists; at this noun
  the derived half never appeared. A user who wrote `common: {~/shared/docs: [teamdocs]}` was shown
  `teamdocs` back, and nothing about the directory that is actually mounted or where it lives. The
  view now prints, under each declaration, the host source it derives and the guest destination it
  lands at, with `(mount)` or — for `seeded`, which derives a copy rather than a mount — `(copy)`. A
  declaration that a `masks` entry swallows is printed as the loss it is and names the mask that
  took the destination, instead of being reported as a live mount. What the block answers is what
  **this working set's** declarations derive among themselves; a working set names no box, so a
  box's own declarations are not part of the picture. A line under the heading says so: masks from
  the base or system settings file, an agent file or a box's own file are not applied there, and
  `kanibako box show <box> --effective` shows what a box receives.

- **`kanibako workset share list --effective` printed the wrong source for any share written
  against the working set's own root.** `@meta.workset.path` was missing from the resolve this
  listing builds, and an anchor with no referent renders as nothing — so a share sourced
  `@meta.workset.path/refdir` was listed as mounting `/refdir`, a path at the filesystem root that
  exists nowhere, at exit status 0 and with no warning. The same gap silently mis-rooted every
  `common` / `caches` / `seeded` declaration, which the spec roots at that anchor by definition.
  The anchor now resolves to the working set's root in both listings.

- **`kanibako workset show` was blind to the workset's own settings file.** A working set's
  `common`, `caches` and `seeded` declarations — the abstract categories a workset exists to carry —
  appeared in neither the plain view nor `--effective`, at the one noun that owns them, though the
  keyspace spec says they remain real, declared keys that `config show` lists. A user who
  hand-authored a `workset.yaml` and then asked to see it was told `(no overrides)`. The cause was
  which of two files the verb handed the display engine: `workset.yaml` was passed as the noun's
  *config* file rather than as its *settings* file, so the block that renders a noun's own settings
  never ran, and the cascade read the same file at the **box** tier and discarded it with an
  `upward-scope key 'workset'` warning printed over the output. Both views now list the
  declarations, and that spurious warning is gone.
- **A migration note told you to put your own instructions in a file kanibako overwrites.** The
  1.6.0 guide's "CLAUDE.md is now a plain template file" section directed you to fold your content
  into a template-layer agent instruction file. That file is the one the directive flattener writes
  at every box start, and the in-box supervisor then keeps it matching the directive tree for the
  life of the box — so anything you added there was overwritten, mid-session as well as at launch.
  The section now names where your content actually belongs and survives. It also named two files
  that no longer ship.

- **`kanibako setup` told a host with no agent plugin that it was ready to go.** Three of Step 2's
  branches could never run. The "no agent plugins installed" arm was gated on the discovered target
  set being *empty*, which it never is — `no_agent`, the built-in plain shell, is an entry point
  `kanibako-cli` declares for itself — and the same target, correctly reported as available, also
  counted as an agent that was *found*, so the closing banner printed *"You're ready to go! Run
  `kanibako` in any project directory."* on a machine where every launch refuses. Step 2 now counts
  agent plugins (targets that need a host binary) separately from the shell, so a host with none of
  them is told so, is given an install command, and is told at the end to install a plugin rather
  than that it is ready. The install command is **tailored to how kanibako itself was installed**
  (`pipx inject` / `uv tool install --with` / `pip install`): 1.7.2 printed that command from the
  launch, and with the launch now answering *run `kanibako setup`* at every installed count, `setup`
  is where the first-run user has to receive it. `setup --agent <unknown>` likewise stops
  hard-coding `pip install` in its "install the plugin" hint.

- **`README.md`'s "Common settings keys" table advertised six spellings the product refuses.** The front
  door went on teaching them through a public release: `box.agent` (retired to `pref.system.agent`, and a
  hard launch error), `group_auth` (now the two arms `box.auth.global_enabled` and
  `box.auth.workset_enabled`), a bare `enable_vault` (the key is `box.enable_vault`), `start_mode` and
  `autonomous` (both **deleted**, not renamed — the live axes are `continue_mode` and `access`), and a
  bare `env.*` (the env family is scoped, so the spelling is `<scope>.env.<VAR>`). A reader who copied any
  of them got a refusal. The individual retirements were already recorded here as they happened; what this
  fixes is the table that kept advertising the dead names afterward.

- **`box create --agent` with a blank value is now refused instead of silently ignored.** The create
  path asked two different questions about whether `--agent` had been given: the persona-store check
  tested the flag for truthiness, while the `pref.system.agent` persist tested it after stripping
  whitespace. An empty value was false to both, so `kanibako box create --agent ""` built the box
  without a word, steering whatever agent the settings cascade resolved rather than the one the
  caller's variable failed to supply. A value you type is now *given* whatever it contains, and the
  agent-ref grammar validates it: `--agent ""` and `--agent "  "` both stop at `Error: agent ref is
  empty` with exit status 1, before any box directory, journal entry or seed exists.
  `--agent "  claude  "` still works and is still stored as `claude` — the ref is stripped once,
  where it is validated, instead of by whichever consumer happened to strip it. A script passing
  `--agent "$VAR"` with an unset `VAR` now stops rather than creating a box for an agent nobody
  asked for.

- **`kanibako start --agent ""` no longer launches on whatever agent the settings cascade
  resolves.** The same blank value, on the launch path, where three places asked about it and
  answered differently: the agent arbiter fell through a blank explicit ref to the stored one, the
  selection seam let the settings files answer a question the command line had asked (a box
  carrying `pref.system.agent: null` had the files answer for the typed flag), and the launch's
  box-independent read folded the typed flag into the stored default. So a blank flag *refused* at
  a box that happened to be running — the reattach check reaches the ref grammar — and *launched*
  at the same box once it was stopped. Whether a container is up is not a fact about the ref you
  typed: both now stop at `Error: agent ref is empty`, before the box is touched. A value present
  at the selection key is a value wherever it came from, so a settings file carrying
  `system.agent: ""` is refused by that same message rather than quietly falling through to a
  default. *Unset* is still spelled by leaving the key out; for what `pref.system.agent: null` now
  means, see the agent-selection entry under **Changed**.

- **A box that is not running is no longer refused with "A box is already running for this
  project".** When a box's PID 1 dies without the CLI surviving to clean up — a crash, a closed
  terminal, a reboot — its container is left behind in the `Exited` state, still holding the box's
  name. `kanibako list` reported that box as `stopped` and `kanibako ps` omitted it entirely —
  both correctly — but the launch guard asked a different question: it checked only whether
  a container *existed*, in any state, and then announced that one was *running*. Every cure
  that message named was wrong there — there is nothing to reattach to, and `--restart` then did
  nothing for a box that was already down — so
  `kanibako shell` stayed locked out until you happened to run `kanibako stop`, which removes an
  exited container as a side effect. The guard now reads liveness as well as existence. A live box
  gets the same refusal and the same three cures as before; an exited container gets a message that
  says the box is not running and points at `kanibako stop <box>`, the command that clears it. The
  refusal itself is unchanged in both cases — the name is taken either way, and a launch under it
  would otherwise fail deeper, out of `podman run`, as a name clash.

- **`kanibako stop` no longer reports that it stopped a box that was not running.** `podman stop`
  exits 0 on a container that has already exited — there is nothing to stop, and it says so by
  succeeding — and that exit status was being read as *"it was running and now it isn't"*. So a
  user who had just been told their box was not running, and sent to `kanibako stop` to clear the
  container still holding its name, read `Stopped kanibako-<box>` one command later. `stop` now
  reads liveness before it acts: a box that really was running still reports
  `Stopped <container>`, and a container that was already down reports
  `Removed stopped container: <container>` — the removal this path was already performing and
  never announcing. What the command *does* is unchanged: the container is removed either way, and
  removing it is what unblocks the next launch.

- **The pseudo-agent names `default` and `shell` are now refused to an agent, a persona and a
  harness.** Both belong to the keyspace: `default` is the all-agents fallback tier
  (`agent.default.*`) and `shell` is the plain-shell box, and each owns an `agent.<name>.*` cascade
  slot in the keyspace. The reservation was documented and enforced nowhere —
  target discovery keyed straight off a plugin's entry-point name with no name validation at all,
  so a third-party plugin could register `default` or `shell` and quietly take over a tier the
  settings system reads for every agent; `mypersona+shell` and `mypersona+default` parsed as
  ordinary refs. A plugin claiming one of the two is now **skipped with a warning on stderr**,
  which costs that one plugin its registration and leaves the rest of the CLI working. A ref that
  would CLAIM one — `default` anywhere, or either name inside a `persona+harness` ref — is refused
  at rc 1, while `--agent shell` selects the plain-shell box, the pseudo-agent that owns the name.
  The rule is a whole-name match that folds for comparison: `Shell` is treated like `shell`, while
  `shellx` and `defaults` are ordinary agent names and are unaffected, as is the `agent.default.*`
  key tier itself. Nothing
  kanibako ships uses either name. See `MIGRATION.md` § *`default` and `shell` are reserved
  names a plugin may not take*.

- **Credential writebacks now serialize on the directory they write into, instead of on a lock file
  under `$XDG_STATE_HOME`.** Two writebacks must not interleave — a `kanibako stop`, a foreground
  reattach and the per-box writeback daemon can all fire at once, onto the same credential files.
  What kept them apart was a sentinel file at `$XDG_STATE_HOME/kanibako/creds-writeback.lock`, and
  `XDG_STATE_HOME` is an environment variable: two kanibako processes that disagreed about it took
  two different lock files and excluded each other from nothing, so one writeback could land on top
  of another and put back a credential the other had just refreshed. The lock is now held on the
  destination directory itself — your home directory for the global credential tier, the workset
  auth directory for the workset tier — so the writers it excludes are exactly the writers that
  share a destination, and that no longer depends on the environment. A workset-tier writeback also
  stops waiting on stores it never shared a destination with. This lock no longer creates a file; a
  leftover `creds-writeback.lock` in your state directory is inert and can be deleted.

- **Creating or starting a box could race a credential writeback on a shared credential store.** In
  a workset whose agent credentials are shared and synced with host home
  (`workset.auth.global_sync`), creating or starting a box, or running `kanibako agent reauth`,
  first refreshes the workset's credential store from host home. That refresh took no lock. It could
  interleave with another box's writeback into the workset store (`kanibako stop`, detach, session
  exit, or the background credential watcher), or read a host-home credential file while a global
  writeback was rewriting it. Either way the workset store could end up with a half-written
  credential file, or a just-rotated token replaced by an older copy, and boxes in that workset
  would then fail authentication until someone logged in again. The refresh now takes the
  writeback's lock, over both the workset store and host home, so it waits for any writeback in
  progress on either. The box's own copy from its credential store (host home for the global tier,
  the workset store for the workset tier) took no lock either, so any box sharing credentials could
  copy in a half-written credential file. The copy keeps the store file's timestamp, so later starts
  skipped refreshing that file until the store changed again, and when that box's session ended the
  damaged copy could be written back into the shared store. That copy now waits on the same lock.
  The refresh has run unlocked since `workset.auth.global_sync` arrived in 1.7.0.

- **The seeded `check-comms.sh` hook never reported a broadcast, and an error inside your mailbox
  could stop it reporting mail.** Two defects, both shipped in `1.8.0rc2`. It watched
  `chat/broadcast.log`, a filename retired in 1.6.0 when broadcasts moved to `chat/broadcast.md`, so
  the alert branch was unreachable in every box since the hook was added — the rename simply missed
  it. Separately, the script runs under `set -euo pipefail` and captured `find` into a variable with
  stderr discarded, which hides the message but not the exit status: one unreadable directory under
  the mailbox aborted the whole hook with an **empty** stderr, so the harness surfaced a bare failure
  on every tool call and no mail was reported for as long as that condition lasted. The hook now
  separates `find`'s status from its output, keeps and reports whatever it could read, and says
  plainly that the scan was incomplete rather than implying there is no mail. A failure anywhere else
  degrades to one explanatory message and a clean exit instead of silence.
  ⚠️ **Upgrading does not replace an existing copy** — the file lives in a store directory the
  installer treats as yours and writes create-if-absent. See
  `MIGRATION.md` § *A store set up by `1.8.0rc2` has a broken comms hook, and upgrading does not
  replace it* for the host-side fix, which is needed if your store was created or set up under `rc2`
  — including if you never ran `kanibako setup`, since the first command on a fresh install lays the
  templates down for you.

- **The canon templates' `__IMPORTSECTION__` and `__LINKSECTION__` calls are now resolved instead of
  being copied into the assembled file verbatim.** The shipped canon documents have called these since
  the tome layout landed, but the importer only ever understood two forms — a bare `@path` and
  `[text](@path)` — so neither call matched anything and both were emitted as literal text. Nothing
  reported an error, because from the importer's point of view a line it does not recognize is just a
  line: the assembled canon came out a few lines long, and an agent starting in a box got almost none
  of its instructions and no indication that anything was missing. The two calls, and the
  `__IMPORT__` / `__LINK__` forms they wrap, now import or link their target, give each one a section
  number under the document that imported it, and rewrite its heading to match — so a chapter added to
  a tome appears in the assembled canon with a number, and one whose file is missing is recorded as
  absent in the build receipt rather than passed over in silence.

- **The charter's box chapter is now spelled so that it resolves.** `ROM_CONTENTS.md` named its
  fourth chapter `@box/ROM_BOX.md`, carrying a leading `@` that its three siblings do not, so the
  import looked for a directory literally named `@box` — a path that has never existed. The chapter
  could not have appeared in the assembled canon whatever it held, and the build receipt recorded
  the misspelled path as absent rather than watching the real one. The shipped file holds only
  comments today, so the assembled text does not change; what changes is that anything written into
  that chapter now appears in it, numbered, under the charter's contents.

- **One legal `set` no longer bricks the CLI — and `system set system.state=<path>` now refuses
  a path kanibako cannot use.** Path resolution used to create four directories as a side effect
  (the config file's parent, `config.data`, `system.state`, `system.cache`), so a single
  stored-but-unusable value — a path that does not exist, one you cannot write to, or a file
  where a directory belongs — killed every subsequent command with a raw `PermissionError` or
  `FileExistsError` traceback, including the `system reset` that would have un-stored it; the
  only cure was hand-editing the settings file. The resolve now resolves only — every store
  already materializes at its own point of use — so an already-stored bad value stays
  recoverable by the CLI (`get`, `show` and `reset` all run), and the config verbs
  (`system set/get/show/reset`) no longer resolve Layer 2 at all: they read the Layer-1
  `config.*` foundation they actually need. `system set system.state` additionally refuses a
  path that does not exist and one you cannot write to, naming the reason. Box creation is
  exempt — a box being created legitimately names paths that do not exist yet — and the refusal
  is scoped to `system.state`: host source paths keep their warn-and-proceed behavior.
  ⚑ **Nothing to do on upgrade unless a settings file already holds a bad value:** it now reads
  back, and `system reset <key>` clears it. If you set `system.state` to a directory you have
  not created yet, create it first — the set door now asks for an existing, writable directory.

- **A credential in a persona endpoint's userinfo no longer reaches the terminal.** The endpoint
  is user-configured and was printed raw, so `https://<token>@host/...` appeared intact in refusal
  evidence, probe warnings, pre-flight errors, the error that refuses a malformed endpoint, and the
  `endpoint` row of `box show --effective`. Each of these now prints the endpoint
  userinfo-scrubbed through the one helper (`https://<redacted>@host/...`): host, path and
  provenance stay legible, the credential does not. The redacted span runs to the LAST `@` in the
  endpoint, so a credential carrying `/`, `?` or `#` goes whole; the accepted cost is
  over-redaction, since a legitimate `@` in a path or query is not told from a credential
  (`https://host/v1?a=b@x` prints as `https://<redacted>@x`). Only the printed text changes; the
  endpoint is checked and delivered as written. A malformed endpoint is scrubbed too, since the
  error refusing it is where it gets printed; where a missing `//` leaves a scheme
  indistinguishable from a username (`https:tok@host` reads like `user:pw@host`), both are
  redacted from the printed endpoint, and the error still names the `https://<host>` form it
  expected. ⚑ Scrubbed is not proven clean — the evidence block inherits the provider text's
  documented residue, and `get`, `show` (`system show` and `agent show`) and the `set`
  confirmation still print a settings-file endpoint as stored — so it is still not safe to paste.

- **A persona's endpoint, model and env values are used exactly as the harness config writes them,
  and its token path exactly as `.secret_path` resolves.** They were read as settings expressions, so an `@` began a reference: in
  `https://user:key@host/v1`, `@host` named no key and became empty, which delivered
  `ANTHROPIC_BASE_URL=https://user:key/v1` to the box and printed the credential, since no `@` was
  left to mark it. A `$`, `~` or `\` in a persona value was likewise expanded or refused as a
  variable. Persona values are now literal text. The `.secret_path` pointer is unchanged: a `$VAR`
  or `~` in it is still expanded and a relative path is still anchored to the persona directory; the
  resulting path is then used as written. A settings-file value other than the endpoint is
  unchanged: it is still an expression, and a literal `@` in it is still written `\@`.

- **A settings-file endpoint is used exactly as written, and `set` stores it exactly as typed.**
  `agent.default.endpoint` and every `agent.<node>.endpoint` were read as settings expressions, so
  `set` refused `https://user:key@host/v1` as a dangling `@host` reference, and the same text written
  by hand lost `@host`, delivering `https://user:key/v1` and printing the credential. A `$` or `~`
  was expanded and a `\` dropped. The endpoint is now text in every settings file and at `set`
  (`system set endpoint=…`, `system set agent.<node>.endpoint=…`, `agent set <node> endpoint=…`,
  `box set pref.agent.<node>.endpoint=…`),
  and is never refused for the characters it contains. ⚑ A `\` you wrote to escape a character in
  an endpoint is now part of it: remove it (MIGRATION.md, *An endpoint is text: remove a `\` you
  wrote to escape a character in it*).

- **`kanibako upgrade` could not find its own repository in a git worktree.** It looked for a
  `.git` directory, but in a worktree `.git` is a file (`gitdir: …`), so `upgrade` failed with
  "Could not find kanibako git repository." and `kanibako system` reported the install as `pip`.
  Both now recognize a worktree checkout.

- **`kanibako ps` never showed a running standalone box, and `kanibako list` showed it as
  `stopped` while it ran.** The listing looked for a container named after the box, but
  `kanibako start` names a standalone box's container after the path of its root directory, so
  the lookup could never match. `ps` and `list` now use the container name `start` gives each
  mode; primary and named boxes are looked up exactly as before.

- **`kanibako stop` now says when it skips credential writeback because the box's settings are
  refused.** Before stopping a running box, `stop` writes the box's session credentials back to
  the host. If a settings file was changed after the box started and now fails to resolve — for
  example, it is no longer valid YAML, it carries an undeclared key, or an agent's `agent.yaml` has
  a stray key at its top level — the writeback was skipped with no message, and credentials refreshed inside
  the box never reached the host. (1.7.2 was silent the same way: `stop` ignored every writeback
  failure.) `stop` now prints a warning to stderr, followed by the refusal itself, which names the
  file. The box is still stopped. Any other writeback failure is still silent.

- **The background credential watcher now writes its warnings and errors to a log file.** A box
  started in the background (`kanibako start --detach`, or the warm-up `kanibako code` runs) with
  shared credentials gets a host-side watcher that writes the box's refreshed credentials back to
  the host. The watcher has no terminal, and everything it printed was discarded — including the
  warning that the credential writeback was skipped because a settings file no longer resolves, so
  refreshed credentials silently stopped reaching the host. (1.7.2 discarded the same output.) Its
  warnings and errors are now appended, each with a timestamp, to `<box>.creds-watcher.log` beside
  the box's helper log in the workset's `logs/` directory (`workset.logs`; for a standalone box,
  `box_data/`). A message that repeats unchanged, such as a writeback that fails on every retry, is
  written once. Three commands delete a box's log files (its helper log and this one), by name, from
  wherever `workset.logs` points: `kanibako box purge` (with or without `--all`),
  `kanibako box rm --purge` (on an active or a deregistered box), and
  `kanibako workset disconnect --remove-files`. Three cases used to leave a log behind:
  `workset disconnect --remove-files` never deleted a named box's helper log; `box rm --purge` on a
  standalone box kept its helper log when `workset.logs` pointed outside `box_data/`; and
  `box rm --purge` on a deregistered box typed in a different case (`FOO` for `foo`) missed its log.
  Moving a box (`kanibako box move`) keeps both files.

- **A reference to one of the credential-sharing keys now resolves when a box is created or
  started.** The keys are `workset.auth.path`, `meta.box.auth.workset_path`,
  `workset.auth.share_allowed`, `workset.auth.global_sync`, `box.auth.global_enabled`,
  `box.auth.workset_enabled`, `system.auth.share_allowed` and `meta.box.agent.auth.share_support`.
  Credential sharing itself read them correctly, but the settings a box is created and launched
  from did not have them, so a value that
  referred to one resolved against nothing: `box.env.AUTHDIR: "@meta.box.auth.workset_path"`
  started the box without `AUTHDIR`, and a reference inside a longer path lost its root, so a
  binding sourced at `@workset.auth.path/notes` mounted the host's `/notes`, and a `seeded` entry
  sourced there copied the host's `/notes` when the box was created. None of these gave a message.
  Such a reference now resolves to the same value credential sharing uses — here
  `<working set>/auth/<agent>` for a primary or named box. A standalone box has no working-set
  credential store, so `workset.auth.path` and `meta.box.auth.workset_path` are `null` there, and
  so is any value that refers to one, alone or inside a longer path: the `AUTHDIR` example still
  sets nothing, a binding or `seeded` entry sourced at `@workset.auth.path/notes` is left out, and
  a `secret_path` sourced there is left out with a warning (see *A setting set to `null` inside a
  path no longer turns the path into one under the host's root*).

- **`set --null` at a path key the launch refuses a null at is now refused at the door and writes
  nothing.** In 1.8.0-rc2 `kanibako system set --null system.canon` answered
  `Set system.canon=null` and wrote the value, and every later command refused the file it had
  just written. Any `system.*` path key, and `workset.boxes` at any scope, is now refused before
  the write, and the refusal carries the same reason the launch gives; it names no file, because
  the `set` door wrote none. A `null` with a meaning (`system.agent`, `workset.logs`,
  `workset.workspaces`, `<scope>.env.<VAR>`) is still accepted, and so is every value that is not
  a null. See *A `workset.boxes` of `null` is refused* and *`set --null` at a path key is refused
  at the door* in [MIGRATION.md](MIGRATION.md).

- **A crafted executable name in an `image-baseline.yaml` overlay can no longer run commands
  during a baseline probe.** `kanibako baseline verify` put each name into its `sh -lc` probe
  unquoted, and `rig diagnose` and the launch-time baseline check wrapped it in double quotes, so
  a name carrying `;` or `"` ran the rest as shell commands inside the probe container. Each name
  is now passed as one quoted shell word. The probe still runs a login shell, so a tool on a login
  `PATH` is still found.

- **Re-seeding a box replaces kanibako's own older hook commands instead of keeping both.**
  Kanibako's claude hooks are matched by their exact command text, so a command that changed used
  to leave its previous spelling in the box's settings.json beside the new one, and both ran.
  Removal is exact-match and scoped to the job's own event, so a user's own hook and a
  hand-edited variant of ours are both left alone. The codex side is unchanged — its hooks
  live in a managed region that is rebuilt whole on every delivery.

- **The refusal over a box home that no registration claims no longer tells you to
  `rm -rf <box dir>`.** The registry is a rebuildable index, so an unclaimed home may be a complete
  box whose registration was lost; the refusal stands, names the directory, and prints only verbs
  that run on that state. It does not cover a home you have confirmed is leftover — that is still
  yours to remove by hand, and the message will not suggest it.

- **`create` on a path carrying a pending create entry refuses and names the box, the workspace, and
  when the attempt started; `create --recover` completes it.** This covers primary, standalone, and
  named boxes. The entry is written before the create's first write to the box, and it records what
  the create was told that sets box state: `--private`, `-i`/`--image`, `--agent`, `--no-vault`, a
  standalone root's `.gitignore` entry, and a standalone create's `--register` with its `--name`. A
  create killed at any point after that is finished by `--recover` with exactly those settings, so a
  killed `create --private` recovers with credential forwarding off; `--recover` refuses those flags
  of its own. A create that fails or is refused before it has written that state removes what it
  made — only paths that did not exist when it started, under the name it was creating (`--name`
  included) — and then its entry, so a rerun starts clean. In a standalone root, a `workset.yaml` or
  `.gitignore` you already had is put back byte for byte unless it changed after the create wrote
  it; then it is left as found and the create prints a note naming the file. The shared
  `vault/.gitignore` stays while anything else is under `vault/`. A box in a named working set is
  undone the same way, its membership record included. Two primary creates of same-named workspaces
  never share a box: the second takes the next free name, whether the first is still running or has
  just finished, and refuses if both gave the same `--name`. A second create of a workspace whose
  create is still running refuses. Concurrent commands no longer lose each other's registry rows. A
  home no entry or registration claims (one an earlier version left behind) is refused by the bare
  primary create instead of silently minting `<name>2`. A home that a deregistered entry still
  claims is not an orphan: the create mints the next free name beside it, as before. See *`create`
  refuses an interrupted create; finish it with `--recover`* in [MIGRATION.md](MIGRATION.md).

- **`kanibako workset connect` refuses a source that is not an existing directory.** In 1.8.0-rc2,
  `workset connect <ws> <dir>` registered any path you gave it. A directory that did not exist, a
  regular file, and a dangling symlink each answered `Added project '<name>'`, wrote
  `<ws>/workspaces/<name>`, and recorded the path as the box's workspace, so `workset info` listed a
  project no box could ever run on. A source that is not an existing directory is now refused —
  *`Cannot connect '<path>': no such directory.`*, or *`it is not a directory.`* for a file or a
  dangling symlink — and nothing is written. `--force` does not bypass it: `--force` absorbs a
  standalone box, and nothing else. Connecting an existing `workspaces/<name>` directory, or the current
  directory, is unchanged; for other sources inside the working set, see the bullet below. See
  *`workset connect` refuses a source that is not an existing directory* in [MIGRATION.md](MIGRATION.md).

- **`workset connect` no longer creates a project.** Connecting a directory inside the working set
  root or its workspaces directory — the root itself, a directory beside `workspaces/`, a
  subdirectory of a member, a leaf asked for under a different name, or a `workspaces/<name>` path
  with no directory there — returned exit 0 and added a new, empty project at
  `workspaces/<basename>`, so a mistyped path read as a successful connect and the working set
  gained a member holding none of the source's files. `connect` now registers and creates nothing:
  an existing `workspaces/<name>` directory is still adopted with its files intact, a directory
  outside the working set still connects as before, and every other in-tree source exits 1, says
  it is inside the working set root or its workspaces directory, that the directory name and
  `--name` differ, or that there is no directory there, and names the `workspaces/<name>` directory
  it would take. The refusal follows the repointed `workset.workspaces` key as well as the root,
  `--force` does not bypass it, and `kanibako create` — including a named member created in a
  working set's path space — and `kanibako box duplicate --to named` still create the workspace
  they record. The change is confined to the connect door, so `box extract`, `box move` and `box
  convert` are unaffected by construction. A directory that is already a box's workspace is
  refused too, so one workspace never holds two boxes: a primary box's workspace, in or out of the
  working set, which in 1.8.0-rc2 connected and left the primary box registered beside the new
  member, and an in-tree leaf that another working set connects or that holds a standalone box,
  which were already refused outside the tree. `--force` bypasses only the standalone case. See
  *`workset connect` no longer creates a project* in [MIGRATION.md](MIGRATION.md).

- **`workset.boxes` is refused at `set` at a value the launch refuses.** In v1.8.0-rc2,
  `workset set <ws> workset.boxes=` answered `Set workset.boxes=` and wrote `''`. A value ending in
  `/` was written the same way. The launch's box-root check refuses both. `set` now exits 1 and
  writes nothing, at every scope that may write the key, and gives the launch's own reason. The
  launch and the set door now read one test. See *`workset.boxes` is refused at the door at a value
  the launch refuses* in [MIGRATION.md](MIGRATION.md).

- **A key of a contained scope is accepted at `set` when its value references its own scope or a
  containing one.** `kanibako system set workset.canon=@workset.channelroot/x` was refused as
  `dangling @-reference '@workset.channelroot' (no such config key in the keyspace)`, even though
  the key is declared and every launch resolves it. It now exits 0 and is stored as an overridable
  default. The same holds for `@meta.box.path` and `@meta.workset.path`, judged by the scope they
  name: `kanibako workset set ws1 box.canon=@meta.box.path/c2`, the shape of `box.canon`'s own
  default, is now accepted. Which keys a reference may name is decided by the resolution order; see
  the entry *A `set` now judges every `@`-reference by the resolution order*.

- **`system set` refuses a system path value whose `@`-reference the system path tier cannot
  resolve.** `system set system.template=@box.image/x` (or `@system.agent/x`) was accepted, and
  every later command that reads the path tier then failed `Unknown @-reference`. The system path
  keys resolve only against `@config.*` keys and the other system path keys. Any other reference is
  now refused at `set`, which names it and writes nothing. See *A system path value referencing
  outside its tier is refused at `set`* in [MIGRATION.md](MIGRATION.md).

- **A `set` now judges every `@`-reference by the resolution order.** A key may reference only keys
  of its own set or of a set resolved before it (system-design "Ordering rule"). `system set
  workset.auth.path=@box.image` and `workset set ws workset.registry=/z/@{box.image}` used to be
  stored; the second then broke every later command on that workset. Both are now refused, naming
  the key, the ref and both sets. `system set agent.<agent>.<key>=@meta.workset.path/x` is now
  accepted, because `meta.workset` resolves before `agent`. At the workset door, a workset directory
  key (`boxes`, `registry`, `workspaces`, `logs`, `canon`, `template`, `channelroot`, `vault_ro`,
  `vault_rw`, `channels.*`) is held to what its reader can resolve: an absolute path, `~`, `$XDG_*`,
  or `@meta.workset.path`. A value such as `@workset.channelroot/chat` or `/x/$AGENT/c` used to be
  stored and then broke that working set's later commands. A dangling reference to a declared key
  (other than an `agent.<persona>.*` key) now says it is declared but outside this command's
  cascade, instead of "no such config key in the keyspace". See *A `set` whose reference names a
  later key set is refused* in [MIGRATION.md](MIGRATION.md).

- **Vault data kanibako keeps is now always named, including a plain file.** A loose file left
  directly in a standalone box's `vault/` is retained exactly as an unclaimed directory is, but
  `box rm --purge`, `kanibako box purge` and a standalone `box move`/`box convert` printed only
  the retained *directories*, so the file stayed on disk and nothing said so. All three now print
  every retained entry, files included, and they share one text:
  `Note: left the vault at <path> in place — it is <why> and is yours to remove.` The two callers
  that printed `Kept vault: <path>` on stdout now print that Note on stderr, where the other
  retained-vault Note already went. A **named** box's `workset.vault_ro`/`vault_rw` set to `null`
  *after* data was stored under it is also named now, on every `box move` and `box convert` that
  relocates the box: the arm named no directory, so neither the store's removal nor any report
  reached the data it left at the key's default location, and the relocation returned success
  over it in silence. A **primary** box's own nulled arm is not covered — its per-box leaf is
  still left unnamed.

- **A relocation no longer deletes the data of a vault the box has switched off.** A box with
  `box.enable_vault: false` carries no vault, so `box move`, `box convert` and `box remap` made no
  vault at the destination and then deleted the source's vault directories, data included, at rc
  0. Each now refuses before it writes anything while that vault still holds data:
  `Refusing: box.enable_vault is false for '<box>', but its vault still holds data at <path>.`,
  naming every such directory and `--force`. With `--force` the data stays where it is and the
  Note names it: `Note: left the vault at <path> in place — box.enable_vault is false, so nothing
  received its contents.` A disabled vault that is empty, and a relocation that keeps the box's
  own vault in place, proceed as before. See *A relocation refuses to leave a disabled vault's
  data behind* in [MIGRATION.md](MIGRATION.md).

- MIGRATION.md cites its own sections by heading text and guide, not by line number. The
  line-number pointers in the 1.6.0 guide had drifted into the wrong sections as the file grew;
  three also named the wrong section and now name the right one (*Anything in `kanibako.cfg`
  that is not a declared `config.*` key stops the command* for the `config.*` spellings, and the
  `system.settings` row of the 1.6.0 guide's *Key renames / new / deleted* for `@system.global`).

- The binary-transform and flattened-directives sections moved from the 1.6.0 guide into the
  v1.8.0 guide's per-area sequence, where they belong; their text is unchanged apart from one
  dead anchor in the cure table.

- A non-string value at a path key (`system.canon: 8080`, `system.secret_path.T: 8080`, a list,
  or a map) is refused by name at every door that reads a settings file, saying which key holds
  what and to give one quoted path. `env.<VAR>` still takes any scalar, so `env.PORT: 8080`
  builds; `secret_path.<VAR>` is judged as the path key it is.

- A list or map at `system.channels.common` or `workset.channels.common` (the channel type-root,
  one path) gets the path-key refusal naming the key, instead of the bind parser's "must have 2
  or 3 elements"; through `pref.` it gets the "not requestable" refusal like any other
  non-requestable key. `system.common` / `workset.common` bind maps are unchanged.

- **A refusal for the any-agent tier told you to edit a file that does not exist.** Setting a bind,
  cache, seed, sync or common entry on `agent.default` — the tier that configures *every* agent — is
  correctly refused, because those tables are authored in YAML rather than from the command line. But
  the refusal prescribed the cure for a *real* agent: *"Edit the `self.bindings.ro` table of that
  agent's own settings file (`agents/default/agent.yaml`)"*, and on the two `bindings` arms it added
  *"Reading it back with `kanibako agent get default bindings.ro.x` still works."* Neither is true.
  `default` is a reserved tier, not an agent: `agents/default/agent.yaml` does not exist and must not,
  so the file named could not be opened, and the read prescribed alongside it exits 1 with *"agent
  'default' not found"*. A user following the message exactly had nowhere to go. The refusal now names
  where the tier actually lives — the `agent: default:` table of the system settings file — and offers
  the read that actually works, `kanibako system get agent.default.<category>`, which returns the whole
  destination-keyed map. It deliberately does not offer the per-entry read the real-agent message
  offers, because at this tier that one answers *"(not set)"* over a value that is genuinely there.
  The equivalent refusal for a whole category (`agent.default.caches`) already said the right thing;
  the two messages now take that sentence from one place instead of each spelling it.

- **`agent.<agent>.env.` with no variable name was accepted, and stored an empty key.** `kanibako
  system set agent.claude.env.=x` answered *"Set agent.claude.env.=x"* and wrote an entry with an empty
  name into the agent's settings file; `agent.claude.env.foo-bar` and `agent.claude.env.1FOO` were
  stored the same way. None of them is a variable name kanibako can export, and none is a key the
  keyspace declares — the keyspace had in fact already computed a precise refusal for all three, but
  the command that writes agent settings never consulted it, checking only that the key *said* `env`
  somewhere. The three other doors that accept a variable name — the `system`/`workset`/`box` env keys,
  the `secret_path` pointers, and the keyspace's own validator — all checked the name's shape; this one
  did not. It does now, and the write is refused with nothing stored. Reserved names (`keys`, `__x__`)
  were already refused and still are, with their own message. The refusal for the any-agent tier
  (`agent.default.env.` and friends) is now the generic *"unknown config key"* rather than the
  tier-specific message it used to print — a small loss of precision, and a deliberate one: that
  message prescribed authoring the entry by hand into the system settings file, so a user who followed
  it produced exactly the malformed entry described here. The tier-specific message is unchanged for a
  well-formed variable, where its advice is sound. **If an earlier version wrote such an entry into an
  agent file, it is still there, and the box will not start until it is removed** — this fixes the
  door, not the file. Kanibako refuses to resolve settings that are not keys, so `kanibako start`
  stops with *"the settings resolved for this box carry N entries that are not settings keys (spec §0
  — the keyspace is CLOSED)"*, naming `agent.<agent>.env.` (with the trailing dot — the empty name is
  what makes it read oddly) and the file that carries it. `kanibako box reset` cannot remove it,
  because it is not a key; `kanibako box show --effective` refuses through the same seam. Delete the
  entry from the `env:` table of the agent's settings file by hand and the box starts again.
  `kanibako agent info <agent>` still lists the file's variables, which is the quickest way to see
  which one is malformed.

- **A hook that printed to the model was silenced by the layer above it.** Kanibako ships a hook
  cascade — the bible layer chains to the handbook layer, which chains to a box's own notebook layer
  — and `edited.sh` was the only one of the eight hooks in either layer that redirected its child's
  output at all; the other seven forward cleanly. A `PostToolUse` hook speaks to the model through
  stdout, so a hook whose child's output *is* the interface cannot be treated like one whose child
  only logs. Both layers had to move together: unsuppressing the inner one changes nothing while the
  outer one still sends both streams to `/dev/null`, and the outer redirect wins. Nothing that
  worked before stops — mail and broadcast notification never traveled this cascade, because
  `check-comms.sh` is wired directly into `settings.json` and prints its own message. A box with no
  notebook hook is unaffected: the template ships nothing at that endpoint, so the cascade's
  existence check is simply false and nothing runs.

- **A recovery re-run of `create` carrying a different `--agent` seeded the box for one agent and
  configured it for another.** `--agent` persists `pref.system.agent` only on a fresh create, so a
  re-run that completes an interrupted create cannot change what the box is configured for — but the
  home seed sat outside that guard and took the new flag anyway. The box came out seeded for the agent
  named on the re-run while its settings still named the one the first attempt persisted, and there was
  no way back: a home is seeded once, at create, and the bind owns it afterward. A recovery re-run now
  steers everything — the persona pre-flight, the persist and the seed — from the one agent the box
  already has.

- **A new claude box's VS Code panel loaded a model named `default`, and every message failed.** The
  seeded `~/.claude/settings.json` carried `"model": "default"`, pasted in wholesale with a working
  box's real settings. `default` is not one of Claude Code's model aliases, so it went to the
  endpoint verbatim, no such model existed, and the panel answered every prompt with *"There's an
  issue with the selected model (default). It may not exist or you may not have access to it."* A
  fresh box was unusable from its first screen. The seed no longer names a model at all: a static
  template value cannot track the model kanibako resolves through `agent.<node>.model`, and with the
  key absent Claude Code picks, in the panel, the default the account actually has. (Only the panel
  broke, because kanibako always passed the CLI a resolved `--model`, which overrode the settings
  value. **kanibako no longer imposes a model** — see *Changed* — so on a box that already carries
  the bad line, the CLI session now fails the same way. The two cures below fix both.) The seeded
  `effortLevel` moved from `xhigh` to `high` in the same pass. **This
  repairs boxes created from now on, and only those.** A box home is seeded once, at create, and the
  home bind owns the file afterwards, so upgrading rewrites nothing — a box you already have keeps
  the bad line. Cure it from inside the box: `/model <name>` in the panel fixes the current session,
  and deleting the `"model"` line from `~/.claude/settings.json` fixes it for good. Only boxes
  created by `v1.8.0-rc2`, or by a dev build cut after 2026-08-17, carry it; `v1.8.0-rc1` and 1.7.2
  seeded no model.

- **PID 1 now writes its decisions to `podman logs`.** The box supervisor logged every consequential
  thing it does — self-heal restart attempts, panel-watch entry, teardown, agent-marker reaps — and
  emitted none of it: nothing configured the `kanibako` logger inside the box, so Python discarded
  everything below WARNING and `podman logs <box>` was empty on a box that had just self-healed or
  forked a second agent. The supervisor now configures logging itself, before it parses its own
  arguments. Marker reaps in particular say *which* pid was reaped and *why* — a dead process, or a
  live one whose command line did not match the agent launch grammar, with the grammar test that
  failed — so a box that stops seeing a running agent leaves a readable trail.

- **`kanibako create --help` told you your `--agent` choice was thrown away; it was being saved.**
  One help string served all five commands that take the blanket `--agent`, and it read *"for this
  invocation (ephemeral; top of the resolution cascade, not persisted)"* — true for `start`, `box
  start` and `agent reauth`, false for `create` and `box create`, which write the choice into the
  new box's own `pref.system.agent` so a later bare `kanibako start` runs that agent. The two
  spellings of `create` now say they save it (and how to change it afterwards); the other three say
  the choice lasts one run. The refusal you get for `--agent` on an unrelated command no longer
  repeats the "for this invocation" claim either.

- **A persona whose model was a tier alias could not be launched at all, and the error blamed a
  token that was perfectly valid.** Claude Code accepts `sonnet`, `opus`, `haiku` and `fable` as
  aliases and resolves each through an environment variable — `ANTHROPIC_DEFAULT_SONNET_MODEL` and
  its siblings — before it puts anything on the wire. Kanibako's pre-launch probe did not: it sent
  the alias itself. An endpoint that serves only its own catalog answered `403 team not allowed to
  access model`, kanibako read the 403 as an auth reject, and the launch was refused with a message
  telling you to fix the token. The box, had it been allowed to start, would have sent the resolved
  model and worked. The probe now resolves the alias through the persona store entry's own
  environment block first, so a mapping written there puts the same question to the endpoint that
  the box will ask. **It resolves only a mapping you wrote, and never invents one:** a model
  with no such variable is sent exactly as configured, and a persona that names no model is still
  probed with the field omitted. **The fix has a limit, and it is worth knowing before you configure
  around it:** the probe reads the persona-grata **store entry's** environment block. A tier-alias
  mapping written with `kanibako agent set <agent> env.<VAR>=…`, or at the workset or box scope, or
  on a persona configured entirely through the keyspace with no store entry, is still not visible to
  the probe — those launches can still be refused on the endpoint's 403. The box itself receives the
  variable normally; it is only the pre-launch check that does not see it.

- **A refused persona probe told you to fix the token, when a 401 or 403 never says which input was
  at fault.** The message asserted `the endpoint rejected the token` and pointed at the persona's
  `.secret_path` — the one thing a refusal does *not* identify. It now names the refusal and hands
  you the evidence instead: the HTTP status, the endpoint, the model actually sent (or `(omitted)`),
  the token path, where the endpoint and model were read from, and the provider's own error text,
  followed by a plain statement that the status does not say which input was at fault. **What you
  will see** on a refused launch:

  ```
  Error: persona 'navigator+claude' cannot be loaded — the endpoint refused the probe with HTTP 403.
    endpoint  https://api.example.edu
    model     sonnet
    token     ~/tokens/navigator
    The endpoint and model above came from the settings cascade (the endpoint and model keys under agent.navigator+claude or agent.default, from a settings file or the persona-grata store).
    provider: {"error":{"message":"team not allowed to access model. This team can only access models=['flux.1-dev', 'gemma-4-31b-it', 'gpt-oss-120b']"}}
    An HTTP 403 means the endpoint refused this request — it does not say which input was at fault.
  ```

  ⚑ The `provider:` line is the provider's body re-serialized, so it carries the JSON envelope the
  endpoint sent — `targets.base._provider_text` reads a body for its *meaning* and prints that, not
  the provider's own bytes. **The create door prints the same block with one line changed:** it
  names the persona store rather than the settings cascade (`kanibako.commands.box._parser`
  `_check_persona_store_for_create`). The same block also rides the inconclusive launch warning when
  the endpoint answered something. Every header value your request carried is scrubbed out of the
  provider's text before it is printed, not just the bearer token, and the scrub reads the body as
  the provider *meant* it rather than as the provider's encoder spelled it — so an escaped spelling
  of a key, or one buried in an error body a gateway echoed back as text, is caught along with the
  plain one. If a value still matches after that, kanibako withholds the provider's line rather
  than print it; a reply kanibako could not decode at all is withheld too, and says so. The text is
  truncated either way. **It is a scrub, not a proof:** a provider that re-encodes a credential some
  other way can still get it printed, so read that line as an error message rather than as a
  guarantee. An endpoint that could not be reached prints no block — there is nothing it could
  report.

- **`kanibako system set` refused to point an agent setting at that agent's own directory.**
  Every per-agent setting can be written two ways — `kanibako agent set claude canon=…` or
  `kanibako system set agent.claude.canon=…` — and `@meta.agent.claude.path` is the reference that
  names where claude's own files live. The first spelling accepted it; the second answered
  `dangling @-reference '@meta.agent.claude.path' (no such config key in the keyspace)` and exited
  1, though the reference is perfectly good and resolves at launch. Kanibako checks such a value
  against a snapshot of the settings it can see, and that snapshot only ever included an agent's own
  directory when the command said which agent it was about — which `agent set` knows and `system
  set` was not working out for itself. It reads the agent's name out of the key now. **What you will
  see:** `kanibako system set agent.<agent>.canon=@meta.agent.<agent>.path/canon` is accepted and
  written, where it used to be refused. A genuinely broken reference is still refused by name, and
  so is a reference to a *different* agent's directory than the one you are writing to — the check
  is anchored to the agent whose file the value lands in, not loosened for the whole family.

- **A freshly set up agent carried a setting you never wrote, and `kanibako agent reset --all`
  said so.** Every agent settings file kanibako seeds was written with `run_args: []` in it — an
  empty argument list, materialized as if you had set one. Every other empty section is left out of
  the file on purpose, precisely so that what is in it is what you put there; this one was written
  unconditionally. The visible consequence was the reset count: `kanibako agent reset --all` counts
  the overrides it removes, and on an untouched agent it removed that empty list and reported
  `Reset 1 override(s).` **What you will see:** on an agent set up by this version, the same
  command now prints `No overrides to reset.`, which is the truth. Nothing else changes — an agent
  with real `run_args` still stores them, still starts with them, and still counts as one override.
  Agent files already on disk keep their `run_args: []` until something rewrites them; one
  `kanibako agent reset --all` clears it for good.

- **A hand-written `enable_vault: "false"` in quotes was read as ON.** kanibako has two readers for
  this setting: one resolves it through the full cascade, the other asks the narrower question of
  what *this box's own file* says — which is what the box lifecycle commands need, so that a
  workset's default is not silently frozen onto a box as an override of its own. The cascade reader
  converted what it found to a true or false; the box-file reader handed back whatever the file
  stored. Settings files are meant to be hand-editable, and in YAML a quoted `"false"` is text, not
  a boolean — so the two readers disagreed for the rest of that one command, the box-file half
  treating the text as *on*. It was easy to miss because it healed itself: the next command to
  write the file stored a real boolean and the disagreement vanished. Both readers convert now.
  **What you will see:** `kanibako box convert --standalone` on a box whose file says
  `enable_vault: "false"` no longer treats the vault as enabled for the remainder of the convert.
  Unquoted `enable_vault: false` was always read correctly and is unaffected.

- **`kanibako agent set` stored a value the same setting refused everywhere else.** Every other
  command that writes a setting checks the value first: an `@`-reference that points at no key, or
  a `$VAR`/`@ref` that is not even well formed, is refused by name and nothing is written. This one
  command reached the agent's settings file through a writer of its own, so none of that ran —
  `kanibako agent set claude canon=@bogus.ref` printed `Set canon=@bogus.ref` and exited 0, while
  `kanibako system set agent.claude.canon=@bogus.ref` — the same setting, the other spelling —
  refused it. The stored reference then resolved to nothing at launch, silently: a key pointed at
  an empty string rather than at the directory you named. `agent set` writes through the shared
  setter now, so one setting gets one answer whichever command you use, and the refusal is the
  wording the other command already prints. **What you will see:** a value that cannot resolve is
  refused with a non-zero exit and the file is untouched, where it used to be accepted. Values with
  no `@` or `$` in them are unaffected. `name` is the one thing this command still writes directly,
  because it is not a setting at all — it is the agent's display name, held in the same file.
  See MIGRATION.md, "`kanibako agent set` now validates the value you give it".

- **Converting a box to standalone moved kanibako's own directories into your workspace.** A
  standalone box keeps its live workspace in a subdirectory of the project root, so `kanibako box
  convert --standalone` sweeps everything else at the root down into it. What it left behind was a
  list of six literal names — and a name cannot describe a directory you have moved. If
  `workset.vault_ro` pointed at `store/ro`, the sweep saw a directory called `store`, matched
  nothing in the list, and moved your vault into the workspace; the box then opened a vault that
  was empty. `workset.canon` was worse, because it was never in the list at all: converting a box
  out of standalone and back moved the canon tree into the workspace with no repointed setting
  involved. And a setting pointed at an absolute path could not be described by that list under any
  spelling — with `workset.workspaces` pointed outside the root, the convert filled a `workspace/`
  directory the box never opens and your files were left where nothing binds them. The sweep now
  resolves `workset.workspaces`, `workset.vault_ro`, `workset.vault_rw` and `workset.canon` and
  compares directories, so a repointed one is recognized as kanibako's wherever you put it, and the
  workspace is filled at the path the box actually reads. **What you will see:** a directory kept
  because one of these settings points into it is now reported by name on standard error — `Note:
  left /path/store at the standalone root — workset.vault_ro resolves inside it.` The default
  layout keeps behave exactly as before and say nothing. A `workset.yaml` at the root carrying a
  setting kanibako cannot resolve now stops the convert and names the key, instead of guessing
  which of your directories to move; nothing has been touched at that point. If you already ran a
  convert that displaced a directory, it was moved and not deleted — it is under the workspace
  subdirectory, and moving it back to the root restores the layout.

- **Converting a box *out* of standalone emptied and deleted the workspace directory
  `workset.workspaces` named, when you had pointed that setting somewhere of your own.** A
  standalone box keeps its live workspace in a subdirectory, so converting to any other mode lifts
  the files back up — and the directory they were lifted *into* was counted off the workspace's
  own path rather than read off the box. In the default layout the two are the same directory, so
  nothing showed. With `workset.workspaces` pointed one level deeper, the files landed in the
  in-between directory instead of at the project root, and the box was registered there. With it
  pointed at an **absolute** path, the lift emptied the directory you had named, deleted it, and
  left your files loose in its parent — a directory kanibako was never given. The root is now read
  off the box, and an absolute workspace is kept where you put it: it needs no move at all, since
  every other mode's workspace is simply its project directory, wherever that is. **What you will
  see:** converting out of standalone with an absolute `workset.workspaces` now reports the keep on
  standard error — `Note: left the workspace at /path/work — workset.workspaces pointed it outside
  /path/root, so it is yours and the box keeps it as its project directory.` — and the box is
  registered at that path. An in-root repoint lifts to the project root as it always meant to, and
  the empty directory the repoint interposed is cleaned up; if it still holds files of yours, it
  stays.

- **Renaming a standalone box in place built a second box inside its own workspace and tore the
  first one out.** `kanibako box convert --standalone --name <new>` on a box that is already
  standalone was handed the box's workspace where the box's root belongs. It laid a complete second
  standalone tree — `box_data/`, `workset.yaml`, another workspace directory — one level down
  inside your files, then removed the original's `box_data/` (with the box's home in it) and vault,
  because from where it stood those belonged to a different box. A rename is now what it says: the
  identity changes, and the root, home, vault and workspace are left exactly as they were.

- **`kanibako system set agent.claude.run_args="--verbose"` reported success and the agent never
  got the arguments.** Two commands write this setting, and they stored two different things.
  `kanibako agent set claude run_args="--verbose"` split the value into a list of words, which is
  the shape kanibako reads; the full spelling stored the line verbatim as one string, and the
  reader took a list or nothing — so the string was thrown away. The command printed `Set
  agent.claude.run_args=--verbose` and exited 0, and every box then started with no extra
  arguments at all. The one visible tell was a disagreement between two commands that read the same
  file: `kanibako agent get claude run_args` echoed the value back while `kanibako agent show
  claude` printed no `run_args` line, because `show` reads the record the launch reads. The split
  now lives in the boundary both commands write through, so both store the words. **What you will
  see:** a value written by the full spelling reaches the agent's command line. A `run_args`
  already sitting in an agent settings file as a string is read as the arguments it spells —
  nothing to migrate and nothing to re-enter — and the next time kanibako writes that file it is
  rewritten as a list. Splitting is on whitespace and there is no quoting, exactly as before: an
  argument that must contain a space is written into the list by hand. `run_args=` with nothing
  after it still means *no arguments*, and stays distinct from a key you never set.

- **Two settings every agent shares could not be set, read or cleared from the command line, at any
  scope.** `agent.default.env.<VAR>` sets an environment variable for every agent, and
  `agent.default.secret_path.<VAR>` points every agent at a host file holding a token. Both are
  ordinary settings the launch reads and applies — but neither had a command-line route.
  `kanibako system set agent.default.env.EDITOR=nano` answered *"'default' is the reserved any-agent
  tier, not a persona node"* and sent you to edit the settings file by hand; having done that,
  `kanibako system get agent.default.env.EDITOR` answered `(not set)` over the value you had just
  written, and the launch applied it anyway. The route the refusal was missing is the one it
  described: both keys now read and write the `agent: default:` table of the system settings file,
  the same table `kanibako system set model=…` uses and the same one the launch reads. **What you
  will see:** `set`, `get` and `reset` work on both keys at the system scope, and a value you
  hand-authored before this fix reads back rather than reporting itself unset. Per-agent
  `agent.<agent>.env.<VAR>` and `agent.<agent>.secret_path.<VAR>` are unchanged — they were never
  the broken half — and the reserved-name rule still refuses `env.keys` and its siblings.

- **A mistyped agent name in a `secret_path` key was reported as a scope error.** `kanibako system
  set agent.my agent.secret_path.TOKEN=~/.config/token` answered *"'agent.my agent.secret_path.TOKEN'
  is a per-node secret pointer and is only settable at the system scope"* — at the system scope. Two
  different conditions reached the same sentence: no per-agent store being available, and the agent
  reference being refused. The second is now named the way every other per-agent key names it
  (*"invalid agent name 'my agent': names may contain only letters and digits…"*), for `set` and
  `reset` alike.

- **`run_args` was printed back at you as a Python list.** `kanibako agent show claude` printed
  `run_args = ['--a', '--b']` and `kanibako system get agent.claude.run_args` answered the same —
  a spelling you cannot type back in. Both print `--a --b` now, the line you gave them. Nothing
  stored changes; this is the display only.

- **And `system`, `box` and `workset` went on printing it that way.** The fix above reached the two
  commands that read an agent's own value. Every other surface stringified the list its own way and
  was missed: `kanibako system get run_args` answered `run_args=['--a', '--b']`, `kanibako system
  show` listed it as `run_args = ['--a', '--b']`, `--effective` added `(override)` after the same
  brackets, and `kanibako box show --effective` listed it among an agent's resolved settings in
  that spelling too. `kanibako system get agent.default.run_args` was the sharpest of them: one
  stored value, the other spelling of the same key, brackets from this one and the command line
  from `kanibako system get run_args`. A `pref` request carries whatever shape the key it targets
  holds, so `kanibako system get pref.agent.default.run_args` and the `pref` line of any `show`
  answered `['--p', '--q']` as well, and the request-and-result pair `--effective` prints came back
  bracketed on both halves — the request and the value it produced. All of them print the command
  line you wrote now: `--a --b`, `--p --q`. **What you will see:** display only, at every one of
  these commands; nothing stored changes and no value you have set means anything different. The
  rendering now lives in the one place that knows which settings hold a list, so a view added later
  asks it rather than deciding for itself — each of these had decided for itself, which is how one
  of them could be fixed while the rest were not.

- **`agent.default.run_args` was a setting no launch ever read.** You could set it — at the system,
  workset or box scope, by its bare name or in full — and `kanibako system show --effective` listed
  it back as an override. Every box still started without those arguments. The launch took `run_args`
  from one place only, the agent's own settings file, so the any-agent default had nowhere to arrive:
  the one tier that is supposed to answer *"for every agent, unless that agent says otherwise"* was
  the one tier the launch could not see. It is read off the settings cascade now, the way `model`,
  `access` and every other agent setting already were. **What you will see:** if you have an
  `agent.default.run_args` stored anywhere, the agents that were ignoring it start receiving those
  arguments at the next launch — `kanibako system show --effective` has been telling you they would.
  A per-agent value **replaces** the any-agent default rather than adding to it, exactly as a
  per-agent `model` replaces the default one; so an agent with its own `run_args` — in
  `agents/<agent>/agent.yaml`, or set as `agent.<agent>.run_args` — is unaffected by this, and gets
  its own list and nothing else. To opt one agent out of a default you set for every agent, give it
  an explicitly empty `run_args` — `kanibako agent set <agent> run_args=""`, which stores
  `run_args: []` — which is a different thing from an agent file that has never mentioned the key,
  and is now kept apart from it everywhere rather than only at `kanibako agent get`. If you set the
  default once, saw no effect and compensated elsewhere — a shell alias, a per-box setting — remove
  one of the two, or the agent now gets the flags twice.

- **`kanibako system set run_args="--verbose --debug"` stored that line as one string, while
  `kanibako agent set <agent> run_args="--verbose --debug"` stored it as a list of words.** One key,
  two shapes on disk, decided by which command you happened to reach for. `run_args` holds a list —
  that is what an agent's own settings file has always held, and what the examples in the migration
  guide show — but the system, workset and box settings files took whatever the command line handed
  over and wrote it down verbatim. The line is split once, before it is stored, at every command
  that writes it now, `pref.agent.<agent>.run_args` requests included. **What you will see:** the
  next time you set the key, your own settings file holds a list where a string used to sit.
  Nothing already on disk is rewritten, and nothing starts or stops reaching a launch — a string
  you left there is still read as the same words. You still type the value as one line, and
  `kanibako system get run_args` still answers with that line rather than with brackets. A variable
  you happen to have named `run_args` — `system.env.run_args`, `agent.default.env.run_args` — holds
  a value you chose rather than a command line, and is untouched.

- **A setting an agent plugin declares — `agent.goose.provider`, say — was a key to `kanibako agent`
  and an unknown key to `kanibako system`.** Most agent settings are the same for every agent and
  kanibako declares them itself, but an agent plugin may declare settings of its own; goose declares
  `provider`. `kanibako agent set goose provider=openrouter` stored one and `kanibako agent get
  goose provider` read it back, exactly as documented. The same key spelled out in full went to a
  different door and got a different answer: `kanibako system set agent.goose.provider=openrouter`
  failed with `Error: unknown config key: agent.goose.provider`, and `kanibako system get
  agent.goose.provider` answered `(not set)` — successfully, with the real value sitting in the
  agent's own settings file the whole time. The cause was two lists of what an agent setting can be
  called: the one that judges a key had the plugin's settings folded in and the one that recognizes
  the `agent.<agent>.<setting>` spelling did not. There is one list now, so both doors give the same
  answer. **What you will see:** `set` and `reset` at these keys now succeed where they used to
  fail, and `get` returns the stored value where it used to report nothing. A setting no agent
  declares is refused exactly as before, and by name. Nothing stored changes, and nothing you could
  already do stops working — a value written by `kanibako agent set` was always read at launch; it
  was only these three commands that could not see it.

- **`kanibako system set box.enable_vault=false` was accepted, stored, echoed back — and ignored by
  every box.** The setting is a declared, settable key, and writing it at the system scope is
  something kanibako allows by design. The command returned success, wrote the value to the global
  settings file, and `kanibako system get box.enable_vault` read it back as `false`. Every box then
  started with the vault created and mounted anyway. The cause was that this one key never went
  through the settings cascade at all: it was read straight out of two files — the box's own
  settings and its workset's — so a value stored at any other level was invisible to the code that
  actually decides whether the vault exists. It now resolves the way its siblings `box.image`,
  `box.share_images` and `box.shell` always have, through the full cascade, and the more specific
  level still wins: a value on the box overrides one on the workset, which overrides one set
  system-wide. Nothing about a value already stored on a box or a workset changes — `workset create
  --no-vault` and a per-box `box.enable_vault: false` behave exactly as before.

- **`box.enable_vault` was missing from `kanibako box show --effective`.** The effective view lists
  the resolved box settings, and this one had no row — not an empty one, no line at all — so the
  disagreement above was invisible from the one place you would look for it. It is listed now,
  beside `box_image` and `box_share_images`.

- **`box.enable_vault` was declared with a default that nothing ever installed, so
  `@box.enable_vault` resolved to nothing at launch.** Same defect as the five `workset.*` rows
  below, and the last one left: the manifest promises the key defaults to `true`, and the value
  lived only inside the function that read the file, never in a cascade floor — so a setting written
  as `%if @box.enable_vault: …%` saw nothing to test. The key's declared default is now carried
  where the other box scalars carry theirs, and every declared default in the keyspace is reachable
  for a box that already exists. ⚑ `kanibako system defaults` names that new home in the source
  column — the row reads `config.py (KanibakoConfig field)` where it used to read `config.py
  (read-with-default)`, beside `box.image` and `box.share_images`. The key, value, scope and the
  total of 65 declared defaults are unchanged.

- **`workset.workspaces` was declared with real defaults that nothing ever installed, so
  `@workset.workspaces` resolved to nothing at launch.** The key names the directory a workset's
  member workspaces live under — `<workset>/workspaces` for a named workset, `<root>/workspace` for
  a standalone box — and it is settable, honored on the detection side, and referenced by
  `meta.box.workspace`. But no floor ever put the value into the keyspace, so a setting written as
  `@workset.workspaces/mine` expanded to `/mine` in both of those modes, and the key that references
  it referenced nothing. The workset anchor floor now emits it, from the directory the pre-launch
  resolution already reached — so a `workset.workspaces` repoint carries into the keyspace instead
  of being silently dropped. A primary box gets `<None>`, which the key declares for that mode,
  unless the primary workset's file sets one. A reference inside a longer path to it is then `null`
  and its bind is left out (see *A setting set to `null` inside a path no longer turns the path
  into one under the host's root*). This closes the last of the four keys in this class:
  `workset.channelroot`, `workset.registry`, `workset.kuid`, `workset.skip_kuid_check` and
  `workset.template` preceded it.

- **`kanibako system defaults` reported `workset.workspaces` as having no artifact behind it.** The
  source column said the value was built by joining path components at the point of use, with no
  declaration anywhere to point at. That is no longer true — the launch writes the resolved
  directory out — and the row now names the code that derives it. The listing is unchanged in count
  and in value; only the provenance was wrong.

- **`workset.kuid`, `workset.registry` and `workset.skip_kuid_check` were declared with defaults
  that nothing ever installed, so an `@`-reference to any of them resolved to nothing at launch.**
  Each is a manifest row with a stated default, and each was reachable only through a Python
  accessor consulted before the launch snapshot exists — no floor emitted the value, so a setting
  written as `@workset.registry` expanded to an empty string rather than the registry path, in
  every mode. This is the same defect `workset.channelroot` had: a key the manifest promises and
  the keyspace cannot answer. All three are now emitted by the workset anchor floor, from the value
  the pre-snapshot path already produced rather than from a fresh literal. Two declared *absences*
  are preserved and now tested as absences: a standalone box gets neither `workset.registry` (it
  has no registry tier) nor `workset.kuid` (its identifier is minted into its own settings file at
  creation, so a placeholder here would fabricate an identity on a half-created box).

- **`kanibako system defaults` reported the wrong source for four keys.** The column names the
  artifact a default comes from, so you can go read it. `workset.template` was listed as having no
  literal anywhere to point at when one exists; `workset.registry`, `workset.kuid` and
  `workset.skip_kuid_check` were attributed to the accessors that used to be their only carrier.
  The rows are unchanged in count and value — only the provenance was wrong, and it is the part of
  that command a reader acts on.

- **`workset.vault_ro` and `workset.vault_rw` were settable and ignored — the value was written,
  accepted, and the vault was still created and mounted at the default location.** Both keys are
  declared for every box mode: a workset's vault is `@meta.workset.path/vault/{ro,rw}` unless you
  say otherwise. Nothing on the path side read either one. Every site that produced a vault
  directory composed `<root>/vault/ro` as a literal instead — the PRIMARY workset's two roots, the
  per-box directories a named workset creates and removes, and a standalone box's own tree — so
  `kanibako workset set workset.vault_ro=/mnt/big/ro` wrote the file, reported nothing wrong, and
  left your vault exactly where it had been. A refusal would have been kinder than that: a refusal
  confesses, while a value that is accepted teaches you the key works. Both keys now resolve
  through the same route the other workset directory keys use, so they accept the same values
  those do — an absolute path, `~`, `$XDG_*`, or `@meta.workset.path` — and a value needing
  anything else is refused by name rather than becoming a directory called `@config.registry`.
  ⚑ **If you had already set either key, this MOVES the directory kanibako uses.** Whatever is
  under the old default location is not migrated: move it across yourself, or unset the key to
  keep the old path. ⚑ The two arms are independent — repointing `vault_ro` alone leaves
  `vault_rw` at its default — and one small behavior follows the move: the `.gitignore` that
  keeps `rw/` out of version control belongs to the workset's own `vault/` directory, and is now
  written there in every mode. Repointing an arm — whether outside the workset root or to another
  directory inside it — no longer drops that file beside whatever you pointed it at. It is written
  only while `workset.vault_rw` actually resolves inside that `vault/` directory: point `rw`
  elsewhere and you get no `.gitignore`, because there would be no `rw/` there for it to name.
  ⚑ In a primary or named box the file MOVES up one level, from `<primary_workset>/vault/ro/` to
  `<primary_workset>/vault/` — the `ro` arm carries a per-box name leaf, so the old location was
  inside the read-only arm, where an `rw/` pattern matched nothing. An existing copy in the old
  place is left alone and is inert.
  Nothing else about the vault changes. It is still gated on `box.enable_vault`, still nests
  `ro`/`rw` above the box name for a primary or named box, and still has no per-box subdirectory
  for a standalone one.
  ⚑ **The verbs that DELETE a vault follow the key too, and they are careful about it.** A key
  that is honored everywhere except where a directory is removed is worse than one that was never
  honored: your real vault would be orphaned while a directory the box never used was the thing
  taken. `box rm --purge`, `kanibako box purge`, `box move` and `box convert` now resolve the
  vault before they delete anything, and they draw a line the earlier code had no reason to. For a
  primary or named box only the per-box `<box-name>` directory is ever removed, under whichever arm
  it actually lives — never the shared arm above it. For a standalone box the arm IS the vault,
  with no per-box directory beneath it, so an arm you pointed **outside** the box's own root is
  treated as yours rather than kanibako's: it is left in place and named on screen (`Note: left
  the vault at <path> in place`) instead of being deleted. An arm inside the root goes with the box, as it always did.
  ⚑ One refusal is new. If either key holds a value that cannot be resolved, a purge or a move now
  stops and names the key **before** removing anything, rather than deleting half the box and then
  failing. Fix the value — or unset it — and run the command again.

- **`kanibako archive` built a vault path out of the workspace directory for a box whose workspace
  had gone missing.** `<workspace>/vault/ro` has not been where a vault lives in any box mode since
  the vault moved out of the workspace, and when the workspace path was unknown the composition
  produced a *relative* `(unknown-<box>)/vault/ro`. Nothing read the field, so no archive was ever
  wrong because of it; it is now the same per-box path every other command resolves.

- **An alias refused a flag its canonical spelling accepted: `box inspect --box mybox` failed
  where `box info --box mybox` worked.** `box info`/`box inspect`, `box move`/`box mv` and
  `box rm`/`box delete` are each ONE command registered under two names, but the check that
  decides whether `--box` applies to a command read the name you *typed* — so one spelling of the
  pair ran and the other exited 2 with "`--box` is not valid for 'box inspect'". `--help` made it
  worse by advertising `--box` under both spellings, promising exactly what one of them then
  refused. Relevance now follows the parser that actually ran, so an alias inherits its canonical
  form's answer. That is one rule over all sixteen aliases in the command tree rather than a
  second list of spellings to keep in step, and it does not loosen anything: `box ls` still
  refuses `--box`, because `box list` does.

- **`kanibako rm --box` and `kanibako register --box` were refused where `kanibako box rm --box`
  and `kanibako box register --box` were not.** The two top-level shortcuts are separate parsers
  that dispatch to the same handlers, and those handlers already read `--box`; the refusal came
  from the relevance table alone, which declared both spellings of `start`, `stop` and `shell` but
  only the `box` spelling of these two. Both are declared now, and `--help` offers the flag on
  both. ⚑ **This does not make `--box` a substitute for the positional.** `rm` and `register`
  still require their target argument, on the shortcut and on the `box` verb alike, so `--box` is
  only ever a second spelling of a subject you also typed — matching, it warns and continues;
  differing, it is a conflict. That is unchanged, and it is what `box rm` already did.

- **`kanibako code --box mybox` exited 2, though `code` had read `--box` all along.** `code` takes
  the same optional project positional the launch verbs take, and its handler reconciled that
  positional with `--box` through the same shared function `start`, `stop` and `shell` use — but
  `code` was never added to the table that decides which commands the flag applies to, so the
  invocation was refused before the handler ever ran and `--help` did not offer the flag either.
  `code` is declared now, on both legs (`--remote` included). ⚑ **This does not make `--box` a
  substitute for the positional**, and it does not loosen anything: `code --box` is a second
  spelling of the subject you could already type, matching it warns and continues, differing it is
  a conflict, and `rig list --box` is still refused. Unlike the two entries above this one was
  reachable by neither an alias nor a shortcut rule — there is no `box code` — so the check that
  now guards it is the general one: every command whose handler reads a blanket flag must be
  declared as taking it, asserted over the whole command tree.

- **A refusal named a command you cannot type: `--box is not valid for 'rig list'` listed `reauth`
  among the commands that do take it, and `kanibako reauth --box mybox` then failed.** Both blanket
  flags refuse an unrelated command by enumerating the commands they DO apply to, and `reauth` was
  declared in both of those lists — but there is no top-level `reauth` command. `kanibako reauth`
  parses as `start reauth`, taking the word as the name of a box to launch, so `kanibako reauth
  --help` printed `start`'s usage and `kanibako reauth` stopped with "no box at reauth". The entry
  is gone from both lists. Nothing else moves: `kanibako agent reauth` is a separate entry in both,
  and still takes `--box` and `--agent` exactly as before, with both still offered in its `--help`.
  ⚑ **This removes no way to re-authenticate.** `kanibako agent reauth` is the spelling, and it
  always was; what is removed is a list entry that advertised a second one that never existed. The
  counterpart of the check in the entry above now guards this direction too: every command a
  relevance list names must be one the parser can actually reach, asserted over the whole tree.

- **Bindings sourced at `@system.backup`, `@system.cache` or `@system.runtime` were accepted and
  then silently dropped.** All three are settings keys kanibako declares, gives a default, and lets
  you set — `kanibako system set system.cache=…` has always been accepted. But the map that
  `@system.*` references actually resolve against when a box starts was written out by hand and
  named only eight of the eleven, so a binding, seed or environment value sourced at one of those
  three resolved when you set it, reached nothing at launch, and was discarded with no message and
  exit 0. The same row simply did not appear in `workset share list --effective` either, so the
  listing a user checks their configuration against agreed with the drop instead of exposing it. The
  map is now derived from the declared table at both sites, so those three resolve, mount and
  display like any other path key, and one declared later arrives without an edit. **Nothing else
  changes:** the eight keys that already resolved resolve to the same values, no key became settable
  that was not settable before, and no new value is written to any file.

- **A value sourced at `@config.journal` was accepted and then silently dropped at launch.**
  Kanibako's Layer-1 config foundation declares six keys, but the map that `@config.*` references
  actually resolve against was written out by hand — five string literals, in the launch path and
  again in `workset share list --effective`. `config.journal` was the one left out: declared, with
  a default, and settable. So a binding, seed or environment value naming it resolved when you set
  it, reached nothing when the box started, and was discarded with no message at exit 0 — and the
  same row simply did not appear in `workset share list --effective`. A reference that set time
  accepts and launch discards is worse than one that is consistently refused, because it never
  confesses. Both call sites now derive the map from the declared table, so a Layer-1 key added
  later reaches them without an edit. **Nothing else changes:** the five keys that already resolved
  resolve to the same values, and no key became settable that was not settable before.

- **`system get agent.default.<key>` answered `(not set)` for a value `system get <key>` had just
  returned.** The any-agent tier has two spellings of one key — the bare `model` the CLI serves, and
  the full `agent.default.model` the settings registry declares — and only the bare one read. The
  full spelling was routed as if `default` were an agent node, hit the reserved-tier guard that
  exists to refuse a *write* there, and came back with nothing for the read to use. Both spellings
  now resolve to the same slot in the same file, for all eleven declared agent leaves. **The write
  side is unchanged and still refuses the full spelling by name**, with the cure naming the bare
  key. Only the read moved.

- **`set` and `reset` told you a declared key was not a key.** `kanibako system set
  system.masks=/tmp` answered *"unknown config key: system.masks"*. The refusal itself is right — a
  category table is keyed by box destination, so there is nothing for a scalar `set` to write, and
  the registry declares these keys file-only — but the message denied the key's existence instead
  of naming the rule. All seven categories were affected at every scope that carries them, on both
  verbs. They are refused by name now, saying the value is a destination-keyed table, naming the
  file to author it in and the command that reads it back. **Nothing became settable.** The
  per-name spelling `<scope>.<category>.<name>` keeps its own message: that route was *retired*,
  whereas the whole-key spelling never had one.

- **`--help` advertised `--agent` on 96 commands that refuse it, and `--box` on 82.** `box set`,
  `system get`, `rig list` and most of the rest of the tree listed both flags in the usage line and
  the options list; passing one exited 2 with *"--agent is not valid for 'system get'"*. The
  refusal is the correct half. `--agent` picks the agent for an invocation that runs one, and
  `--box` names the subject box for a command that acts on one, so a read like `box get` or a
  registry listing like `rig list` has nothing to do with either. What was wrong was offering them
  first: help that lists a flag the command answers with exit 2 promises a refusal. Each flag is
  now shown only where it applies — `--agent` on `start`, `create`, `reauth` and their `box` /
  `agent` spellings; `--box` on the commands that take a subject box. Two commands stop advertising
  a flag they had merely been ignoring, too: `shell` and `box shell` never launch an agent, and
  their `--agent` prints a note and moves on. **Nothing about what is accepted changed.** Every
  command still parses both flags, so a misplaced one still gets the error that enumerates where it
  does apply, with its exit code, instead of argparse's bare *"unrecognized arguments"*. To choose
  the agent a box uses, set it rather than passing it: `kanibako box set pref.system.agent=<agent>`.

- **A claude box leaked one agent liveness marker per session start, and hid a failing hook layer
  while doing it.** The `~/.claude/settings.json` kanibako seeds into a claude box invoked each of
  the bible session hooks as a compound command — `…/scripts/hooks/startup.sh || true` — and both
  failures follow from that one `|| true`. A compound command forces the hook shell to survive and
  evaluate the right-hand side, so it cannot `exec` the script: `$PPID` inside the hook was that
  transient wrapper rather than the agent, and the marker written under `/tmp/kanibako/agents/`
  named a process that was already dead. `SessionEnd` then ran under a **different** wrapper, so
  its remove targeted a filename that had never existed and the stale marker stayed — one leak per
  session start, on the signal the in-box supervisor reads to tell a live agent session from a dead
  one. Separately, `|| true` swallowed the exit status of your own handbook or notebook hook layer.
  The cascade scripts already distinguish the two cases the blanket `|| true` could not: a layer
  you never created is absent and stays silent, while a layer that exists and exits non-zero is a
  bug in your own hook and has to stay visible. Each seeded hook now passes `"$PPID"` explicitly —
  the hook shell expands it, and there it is the agent — and none of them carries `|| true`. The
  bible hooks take that pid as their first argument and fall back to their own `$PPID` only for a
  caller that wires one of them as the hook command directly. ⚑ **A box created before this change
  keeps the old hooks**: `~/.claude/settings.json` is seeded once at create and is yours to edit
  afterwards, so kanibako does not rewrite it. To get the fixed behavior, replace `|| true` with
  `"$PPID"` on each `~/canon/bible/general/scripts/hooks/*.sh` command, and drop it outright from
  the `stop.sh` one, which needs no pid. Markers left behind by the old spelling need nothing done
  to them: the supervisor reaps a marker whose process is gone on its first scan.

- **A leaked agent liveness marker no longer outlives the agent that wrote it, and can no longer
  start an agent you did not ask for.** Each agent session writes a marker file named for its pid
  under `/tmp/kanibako/agents/` and removes it on exit, and the in-box supervisor reads that
  directory to tell a live agent session from a dead one. An agent that is killed, crashes, or
  loses the box out from under it never runs the removal, so the file stays behind naming a dead
  process — and nothing ever deleted it, which made a one-off leak permanent. Two things followed.
  In `--warm-only` panel-watch mode the supervisor read "a marker whose process is gone" as *the
  panel agent just died*, and with the VS Code panel still connected that is its cue to start a CLI
  agent in tmux as a fallback — so a marker left behind days earlier launched an agent into a box
  whose panel was working fine, and did it again every time the box had no live tmux agent.
  Separately, under the experimental single-writer takeover (`KANIBAKO_SESSION_TAKEOVER`, off by
  default), a marker naming a live process that was not the agent read as a *second agent* holding
  the session, and the supervisor evicted the real, running agent to make room for it. The
  supervisor now removes a marker as it scans: one whose process is gone, and one whose process is
  alive but is not the agent session — checked by reading `/proc/<pid>/cmdline` and comparing how
  that process was started against how this box launches its agent. A stale marker is therefore
  seen once rather than forever, so a genuine panel-agent death still self-heals a CLI on the tick
  it happens and never again on the same corpse. ⚑ **The test is the session, not the program
  name.** An agent runs helper processes under its own binary — claude runs a daemon, a background
  pty host and a spare — so matching on the name alone would call every one of them an agent, and a
  helper's marker would read as exactly that phantom second agent. What is compared is the program
  plus its subcommand, which is all that survives a real launch: a box started with `--continue`
  runs as `--resume`, and your own flags and model overrides move everything after. ⚑ **A marker is
  only ever removed on a positive judgment.** If `/proc` cannot be read, if the process is
  something else that merely names the agent, or if the supervisor has no launch grammar to compare
  against, the marker is left alone — deleting a live agent's marker would blind the supervisor to
  an agent that is running, which is worse than the leak it fixes. A genuine second agent session is
  still detected exactly as before. Boxes carrying markers from before this change need nothing done
  to them; the leftovers go on the first scan.

- **`kanibako box show --effective` no longer prints a binding as a live mount when the box
  receives nothing at that destination.** The block rendered each `<scope>.bindings.{ro,rw}` row
  straight off the stored declaration, with no arbitration applied and masks never shown at all. So
  a `box.bindings.ro./opt/arb` that a `box.masks./opt/arb` had taken printed as
  `/src -> /opt/arb`, at exit code 0, with the mask that swallowed it appearing nowhere — the
  display that exists to answer *what does my box actually get* asserting a mount the box does not
  have. The same happened when a mask sat **above** the binding: the sweep leaves the binding's own
  destination absent from the collapsed map entirely, so nothing was there to notice its absence.
  Concrete rows are now paired against the arbitrated map through the same function the abstract
  declarations and `workset share list --effective` already use. A binding that is delivered is
  still printed as a mount — including one that legitimately **supersedes** a lower-scope mask, which is
  a real mount and not a loss. A binding that is not delivered keeps its key (that key is what you
  edit) and is printed in declaration form with the reason beneath it, naming the destination that
  took it:

      box.bindings.ro./opt/arb = /opt/arb  (declared: /src)
        (no mount — the mask declared by 'box.masks./opt/arb' at /opt/arb covers this
        destination, and a mask has no host source: the box sees nothing at that path)

  A destination you spelled with a variable, an escape, or an `@`-reference — `$XDG_CACHE_HOME/models`,
  `/opt/a\$b`, `@box.env.X/t` — is arbitrated like any other, and a mask over one is reported like
  any other. The key keeps the spelling you wrote, because that is the line you edit; the
  destination after `->`, and in the declaration form of a loss, is the resolved guest path the mount
  lands on (`$XDG_*` expanded, escapes removed), and the reason beneath a loss names it too. A `pref`
  request whose destination holds an `@`-reference is matched to the mount it produced, instead of
  being reported as suppressed while mounted.

- **A `box.enable_vault` published by a workset stays the workset's — `box remap`, `box move` and
  `box convert` no longer resolve it inconsistently, nor harden it into the box that inherited it.**
  A `box.*` key stored at a workset tier is an overridable downward default for the boxes that
  workset contains, which is how `workset create --no-vault` reaches them. Two things went wrong with
  it. First, `remap` gave two different answers for one store: it resolves through the ordinary path
  when the recorded workspace directory is still on disk, and through a registered-metadata fallback
  when it is gone — and only the first consulted the workset tier. With a workset-tier
  `box.enable_vault: false`, remapping a box whose directory you had already moved created the vault
  the workset had switched off; remapping one whose directory was still there did not. Second, every
  lifecycle op then persisted the **resolved** value at the destination's box tier, so a box that had
  merely inherited `false` came out of a `remap` carrying `box.enable_vault: false` as its own
  override — one the publishing workset could no longer reach — and `box move --workset` carried that
  same inherited value into a workset that had never declared it. Both paths now resolve through the
  same downward default, and what is written at the destination is only what the **box itself**
  authored. A box that leaves a workset loses the workset's value, because the value was the
  workset's; a box that set `box.enable_vault` for itself keeps it across every hop, unchanged.

- **`box duplicate` was a fourth route to the same defect, and gave the copy an override it never
  authored.** The `box.enable_vault` entry in this release covers `box remap`, `box move` and `box
  convert`; `box duplicate --to standalone` reaches the destination's box tier through a different
  function and went on persisting the **resolved** value. Duplicating a box out of a workset that
  publishes `box.enable_vault: false` wrote `box.enable_vault: false` into the copy's own
  `box_data/box.yaml` — and a duplicate is a fresh workset scope, minted with a new identity, so no
  workset published that value and no workset edit could reach it afterwards; `kanibako vault` on the
  copy answered "Vault is disabled for this project." forever. The duplicate now records only what
  the **source box itself** authored, which is the same rule and the same outcome as the three
  sibling routes: an inherited value stays with the workset that published it, and a
  `box.enable_vault` the source box set for itself still travels. ⚑ **This creates and removes no
  vault.** A duplicate has never carried the source's vault and still does not, and the source's is
  untouched; what changes is the value the copy stores, and therefore the one it resolves.

- **`kanibako system get` refuses a key this scope cannot read, instead of answering `(not set)` and
  exiting 0.** It checked only whether the argument was key-*shaped* — the test that tells a key from
  a project name — never whether it was a declared key readable at this noun. A name that passed fell
  through to an ordinary read, found nothing, and was reported as unset: an answer invented for
  something that is not a key here, which `box get` and `workset get` were already fixed to refuse.
  All three nouns now call one function, so they cannot drift into three answers for one key. Four
  spellings change, each now exiting 1 and naming the key you typed: **`transform_settings`**, whose
  value is a table no scalar read can carry — the refusal points at `kanibako agent get <agent>
  transform_settings`, which does answer it; **an entry of a terminal agent category** such as
  `agent.<node>.caches.<name>`, whose entries are box destinations inside the value rather than keys
  of their own; **a misspelled agent node** such as `agent.nosuchagent.model`, which now names the
  bad segment and lists the real agents; and the **retired `box.agent.<key>` mirror**, which points
  at its `pref.agent.<agent>.<key>` replacement. ⚑ **Nothing that returned a value before returns
  anything different.** Bare agent settings — `model`, `access`, `template` and the rest — are this
  scope's own any-agent tier and still read and set exactly as they did; a hand-authored
  `agent.<node>.bindings.{ro,rw}.<name>` still reads back, so you can still confirm that the hand
  edit its write refusal prescribes took effect; and scope-level category entries such as
  `system.synced.<name>` still read. An undeclared name is refused as it always was, though the
  wording changed once more — see the entry below.

- **`kanibako system get` no longer reports seven declared keys as `unknown config key`.**
  `system.masks` and the six terminal category keys — `system.bindings.ro`, `system.bindings.rw`,
  `system.caches`, `system.seeded`, `system.common`, `system.synced` — are declared, are stored in
  your system settings file, and are read fine by the engine; only `system get` refused them, and
  refused them by claiming they do not exist. The cause was that this one verb ran *two*
  vocabularies over its argument: the closed-keyspace check every other read uses, and, ahead of it,
  an older key-shaped-or-project-name test that was never a model of what a key is. The older test
  is gone from the read path — it still does the job it was written for, telling `kanibako box
  <name>` apart from `kanibako box <key>` — so these seven now read their value like any other key.
  ⚑ This is the **same-scope** read only, and reading a *foreign* scope's category key
  (`system get box.caches`) stays refused — see the next entry. ⚑ Writing is unchanged: a terminal
  category key is still authored in YAML, and `system set system.masks=…` still refuses.

- **A key belonging to another scope is refused by name at a `get`, instead of being called an
  unknown key.** `kanibako system get box.caches` is a question the CLI has no reason to answer —
  the noun already names the scope — and it now says so: it names `box.caches` as a declared
  *box*-scope key **whose value is merged entry by entry across tiers**, so this noun holds at most
  a fragment of it and never the value, and it points at `kanibako box get <box> box.caches`.
  Previously it answered `Error: unknown config key`, which was wrong about a declared key.
  ⚑ A foreign-scope **scalar** is deliberately **not** in this: `kanibako system set box.image=…`
  is a legal downward default that lands in the system settings file, and a scalar is held whole by
  one tier, so `system get box.image` is a complete answer and still reads it back. The rule is
  about what a read can honestly *mean*, not about the spelling matching the noun — a category
  table is assembled from every tier, so no single tier's copy is the answer.
  ⚑ `meta.*` keys are refused the same way and for a plainer reason:
  they are derived per box when it launches and are stored in no settings file at all, so the
  refusal points at `kanibako box show <box> --effective`, which resolves them against a real box.

  One knock-on wording change: an **undeclared** name at `system get` now gets the closed-keyspace
  refusal — still exit 1, still naming what you typed, and now also listing the declared
  alternatives — in place of the flat `unknown config key`.

- **A *per-agent* category table asked for at a file-scope noun is now refused with the noun that
  answers it, instead of being reported as unset.** `agent.<agent>.caches` — and `masks`, `seeded`,
  `synced`, `common`, `bindings.ro`, `bindings.rw` beside it — is a declared key whose value lives in
  that agent's own `agents/<agent>/agent.yaml`, a file `system get`, `box get` and `workset get` do
  not open. Asked there it now exits 1 naming the key and pointing at `kanibako agent get <agent>
  <category>`, which reads the table. Previously the same question got `Error: unknown config key`,
  which was wrong about a declared key; without this refusal it would instead have answered
  `(not set)` over a table sitting on disk, which is worse — an invented answer rather than a wrong
  one. ⚑ Three things are deliberately *not* in this: `agent.default.<category>`, the any-agent tier,
  is stored in the system settings file and still reads there; a single hand-authored
  `agent.<agent>.bindings.{ro,rw}.<dest>` still reads back, which is how you confirm the hand edit
  its write refusal prescribes; and every scalar agent key (`agent.<agent>.model` and the rest) reads
  exactly as before.

- **A persona agent seeds its boxes from its own template store, shared with its harness by symlink —
  so a persona can now have a template of its own.** A persona is a distinct agent node
  (`navigator+claude`) with its own store directory, but the seed-layer-2 template source was spelled
  with the *harness's* store, so every persona of a harness necessarily seeded identically and there
  was no way to give one its own. The source is now the node's own store, matching what the manifest
  and the keyspace already declared, and `agents/<node>/template` is created as a symlink to
  `agents/<harness>/template` — so the harness's template still reaches every persona by default,
  with nothing to keep in sync. **To give a persona its own template, delete that symlink and put a
  real directory in its place;** kanibako never replaces a real directory, or a link you have
  repointed yourself. Sharing by link rather than by copy is deliberate: a copy would go stale
  against the harness, and a link cannot. The seed reads *through* the link and copies by value, so
  boxes are seeded with real files, never a link. ⚑ For a bare (non-persona) agent nothing changes —
  node and harness are the same name, so both spellings were always the same directory.

- **A persona agent now receives every directory its harness's plugin declares — shared with the
  harness by symlink, exactly as its template store is.** A plugin declares its agent-scope binds,
  caches and copy-once seeds against the *harness* name, and the settings cascade reads them under
  the *active node*, so a persona (`navigator+claude`) never saw them. That was fixed in 1.8.0 for
  the plugins/cache directories and nowhere else: a plugin's `default_seeds()` and
  `default_category_binds()` declarations were still read under the harness name at three separate
  places — the launch, and again when a box is created — and the failure was **silent**, with no
  mount, no copy, no warning and exit 0. Each declared source now resolves through the persona's
  own store, and `agents/<node>/<entry>` is created as a symlink to the harness's, so the harness's
  content still reaches every persona by default. **To give a persona its own, delete the symlink
  and put a real directory in its place;** kanibako never replaces a real directory, or a link you
  have repointed yourself. ⚑ No agent kanibako ships declares either of those two hooks, so no
  claude, goose or codex box changes — what this fixes is third-party agent plugins, and anything
  kanibako declares here in future. ⚑ One arrangement that used to launch now refuses: a plugin
  declaring the **same in-box destination** in both `default_common()` and
  `default_category_binds()` was already refused for a bare agent and slipped through for a persona,
  because the two landed under different keys there. They land under one key now, so the launch
  refuses naming both — the same refusal, on the launch shape that used to escape it.

- **A persona agent now shares its harness's whole `common` and `canon` stores by symlink, so a
  persona box binds the harness's own agent-handbook chapter instead of the default's.** Nothing
  to do on upgrade: existing persona stores keep working through their per-leaf links, and
  replacing a link with a real directory still gives the persona its own copy.

- **Duplicating a standalone box no longer buries a copy of the source — carrying the source's
  identity — inside the new box.** The copy took the standalone source's *root* as its source
  directory, so the destination's `box_data/` came out holding the source's `workspace`, `vault`,
  `canon`, a nested `box_data/`, and the source's `workset.yaml`. That last file mattered: a
  directory counts as a standalone box when it holds both a `box_data/` directory and a
  `workset.yaml` file, and the stray one satisfied both. Running any kanibako command from inside the
  duplicate's `box_data/workspace/` would therefore have detected `box_data/` itself as a box and
  imported it — **registering a second box under the source's kuid.** The duplicate now copies the
  source's box metadata directory, the same guard the convert and move paths already apply, so the
  destination holds its own metadata and nothing else. Duplicates made before this fix have a stray
  `box_data/box_data/` and `box_data/workset.yaml` you can delete.

- **A directory named `kanibako` or `.kanibako` in your workspace is no longer silently dropped when
  a box is copied.** Converting or absorbing a box excluded those two names from the copy so that a
  pre-1.7 marker directory at a standalone root would not travel. The exclusion matched by
  *basename, at every depth*, so it also swallowed ordinary content — a checkout of the kanibako
  source tree itself being the obvious case — with no message. The legacy marker names are gone from
  both the copy filter and the standalone-root artifact list; the box's own metadata directory is
  still excluded, and the in-box `.kanibako` runtime root is a guest path underneath it and was never
  what these names protected. Such directories are now copied and consolidated as ordinary user
  content.

- **`kanibako workset share list --effective` says what a launch would actually mount, instead of
  listing every declaration.** It resolved each share the way a launch does and then stopped, so the
  mask arm, path containment and the collision rows were never applied: a working set that also
  declared `workset.masks` over a share's destination listed that share as a live mount while the box
  received nothing there, at rc 0 and with no message. The listing now runs the launch's own collapse.
  A share the box receives prints as `source -> dest [mode]` exactly as before; one that a mask or
  another binding swallows keeps its row and gains the reason it produces no mount — a row that simply
  vanished would be the same silent answer in a new place. If the working set's own declarations
  collide, `--effective` now exits 1 with the refusal a launch gives, introduced by a line saying that
  is why it cannot answer.
- **`kanibako.cfg` holds bootstrap paths and nothing else, and `kanibako init` writes it
  empty.** It used to be created with three tables — the six `config.*` bootstrap paths, six
  `system.*` paths, and `box.image` / `box.share_images` — every value of which is already a built-in
  default, so the file was a fourth copy of things the code, the defaults table and the manifest each
  declare. Worse, two of those tables were *read back* as settings: a `system:` table there reached
  every resolved host path, and a `box:` table entered the cascade. A setting written into that file
  now does nothing; only `config.*` is read from it. Defaults are unchanged, so a store that never
  edited the file resolves every path exactly as before.

- **`system.setup_completed` moved to the global settings file** — `<data>/global/settings.yaml`,
  beside `system.agent`, which is where a `system.*` settings key belongs. `kanibako setup` writes it
  there, and `system get` / `set` / `reset` all name that file. A marker left in the old location is
  not read: kanibako reports that setup has not run, prints its usual one-line nudge, and otherwise
  works normally — re-running `kanibako setup` records it in the new place.

- **`box show --effective` shows each abstract declaration beside the binding it derives, instead of
  `(binding derivations temporarily unavailable)`.** The `common`, `caches` and `seeded` half of the
  block had been disabled since the declaration/delivery pairing was routed through a stub. It now
  prints the declaration and, under it, what the box actually receives — ending `(mount)` or `(copy)`,
  or naming why there is neither: a mask covering the destination, a sweep above it, or a collision
  the declaration lost. Exit codes are unchanged.
  The distinction that makes the line trustworthy is that it reports what the box **receives**, not
  what was declared: a declaration whose binding is masked or swept now says so, where an earlier
  attempt at this display would have reported a mount that does not exist. What it still cannot do is
  name the *key* of the mask that covered a destination — only the destination itself.

- **A workset-tier `box.enable_vault` reaches the boxes in that workset.** `kanibako workset create
  --no-vault NAME` wrote the setting and nothing read it back, so boxes in that workset kept their
  vault: the flag had no effect on anything it was meant to affect. Both named and default-mode
  worksets now resolve it as an overridable default, so a box that sets its own value still wins.
  Nothing changes unless a workset explicitly carries `box.enable_vault: false` — an absent file, a
  workset with no `box` table, or the key set to `true` all behave exactly as before. A value
  inherited from the workset is **not** written into the box's own settings file, so later workset
  edits keep reaching it. The same holds for `box convert`, `box move` and `box duplicate`: they carry
  a box's own settings, never a default it was merely inheriting — so a box that leaves a workset
  leaves that workset's defaults behind, and one that stays keeps resolving them.

- **The Claude status line reports context from exact token counts instead of a rounded percentage,
  and prints `—` when it has no reading yet.** It derived used tokens from the integer
  `used_percentage`, so at a 1M window — where each 1% is 10,000 tokens — the figure was rounded to
  the nearest 10k; it then added a 3,000-token compaction buffer that does not apply when
  auto-compaction is off. With no usage data yet it printed that constant as `3k`, indistinguishable
  from a real reading. It now sums the three input-side fields the harness already supplies
  (`input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`), which is exact, and
  renders `—` until there is something to report.

- **`kanibako setup` stops when settings will not resolve, instead of naming a wrong cause and
  finishing at rc 0 — and `system diagnose`, `rig diagnose` and `kanibako code` report the refusal
  they were swallowing.** Five places resolved settings inside a catch-all that reported every
  failure as something else. The costly one was `setup`: against the closed-keyspace refusal of an
  undeclared key it answered `Cannot check (configuration not initialized yet)` — the inverse of
  the truth, since the configuration is initialized and is the broken thing — promised a rig pull
  that would not happen, ran on through the agent write and the template refresh, and closed with
  `Setup Complete` / `You're ready to go!` at **rc 0** over a store no command could resolve. It
  also wrote the `setup_completed` marker, which is the thing that lifts the upgrade gate written
  to block exactly such a store. **`setup` now stops at Step 3 and exits 1, having written
  nothing**: no system agent, no template refresh, no marker. `system diagnose` and `rig diagnose`
  print the refusal under a `[!!]` row in place of `cannot check (not configured)`, still at rc 0
  like every other failed check. `kanibako code` warns at the default log level that VS Code will
  attach without the box's workspace folder or agent extension, and still launches, rc 0 unchanged.
  The `Storage` and `Journal` rows report the same way, and their trigger is wider than a settings
  refusal: a config file that is not valid YAML raised an error naming the file and the cure, and
  both rows printed `cannot check` over it. A single malformed `kanibako.cfg` could produce
  one honest line and two bland ones in a single run.
  Only errors kanibako raises deliberately — the ones whose text is already written for a user —
  are reported this way; an unforeseen failure still produces the old `cannot check` line, and
  `setup` still runs on past it to its summary. See [MIGRATION.md](MIGRATION.md) §
  *`kanibako setup` stops at a settings error instead of finishing, and the diagnostics name it*.

- **A reserved name in a settings file is refused on one line instead of crashing with a Python
  traceback.** A file containing `box: get:` — or `items:`, or any other name the settings store
  reserves because a real attribute already answers to it, at any tier — was refused by the store
  exactly as intended, and then escaped every handler in the CLI, because the exception it raised
  was not part of the error hierarchy kanibako catches. What the user got was a stack trace. It now
  exits 1 with the refusal alone: `Error: key 'get' is reserved: it would shadow a real attribute
  on the settings store. Reserved names: [...]`, the full list included so the name can be
  recognized rather than guessed at. **The refusal also names the file that carries the name**, as
  `(in settings file <path>)` after the reason, so a name reserved in one of several files in the
  cascade does not have to be hunted for. The same address is now appended to every refusal the
  settings parse raises — a retired entry shape, a bare relative path, a wrong number of arguments —
  at every tier that reads a file, including agent files and a `pref:` table.

- **`box get` and `workset get` say what `transform_settings` is, instead of denying the key
  exists.** It is a declared agent leaf, but a table-valued one, and §2a admits only scalars at a
  file scope — so there is no bare spelling for it there. The refusal said `'transform_settings' is
  not a declared namespace`, which is true of the token and misleading about the key, and then
  prescribed hand-editing the entry out of a settings file where it is legitimate one scope up. It
  now names the shape and where the value lives: `read it at the agent noun: kanibako agent get
  <agent> transform_settings`. No value was ever returned at that spelling and none is now; the
  exit code is unchanged.

- **A binding sourced at `@system.channels.broadcast` produces a mount.** Five `system.channels.*`
  leaves are declared and the launch floor supplied four, so that one resolved to nothing: a
  `set` was accepted, `get` read it back, and no mount appeared — no warning, rc 0.
  The floor is now derived from the declared system path defaults rather than listed by hand, so a
  leaf cannot go missing this way again.

- **`kanibako workset share list --effective` shows bindings sourced at a `system.channels.*` key.**
  It carried none of them, so a binding that mounts correctly at launch printed nothing at all — the
  display was wrong about live mounts, not only about the broken key. Both the launch and the
  display now read one shared builder.

- **`box move` and `box convert` relocate a repointed channel partition instead of the default
  one.** If either workset repointed `workset.channels.mailboxes` or `.share_global`, the relocation
  moved the default directory while the box was already mounted at the repointed address, so mail
  was left behind. Each side's own workset root is now used. If a channel key cannot be resolved the
  step warns and skips rather than aborting: the files have already moved by then, so the
  alternative is a half-completed operation. Exit codes are unchanged.

- **`kanibako code` says so when it cannot write VS Code's attached-container config, instead of
  attaching silently without it.** If the config home was unwritable — a read-only or full
  directory — the write failed inside a catch-all that reported it at debug level only, so at the
  default level nothing was printed: VS Code opened without the box's workspace folder and without
  its agent extension, and the cause was visible only under `-v`. It now warns at the default level,
  naming both the consequence and the underlying error with its path, and still launches at rc 0.
  Both legs behave the same way, including `--remote`, which writes the *local* config home keyed by
  the remote box's image and so fails and recovers identically.

- **Refusal messages for a settings key that is not a key no longer invent a trailing dot, and no
  longer offer a list of leaves from the wrong tier.** Asking about a namespace — `box`, `meta.box`,
  `agent.<name>` — answered as though you had named a key and mistyped it: `kanibako box set
  box=…` replied `'box.' is not a declared box key`, quoting a `box.` that you never wrote and that
  cannot exist. Interior paths deeper than one segment were worse: `meta.box.agent.auth` was told
  `'auth' is not a declared agent key` and handed the agent-scope leaf list, which does not contain
  and cannot contain `auth`, so the message pointed at the wrong tier entirely. The validator now
  distinguishes a namespace from an undeclared key rather than collapsing both into "not a key", and
  says which it is: `'box' names the box scope, which is a namespace, not a key`. Seventy-four
  messages changed. **No key changed status** — every path that was accepted is still accepted and
  every path that was refused is still refused, verified by replaying both the old and new validator
  over every declared key, every proper prefix, and a cross-product of category tokens, reserved
  names and fabrications; only the wording of refusals moved.

- **A `synced` copy declared under a mask now stops the launch with an error naming it, instead of
  being silently dropped.** The settings spec gives a `synced` copy exactly two refusals — a mask
  that is a **parent** of the destination, and a copy of a **directory** at a mask's own point — and
  both were implemented as a log warning followed by a skip. In practice a `synced` row is usually a
  credential, so the effect was a box that started perfectly and then failed to authenticate inside
  the agent, with nothing anywhere naming the configuration that caused it; the warning went to a
  log the user had no reason to read. Both are now errors, raised before any `synced` row is copied,
  so a refused declaration leaves nothing half-delivered — and each one names the destination you
  declared, the mask covering it, and the cure. This applies to `create` as well as to every launch.
  ⚠️ **If you have a `synced` entry sitting under a `masks` entry, the box will now refuse to start
  until you move the copy out of the mask or drop the mask.** It was never being delivered.
  Unchanged, and deliberately: a copy of a **file** at a mask's own point is still accepted and
  replaces the mask, and the three cases the spec does *not* call refusals — a destination no
  binding covers, a destination inside a read-only binding, and a source file that does not exist —
  still warn and skip exactly as before.

- **The eleven `system.*` path settings — `template`, `canon`, `backup`, `cache`, `runtime`,
  `channelroot` and the five `channels.*` type-roots — are settable from the CLI again.**
  `kanibako system set system.template=…` answered *"'system.template' is a structural config key
  and cannot be set from the CLI"* and sent you to hand-edit `kanibako.cfg`. These are not
  structural config keys: they are ordinary Layer-2 settings keys, and the two keys named in the
  same breath as `system.template` in the settings spec — `workset.vault_ro` and
  `agent.<agent>.canon` — always set fine, which is what made the refusal look like a rule rather
  than the mistake it was. The refusal came from a family membership test that swept the whole
  system path table in with the genuinely file-only `config.*` bootstrap keys. All eleven now route
  exactly like their `workset.*` twins: a set lands in the `system:` table of the system settings
  file, `get` reads it back from the same place, `reset` clears it and names what becomes effective,
  and the value gets the identical set-time resolution check — a dangling `@`-reference is refused
  with the same message `workset.vault_ro` gives. Repointing the handbook root with
  `system set system.canon=…`, which the settings documentation has always described as available,
  works for the first time.

- **…and those same eleven repoints now actually move the directories they name.** Making them
  settable was only half the repair. `kanibako system set system.canon=/srv/canon` stored the value
  and the launch cascade honored it — binds, seeds and `show --effective` all moved — but the
  host-side path resolver read the bootstrap config file *only*, so every part of kanibako that
  asks for "the canon root" directly kept handing back the default. A `system.template` repoint did
  not move the seed source; a `system.channelroot` repoint did not move the channel tree. The set
  was accepted, persisted, and half-effective, and nothing said so — which is worse than the
  refusal it replaced, because a refusal at least tells you it did not work. The resolver now reads
  the system settings file as the top layer, so a repoint reaches both halves, and derived keys
  follow it (repointing `channelroot` moves all five `channels.*` type-roots with it). Values
  hand-written into `kanibako.cfg`'s `system:` table still work and still sit underneath, as
  the floor they always were.

- **All six `workset.channels.*` settings now do what setting them says they do — three of them did
  nothing at all.** The workset channel family declares `common`, `chat`, `share`, `broadcast`,
  `mailboxes` and `share_global`, and kanibako was reading none of them: it took the resolved
  `workset.channelroot` and joined the directory names on by hand. Because those joins *are* each
  key's documented default, everything looked right until you changed one.
  `broadcast`, `mailboxes` and `share_global` had no reader whatsoever — a set was accepted, the
  value was written to `workset.yaml`, `workset get` read it straight back, and not one byte moved.
  `mailboxes` was the one that could actually mislead you: repointing it looked for all the world
  like you had relocated your box's own inbox, and `~/channels/inbox` stayed exactly where it was.
  `chat` and `share` were worse in a quieter way, because half of kanibako honored them: the
  `~/channels/workset/chat` mount followed your override while the launch kept creating and
  rotating `general.md` and `broadcast.md` in the *old* directory — which is mounted nowhere. A box
  whose workset repointed `chat` therefore had an empty `~/channels/workset/chat`, and a growing
  pile of chat logs on the host that nothing could read. ⚠️ **If you repointed `workset.channels.chat`,
  your existing logs are in `<channelroot>/chat` and will not be picked up automatically — move
  them into the directory the key names.** Every leaf is now resolved through its own key, in the
  one place the workset directory keys have always been resolved, so a repoint reaches the mount,
  the seeded log files, and the `meta.box.inbox` / `meta.box.share_global` / `meta.box.share_workset`
  addresses together. `workset.channelroot` is now a value the launch resolves too: it carried a
  documented default that nothing supplied, so a settings file could reference `@workset.channelroot`
  and get nothing back. See [MIGRATION.md](MIGRATION.md) § *The six `workset.channels.*` keys
  are read, and three of them did nothing before*.

- **The any-agent defaults `template`, `canon`, `run_args` and `transform` are settable, and the
  refusal that pointed at them stopped lying.** Six agent behavior keys were settable by their bare
  names — `model`, `access`, `endpoint`, `bootstrap`, `allow_helpers`, `continue_mode` — and the
  rest of the declared set was not, though the settings spec declares all of them alike. Typing the
  full `agent.default.template` got you a refusal saying *"set the any-agent default with the bare
  key (e.g. 'template')"*, and `template` then answered `unknown config key`: a cure that prescribed
  a command that fails. `run_args` and `transform` had no working spelling at all. All four take a
  set now, at the bare name, exactly as `model` always has, and the per-agent forms
  (`agent.<agent>.run_args`, `agent.<agent>.transform`) work too. The settable surface is derived
  from the declared key list rather than hand-listed beside it, so it cannot fall behind again.
  `transform_settings` is the one member that stays unwritable from the command line — its value is
  a table, not a scalar — but it is now refused by name, explaining the shape and pointing at the
  settings file, instead of being denied as a key that does not exist. ⚠️ That refusal also closed a
  second door: `kanibako box set pref.agent.<agent>.transform_settings=…` used to be accepted, and a
  pref is installed at its target during resolution, so it delivered a plain string where the
  harness expects a map. It is refused now with the same explanation. If you already have one stored
  in a box or workset settings file, remove it — it was never going to work.

- **`system.setup_completed` is settable and resettable, as the settings spec has always said it
  is.** The setup version marker is described in the spec as persisting and user-resettable, and
  every verb refused it: *"'system.setup_completed' is a structural config key and cannot be set
  from the CLI"*, with advice to hand-edit `kanibako.cfg` instead. Hand-editing that file is
  exactly what the CLI now does for you — the same table, the same absence of validation — so the
  refusal bought no safety; it only withheld `reset`, which is the supported way back to *"setup has
  never run"*. `get` was refused too, so a value you could see in the file could not be read by the
  tool that stores it. All three verbs work now and all three name the same table, which is the one
  the setup staleness gate reads. ⚠️ Setting a marker newer than your installed kanibako will make
  the next command stop and tell you to upgrade or re-run `kanibako setup`; that was already true of
  a hand-edit.

- **`set box_image=…` wrote a different file than `set box.image=…`, and `get` refused the spelling
  both of them had just stored.** Every underscore-joined form of a routed key — `box_image`,
  `box_enable_vault`, `system_agent`, `workset_channels_broadcast` — was accepted by `set` and
  `reset` as a second spelling of the dotted key. It was never a declared key, and no other verb
  served it: `get` answered `unknown config key: box_image` for the exact string a successful `set`
  had printed back at you, because the confirmation echoed the undeclared form rather than the one
  you typed. The two spellings also disagreed about *where the value went*. The rule that picks the
  destination file reads the scope off the key as typed, and `box_image`'s first dotted segment is
  the whole string — so the flat form landed in the `[box]` table of `kanibako.cfg`, the
  bootstrap floor beneath every tier, while `box.image` landed in the system settings tier above
  it. Picking a spelling silently picked a precedence, and neither spelling said so. The keyspace
  is closed and a key has exactly one spelling: the flat form is gone from every verb and is
  refused by name like any other key that does not exist, the destination rule can no longer fall
  through to a second file, and `set`/`reset` confirmations name the dotted key you can retype.
  Only the CLI spelling changed — nothing about stored files, the `[box]` table `setup` writes, or
  the cascade moved.

- **Writing a workset directory key the way the documentation spells it created a directory called
  `@meta.workset.path`.** Settings files store their entries unresolved — `@`-references, `$XDG_*`
  and `~` are kept verbatim and resolved per launch — and the shipped default for all five workset
  directory keys (`workset.workspaces`, `boxes`, `logs`, `channelroot`, `registry`) is written
  `@meta.workset.path/<name>`. But the code that reads those keys outside a launch, to find your
  workset and lay out its tree, expanded only `~`: a copy of the documented default put your box
  store in a literal directory named `@meta.workset.path`, and `$XDG_DATA_HOME/worksets` landed in
  one named `$XDG_DATA_HOME`. Because a launch resolved the same key correctly, the two disagreed
  about where a workset's boxes lived. All five keys now resolve through one route that shares the
  launch grammar, so `@meta.workset.path`, `$XDG_*` and `~` mean the same thing on both sides. That
  route runs before the launch snapshot exists, so `@meta.workset.path` — the workset's own root,
  and the anchor of every one of those defaults — is the only reference it can resolve; any other
  one is now refused by name, quoting the value and the file it came from, rather than becoming a
  directory.

- **A standalone project never received its workset handbook chapter.** `workset.canon` is declared
  uniform in every mode — a lone box has a workset tier exactly as a named workset does — but the
  directory that supplies it was only ever created on the `workset create` path, so a standalone root
  had no `canon/handbook` and the chapter bind was silently omitted. Standalone roots are stamped now,
  and stamped with the canon half only: a workset template seeds *future* boxes, and a standalone root
  will never have a second one, so no `template/` directory is created there. The chapter is stamped
  where `workset.canon` resolves to rather than at a literal `canon/` — a standalone root is a
  directory you already had, so it can already carry a `workset.yaml` that repoints the key, and a
  chapter stamped anywhere else is one the bind never reads. `workset.template` is resolved the same
  way on the `workset create` path.

- **A workset that repointed `workset.boxes` or `workset.logs` stopped being recognized as a
  workset at all.** The ancestor walk identifies a named workset root by the directories it is made
  of, but it tested three of those four against hardcoded names rather than against the keys that
  declare them — so repointing `workset.boxes` or `workset.logs` moved the real directory while
  detection went on looking for `boxes/` and `logs/`, found nothing, and resolved the root as an
  ordinary primary-mode directory. Only `workset.workspaces` was resolved correctly. All three are
  resolved now: the walk reads the root's `workset.yaml` when one is present and falls back to the
  declared defaults when it is not, so detection uses the layout you configured without ever
  depending on that file existing. `vault/` remains a fixed name, deliberately — no key names it;
  it is only the default parent of `workset.vault_ro` and `workset.vault_rw`.
  ⚑ Known gap, unchanged by this fix: a repointed `workset.boxes` root is now found, but box trees
  are still created under `<root>/boxes`. Repointing that key is not yet safe end-to-end.

- **`workset create --no-vault` did nothing, and `--image` discarded the rest of the `box:` table.**
  The optional write at the end of `workset create` put `enable_vault` at the top level of the
  workset file, while the code that reads it looks at `box.enable_vault` — so the flag was recorded
  where nothing would ever find it. It is now written where the reader looks. `--image` assigned the
  whole `box:` table rather than setting `box.image` inside it, discarding any other `box.*` key
  already in the file; it now merges.
  ⚑ Known gap, unchanged by this fix: a box **inside a named workset** still will not see
  `box.enable_vault` from its workset file — that resolver reads the box tier only, by design — so
  `--no-vault` takes effect for a standalone project and not yet for a named workset member.
  ⚑ Both values were also top-level keys in a workset-tier file that are not scope names, so they
  were carried into the merged settings snapshot as undeclared keys.
  ⚠️ **`workset create --standalone` is now REFUSED (exit 1), where it used to be accepted.** Its
  only action was writing a top-level `standalone: true` that nothing has ever read; that write is
  gone rather than replaced, because no declared key expresses "this workset's boxes default to
  standalone mode" — nor could one, since a box's mode is detected from its own directory and never
  stored. What the flag asked for does not exist either: a standalone box's workset root *is* its
  project directory and its workset partition is `__STANDALONE__`, so it belongs to no working set
  and a working set cannot have standalone members. The flag stays declared, so the refusal names it
  and hands back `kanibako box create --standalone [path]` rather than argparse's bare "unrecognized
  arguments"; `--help` says the same. A flag that is meaningless for a command is a user error, not
  a silent no-op — the same rule the blanket `--agent` / `--box` flags already follow.

- **Disconnecting an in-tree workset box left its membership row behind, and the orphan then locked
  that workspace out of its own workset.** `workset disconnect` dropped the `boxes:` row only when
  the recorded path was OUTSIDE the workset root. For a box living in the workset's own
  `workspaces/` tree the row survived the disconnect, so the box went on appearing in
  `workset info` and `kanibako list` as a member of a workset it had left — and because a workspace
  path maps to exactly one box name, nothing could register that directory again under any name.
  Hand-editing `registry.yaml` was the only way out. The drop is unconditional now.

- **Connecting a directory inside a workset recorded a path the box never ran on.** `workset
  connect <dir-inside-the-workset>` creates the box's real workspace at `workspaces/<name>` and
  runs it there, but recorded the directory you named instead. `workset info` and `box info` then
  reported that directory as the project path, and the registry held two different paths for one
  box. An in-tree member's row now records `workspaces/<name>`; an external connect records the
  external directory, unchanged.

- **A key the launch path writes on every resolve was not recognized as declared.**
  `meta.box.agent.*` is the read-only mirror of the effective agent subtree, and it carries an
  `auth.*` sub-namespace the agent scope itself does not have — `meta.box.agent.auth.share_support`
  is its own declared row, mirroring the plugin-set capability on the `meta.agent` tier. Key
  validation had no branch for it, so it fell through to the agent-tail rule, which judged it
  against the wrong declared set. An undeclared leaf under that namespace now refuses by name and
  lists the leaves that are declared, and the declared one is accepted where the launch path
  materializes it.

- **A `box: agent:` table left in a settings file is now refused by name, instead of being
  silently discarded.** `box.agent` was retired in 1.8.0 in two different senses — as a scalar it
  was the old agent-*selection* key (`box.crab` → `box.agent` → `box.agent_name`), and as a table
  it was the settable *mirror* of an agent's settings. The write verbs refuse both, but a file
  that already carried one was simply inert: the box launched on whatever the cascade resolved,
  and nothing said the stored intent had been dropped. `box.agent` joins the retired spellings
  that are refused at launch, alongside `box.agent_name` and `system.default_agent`. Which
  refusal you get is decided by the value's shape, because the two retirements have different
  cures — a scalar points at `pref.system.agent`, a table at `pref.agent.<agent>.<key>`, with
  your own stored keys and values interpolated so each line is copy-pasteable. Boxes that carry
  the table have been running the agent's untweaked settings all along; see `MIGRATION.md`
  § *Settings keys renamed or retired*.

- **`box set box.agent.<key>` now always says the key is retired, instead of sometimes
  complaining about its value first.** `box.agent.<key>` — the settable box-scoped mirror of an
  agent's settings — was retired in 1.8.0, and the refusal names the replacement
  (`pref.agent.<agent>.<key>`). But the set-time resolution probe, which checks that a value's
  `@`-references and `$`-variables actually resolve, ran *before* that refusal. So
  `kanibako box set box.agent.model=@some.missing.key` reported the dangling reference and said
  nothing about the key being retired, sending you off to fix a value on a key that no longer
  exists. The retirement is now checked in the same preamble as the other retired spellings, ahead
  of anything that looks at the value. Nothing was ever written to your settings file in either
  case; only the message changes.

- **A production promote now refuses to publish a package whose version PyPI already serves with
  different content**, instead of letting `skip-existing` drop the upload in silence. That mattered
  most for `kanibako-agent-goose` and `kanibako-agent-codex`, which version independently of the
  release train: a promote rebuilds them at whatever their own `pyproject.toml` says, so content
  that moved without a bump was uploaded, silently skipped, and PyPI kept serving the **old** wheel
  under a release claiming the new files. That is the failure that shipped retired-key plugin wheels
  once already. The check had run on the `dev` and single-agent publish paths since; the `promote`
  job — the only path that reaches production PyPI — did not run it, and now does, before the
  upload. A test asserts the rule rather than the arrangement: every job in the workflow that
  uploads to PyPI must run the check first, so a new publishing job that forgets it fails on the day
  it lands.
- **A manual dispatch can no longer trigger the production promote.** The `promote` job gated on the
  ref shape alone, so dispatching `release.yml` at a bare `v<ver>` tag ran the production publish —
  the dispatch path exists for a branch (dev) or an rc tag (rc), and neither of those is a promote.
  The job now requires a `push` event as well, so **pushing the tag is the only way to promote**,
  which is what the pipeline's one-tag-drives-a-release model already claimed. It was previously
  documented as a pitfall in `docs/RELEASING.md` rather than prevented.
- **A prerelease tag can no longer reach production PyPI.** The `promote` job's guard excluded only
  `-rc`, so a `v1.8.0-dev2`, `-beta` or `-alpha` tag satisfied it: the job started, claimed the
  production publishing environment, and was rejected only afterwards by its own tag-shape check.
  The guard now excludes every hyphenated tag, which is exactly the shape that check enforces, so
  the case cannot arise at all.
- **Development version numbers count published cuts, not workflow runs.** The `dev` job stamped
  `<base>.dev<run_number>`, and that counter increments on every run of the release workflow —
  including build-only validations that upload nothing. The second development cut of 1.8.0 was
  therefore published as `1.8.0.dev98`. The number is now one past the highest `<base>.devN` already
  on PyPI, with a floor of 100 so it stays above the run-number-era versions; if PyPI cannot be
  reached the job fails rather than guessing a number.

- **Edited directives now reach a running box, instead of waiting for the next box start.** The
  flattened instruction file (`~/.claude/CLAUDE.md`, `~/.codex/AGENTS.md`,
  `~/.config/goose/.additionalContext.md`) was written once per agent launch, so any directive source
  you edited mid-session left that file **stale and silent** — nothing announced it, and the agent
  kept reading the older text. The flattener now records a manifest of every file it collected
  (content hashes, plus the paths an import *failed* to resolve), and the box supervisor re-flattens
  when any of them changes — including when a previously missing file appears. Writes are atomic, so
  a harness never reads a half-written instruction file, and an identical render does not rewrite it.
  A file you edited by hand is left alone rather than clobbered.

- **A settings file that is not valid YAML is refused on one line instead of crashing.** Every
  config document kanibako reads went through one loader, and that loader let the parser's own
  exception escape — so a stray tab, an unclosed quote or a mis-indented block in any settings file,
  at any tier, produced a Python traceback with the parse error buried in it and no indication of
  *which* file was at fault. The loader now catches the parse failure where it happens, which is the
  one place that knows the filename, and raises kanibako's own error: `the config file <path> is not
  valid YAML: <the parser's complaint>. Fix or remove the file, then retry.` — one line, exit 1.
  It reaches every command that reads settings, and it is what lets `system diagnose`'s `Storage` and
  `Journal` rows report a malformed `kanibako.cfg` instead of shrugging (see the `setup`
  entry above).

- **The missing-vault warning names the vault, not the directory above it.** A box with
  `box.enable_vault` on but no vault directory on disk still launches, and says so — but the
  `(expected at …)` path it printed was the vault's *parent*, so following the advice created a
  directory one level up from where kanibako looks and the warning came back on the next launch.
  It names `box.enable_vault`'s own read-write vault path now, which is the directory to create.
  Advisory as before: nothing fails, and `box.enable_vault=false` still silences it.

- **`config.journal`, `workset.workspaces` and `workset.channelroot` are keys the CLI recognizes.**
  All three are declared, resolved and used, and all three answered `Error: unknown config key` —
  values kanibako reads at every launch that the tool storing them could not name.
  `config.journal` now reads back like its five `config.*` siblings (`kanibako system get
  config.journal` prints the resolved lifecycle-journal path; `set` and `reset` refuse it with the
  same bootstrap-file message the rest of Layer 1 gets, because that file is edited by hand).
  `workset.workspaces` and `workset.channelroot` are ordinary settable workset keys —
  `kanibako workset get <workset> workset.workspaces` answers, and `workset set` writes. What each
  of them *does* once set is covered by the entries above on the workset directory keys and the
  `workset.channels.*` family; this is the half that made them addressable at all.

- **One broken agent plugin could make the entire CLI unusable, including the command that fixes
  it.** Agent adapters are discovered by importing every registered plugin, and that import was
  unguarded. A plugin built against a different version of kanibako raises `ImportError` from its own
  module body, and that escaped discovery as a raw traceback — killing whatever command you ran, even
  though you weren't using that agent, because resolving *which* agent to launch enumerates all of
  them. `kanibako setup` uses the same discovery, so the documented cure died the same way and
  editing installed files by hand was the only way back in. A plugin that fails to load is now
  reported by name on standard error, with what still works and what to do about it, and then
  skipped. Every other agent keeps working. The fallback module scan's import already tolerated a
  failing plugin; the main one now matches it. The scan's package walk did not: a package raising
  anything but `ImportError` at import (a published goose refusing its bare `$GUEST_HOME`, say)
  printed the SKIPPED warning, then killed the command; it now skips those too.

- **`kanibako-agent-goose` and `kanibako-agent-codex` are now 0.6.0; older ones are
  refused.** Their published `0.3.0` packages predate the `access_realization` and top-level `env:`
  changes, so the current kanibako cannot load them — it refuses them by name, which is correct but
  left no version to upgrade *to*, since `0.3.0` was the newest published. Both were republished at
  `0.4.0`, and again at `0.5.0` when their plugin code and seeded canon changed further. Neither
  `0.5.0` loads here, so both moved to `0.6.0`: codex's calls a replaced probe helper and fails
  to import, and goose's defaults spell `$GUEST_HOME` bare; goose's plugin code, defaults, and
  seeded canon changed since. The meta package requires the current pair. **If you installed
  the meta package and saw errors about `safe_bypass`, `container_env`, or `BindDefault`, upgrading
  is the fix.**
  Unlike the CLI and the Claude plugin, these two are **not** stamped with the release train — they
  carry their own version, so a change to either has to be published under a new number or it cannot
  ship at all. The release now refuses to build when their content has moved and the version has
  not, rather than uploading under the old number and silently keeping the old files.

- **Installing a pre-release of the meta package could pull an older Claude plugin than the one it
  was built with.** The meta pins the CLI to the exact version it shipped with, so the two can never
  be mixed while PyPI's index catches up — but `kanibako-agent-claude`, which is released from the
  same version stamp, was left as a range. Python's version ordering puts a release candidate *above*
  a development build, so installing a `.dev` meta resolved the Claude plugin to an older published
  `rc` and paired it with a CLI it was never built against, producing an `ImportError` on a
  completely clean install. Both halves of the stamped set are now pinned together. The goose and
  codex plugins keep their ranges, because they genuinely are released on their own schedule.

- **A box could come up at a bare shell prompt instead of starting its agent, and nothing said
  why.** PID 1 of an agent box checks that it can import the supervisor before running it, and falls
  back to a plain shell keep-alive if it cannot — insurance for an older image that ships no
  supervisor. That check ran exactly once, at the busiest moment of a box's startup, and discarded
  the reason it failed. So a transient failure produced a box sitting at a shell with the agent
  never started, no explanation anywhere, and `kanibako start` still reporting success. The check
  now runs twice before giving up, records why it failed to `~/.kanibako/supervisor-fallback.log`
  inside the box, and announces the fallback on standard error, where `podman logs` will show it.
  The fallback itself is unchanged — a degraded box is still better than no box — but it can no
  longer happen silently.

- **A read-only directory anywhere in your vault could stop a box from starting at all.** Kanibako
  snapshots `vault/rw` before each launch and prunes the oldest snapshots to stay inside the
  retention limit. Deleting a directory requires write permission on the directory that contains
  it, so a read-only directory copied into the vault — a reference tree, an archived checkout,
  anything with its permissions preserved — produced a snapshot that could not be removed. Pruning
  raised `PermissionError` from inside the launch, and because that happens before the container is
  created, **the box could not be started until the offending directories were moved out by hand.**
  Pruning now widens directory permissions when, and only when, an ordinary removal has already
  failed, and a snapshot that still cannot be reclaimed is reported and skipped rather than
  canceling your launch. Housekeeping is no longer able to refuse to start a box.

- **Helper boxes inherited the director's browser endpoint by accident of timing.** With
  `--browser`, kanibako starts a headless browser sidecar and gives the box its address as
  `BROWSER_WS_ENDPOINT`. The helper hub had been handed the box's environment as a live reference a
  moment *before* that address was written, so the write reached back into it and every helper
  spawned afterwards carried the variable too — while a helper on a box whose sidecar failed to come
  up carried nothing, from the same code. The hub now takes its own copy of the environment when it
  starts, so a helper gets exactly the environment the box was described with and nothing that was
  added later. **If you were relying on helpers reaching the director's browser sidecar, they no
  longer do.**

- **Your own binds were mounted twice on any box with helpers or image sharing on.** kanibako
  resolves two small extra passes at launch — one for the helper socket and message log, one for the
  shared image store — and each of those passes read your whole settings cascade, not just its own
  two entries. Every `bindings.*`, `caches` and `common` destination you had declared was therefore
  emitted a second time, from unresolved rows: a duplicate `-v` for each, and a `masks` entry that
  should have hidden one of them was defeated, because the second emission never saw the mask.
  Each pass now emits **only the destinations it owns**; everything you declare is emitted once, from
  the one place that resolves it. Two mounts landing on one of those internal destinations (from
  your settings and from kanibako's own) is now refused by name rather than resolved silently — the
  same rule, and the same message, as everywhere else in 1.8.0. See
  [MIGRATION.md](MIGRATION.md) § *Mount collisions are now hard errors (a working config can
  start failing)*.

- **A settings key named for one of the store's own members was accepted, then unreadable.**
  `insert_segments` is a public method on the resolved store, and it was not a reserved leaf
  name — so `box.env.insert_segments` (and the like) was accepted and stored. Attribute reads
  returned the method rather than your value, because attribute lookup finds a real class member
  before it ever consults stored keys; the value survived only by subscript and looked simply
  absent everywhere else. `insert_segments` and `RESERVED_KEY_NAMES` now join the `dict` method
  names already refused at write time. **A key spelled either way is now refused by name instead
  of silently swallowed** — rename it.

- **Two reserved-key refusals gave a reason that was not true.** Both explained themselves as a
  clash with a `dict` method name. That was never the whole reason, and for the two names above
  it is simply wrong — neither is a `dict` method. The messages now state the actual rule: the
  name would shadow a real attribute on the store, and dunder names are the store's attribute
  space rather than key space.

- **A mask did not hide anything — it made the path read-only.** The tmpfs a `masks` entry mounts
  was emitted with podman's default `tmpcopyup`, which copies whatever already sits at the
  destination up into the fresh tmpfs. Everything that was there stayed plainly visible inside the
  box (read-only), which is the opposite of what a mask is for: a mask is a void, and there is
  nothing inside it. Masks are now mounted `notmpcopyup` and show empty. **This changes what an
  existing mask does at your next launch** — content you could read through a mask disappears. See
  [MIGRATION.md](MIGRATION.md) § *A mask now hides its path instead of making it read-only*.

- **A box with the vault disabled silently got no masks at all.** Turning the vault off
  (`box.enable_vault`) also discarded every `masks` entry the box declared — no tmpfs, no warning,
  nothing in the log — because the mask mounts were still emitted from inside the block that used to
  hold the vault's own mounts, back when the only mask was a single hardcoded tmpfs over
  `~/workspace/vault`. That mask was dropped and the vault's mounts moved out to the category
  resolver; only the wrapper stayed, gating an ordinary user key on an unrelated setting. A declared
  mask is now emitted regardless. **This changes what a vault-disabled box sees at your next
  launch** — a path you asked to hide, which has been readable all along, becomes empty. See
  [MIGRATION.md](MIGRATION.md) § *Masks now work in a box with the vault disabled*.

- **A `masks` list in a settings file was silently dropped.** `box.masks: ["~/secret"]` — the
  spelling v1.7.x used — reached the launch as a plain list, missed the shape guard that emits the
  tmpfs, and produced no mount and no message: the host path you had asked to hide stayed plainly
  readable inside the box. `masks` is a map keyed by box destination, so a list at `<scope>.masks`
  is now **refused by name**, printing the shape it should have been written in
  (`{box_dest: true}`). A category that vanishes without a word is the one outcome the closed
  keyspace forbids. The shipped defaults file no longer spells its own (empty) `masks` default as a
  list either. See
  [MIGRATION.md](MIGRATION.md) § *`masks` is a map keyed by destination; a list is refused*.

- **A blocked template seed blamed the wrong thing.** Seeding into the managed canon region
  (`canon/COLLECTION.md`, `canon/bible/…`, `canon/handbook/…`) is refused, but the refusal said the
  seeded content "would be silently invisible — never merged, never an error", which describes a
  file that quietly loses to a mount. That is not what happens: box create materializes that region
  root-owned, so the copy fails with `EACCES` and stops the create outright. The message now leads
  with the permission failure and keeps the shadowing as the secondary reason, so the cure you reach
  for matches the failure you actually hit.

- **A refused read said the key was "not settable" and told you to re-run setup.** `system get` on a
  structural config key answered with the wording for a write, then prescribed a write cure — for an
  operation that never attempted one. Each verb now states what it actually refused, and the read
  points at the config file holding the value instead of at `kanibako setup`. `reset` was borrowing
  the same wording and now states its own.

- **A category entry could not be read back when its destination contained a dot.**
  A `get` of `<scope>.<category>.<dest>` split the key on `.` to find where the value lives, so a
  real destination — `~/.cache/uv`, `~/.claude/plugins` — was cut apart mid-path and the read
  answered `(not set)` for an entry the launch mounts. Destinations are spelled guest-side now, so
  the dotted case is the common one. A destination is DATA: the key stops at the category and
  everything after it is one destination. This also makes good on the promise the refusal for these
  keys prints — *"Reading it back with `kanibako box get <box> …` still works."* — which until now
  held only for a destination with no dot in it.

- **`box show --effective` prescribed a command that does not work for undoing a suppression.** A
  suppressed entry was reported with *"Undo with 'reset pref.<…>.<dest>'"*; there is no way to
  address one entry of a dest-keyed key from the CLI, so that reset was refused. The line now names
  the edit instead: remove the entry from the `pref:` table of the settings file at the scope that
  set it. Which scope that is deliberately stays unnamed — the merged snapshot no longer records
  which file wrote the request, so naming one would be a guess.

- **The in-box helper client could hand a caller someone else's message.** `recv()` and the
  request path shared a receive buffer and a socket timeout, but only the request path locked
  them, so the concurrent send-and-receive the client is built for could return a peer's push
  where a response belonged. Locking alone would not have been enough: the hub multiplexes
  responses and peer pushes onto one socket, and a push is written by the sending box's own
  thread, so it can arrive between a request going out and its answer coming back. The socket
  now has a single owner that reads it and routes each message to the caller waiting for it.

- **`kanibako box info` named a cure that has not worked since v1.7.0.** For a directory with no
  box data it printed `Start a session with 'kanibako start', or create with:` — but the explicit
  create gate means a launch never materializes a box; it errors and points at `create`. The same
  branch also collapsed two different states, so a **registered** box whose directory had been
  deleted was told it *"has not been used with kanibako yet"* — false, and offering a cure that was
  correct only by accident for a primary box and **absent entirely** for a named one. `info` now
  defers that case to the launch refusal's own message, whose cure is already mode-dependent
  (`create` for a primary box, `workset disconnect` + `workset connect` for a named one), so `info`
  and a launch can never name different cures. The registered-box message now goes to stderr, where
  a refusal belongs; the exit code is unchanged (this branch has always exited 1). ⚑ **Standalone
  boxes are outside this fix's reach:** for them the box directory *is* the project root, so the
  refusal this defers to cannot trigger, and a standalone box in the broken state has no name for
  `info` to key on.

- **A broken standalone box was told to run a command that damaged the user's directory.** When a
  standalone box's `box_data/` is deleted the registry entry survives but the box resolves nameless,
  so a launch fell through to the generic "no box here" message — whose suggestion is built from the
  user's own spec. For a bare standalone name that produced `kanibako create <name>`, and running it
  created a directory *literally named* `<name>` in the current directory with a primary box inside.
  Two grammars, one token: `start` resolves a bare token as a name, `create` resolves it as a path.
  A launch at a broken standalone box now names the box, its root, the missing `box_data/`, and the
  actual two-step rebuild — `kanibako box rm <name> && kanibako create --standalone --name <name>
  <root>`. ⚑ `--name` preserves the box's kuid, channel address and every stored reference to it;
  the `rm` is safe here precisely because `box_data/` is already gone, so it drops the registry
  entry and touches nothing on disk.
- **`kanibako create` rebuilt part of a box and then refused, reporting that nothing had happened.**
  With the box directory present but its `home/` deleted, the resolver re-created and bootstrapped
  the home — and, for a standalone box, re-created the workspace directory — before `create` errored
  with `already initialized`. The message was false: a bare home with no seed, no canon skeleton, no
  agent config and no credentials had just been written. The refusal now happens before anything is
  materialized. Affects primary and standalone boxes alike.
- **The `orphaned project data` hint is gone.** It required a launch to be materializing a primary
  box, keyed on the box directory — which is exactly what the refusal added in this release (above)
  now rejects first, so the hint could no longer fire. ⚑ Not the v1.7.0 create gate: that one keys
  on *registration*, and a registered box whose directory was deleted still passed it. Orphan
  reporting remains on `kanibako box list`, which names `box remap` / `box rm`.

- **Reattaching to a running box no longer runs the whole launch preamble.** `kanibako start`
  against a box that is already up reattaches to it — but it used to first resolve the rig
  (**building or pulling an image**), settle the shadowing-flag persist, cache the image's login
  shell, check image freshness, spawn a throwaway container to probe the launch baseline, run the
  persona load-or-error pre-flight **including its network probe**, check box components, and write
  persona artifacts. None of it could affect the session being attached to. ⚑ The persona probe was
  the sharp edge: a **`REJECTED` verdict is a hard error**, so a token revoked since launch locked
  you out of a box whose agent was up and authenticated. A reattach now does only what it needs —
  refresh credentials, print the reconciled-config notice, attach — and the agent config is never
  rewritten under a live agent.
- **`--entrypoint` against a running box runs your command instead of being dropped.** It now execs
  as a second process in the box, per-run `-e` applied — the behavior `kanibako shell <box> -- cmd`
  already had ephemerally. Previously `start` defaulted to persistent whenever tmux was present, so
  the invocation reattached and the entrypoint was silently discarded. Same fix covers
  `kanibako shell --persistent <box> -- cmd`.
- **`kanibako shell --persistent <box>` gives you a shell, not the agent's session.** Against a box
  that is running an **agent** it attached to that agent's tmux session instead, because the
  box-shell resolution ran only on the path that creates a container. The shell is now resolved on
  the reattach too and exec'd into the live box as a second process. ⚑ Its image tier is read from
  the **running container's own image** (the reference it was created from), not from the configured
  rig — on this path the rig was never resolved, so it can name a different image than the box is
  actually running. Where that image cannot be read, the image tier is dropped rather than guessed:
  `box.shell` → `$KANIBAKO_SHELL` → `sh`. **A persistent no-agent box is unchanged and still
  reattaches**: its session already *is* your shell, so you get back the one you left running
  rather than a new one. (A box launched before agent stamping keeps the old behavior until its
  next restart.) Per-run `-e`/`--env` is applied to that shell, like any other second process in a
  live box; it stays refused at a no-agent box, which reattaches and would drop it.
- **A flag now works wherever you type it.** `kanibako box set <box> --null <key>` failed
  with `unrecognized arguments: <key>` — argparse groups positionals around the optionals
  between them, so a flag written *between* two positionals stranded everything after it
  and `--null` (and `--force`, `--box`, `--agent`) only worked before them. A pre-parse
  hoist now moves optionals (with their values, read from the parser's own action table)
  to the front on every subcommand whose positionals could be split; a `--` still ends
  flag parsing, and no previously-working invocation changed meaning across a
  thirty-thousand-case differential fuzz.
- **`kanibako agent set --null <key>` performed a silent read.** ⚑ Nothing to do on upgrade:
  `agent set` had no `--null` flag at all in 1.7.2, and this was already fixed by `v1.8.0-rc1`,
  so no released version ever behaved this way. The flag was advertised
  on the parser but never consulted, so the command fell through to its get path: it
  printed the current value and exited 0 without writing anything. It is now an explicit
  refusal naming both cures — `agent reset <agent> <key>` to clear the agent's own value,
  or `--null pref.agent.<agent>.<key>` from a box or workset to suppress what the agent
  declares. (Suppression at agent scope is not supported: the per-agent file is read back
  with every value coerced to a string, so a null there would return as the text `None`.)
- **`--null` help and messages now teach suppression.** The flag's help says that it
  SUPPRESSES an inherited value and that the sibling `reset` verb undoes it, with a
  per-verb example; messages that pointed at a non-existent `--reset` *flag* now name the
  `reset` verb, and suppressed-value messages point at `reset` at the scope that set the
  pref.
- **Persona boxes get their agent's shared directories.** A persona (`navigator+claude`)
  mounted NEITHER `~/.claude/plugins` NOR `~/.claude/cache`: the plugin declares those
  against its harness name while the resolver read them under the persona's node name, so
  nothing matched and the symlink shim pointing `agents/<persona>/common/…` at
  `agents/<harness>/common/…` had no consumer. They are now emitted under the active
  node. Bare (non-persona) agents are unaffected.
- **Per-agent credential paths no longer collapse into the workset auth root.** Three
  call sites quietly defaulted the per-agent credential path to none, which collapsed the
  per-agent credential directory into the workset auth root on exactly the commonest host
  shape; the path is now threaded as a required argument.
- **A standalone box could set a value and then not find it.** The pair of paths naming a
  box's settings file and its workset tier was one expression hand-spelled at seventeen
  sites, so `set` wrote the project root while half the readers looked elsewhere.
  The derivation is now one function — and the lifecycle verbs that each held their own
  copy each lost data for it: `convert` and `move` out of standalone copied the project
  root as if it were box metadata (a box setting landed in a file the destination never
  reads), and `duplicate` of a legacy standalone read only the new box tier and dropped
  values still stored at the root. Both now carry the box subtree through the one
  derivation.
- **`box extract` restored into a placeholder directory.** It used the
  `__unregistered__` placeholder as a literal destination; it now restores into the
  box's real metadata directory and registers it, with a true pre-flight name check
  (extract deletes its destination before copying, so a late collision was
  destroy-then-fail) that permits restoring a box into its own workspace.
- **A launch that exited before attach left the box up.** The exited-before-attach branch
  now tears the box down — a pre-existing gap this release's widened pre-attach window
  made deterministic.
- **A slow podman no longer aborts the whole test run.** Both module-scope podman probes
  in the e2e conftest documented a "not available" return on failure, but a subprocess
  *timeout* escaped instead — and since that module is collected by the plain unit run
  too, a merely slow podman took the entire job down before a single unit test ran.

## [1.7.2] - 2026-07-16

This release completes **Codex support inside VS Code and multi-shell boxes**:
mounted secrets now reach every in-box shell, and the in-box Codex configuration
is kept in sync with the active agent on every launch.

### Fixed

- **Secrets reach every in-box shell.** A configured `secret_path.<VAR>` (e.g. an
  API key) is now exported into every login shell in the box — the VS Code
  integrated terminal and the Codex panel's app-server, not just the supervised
  agent process — via an `/etc/profile.d` drop-in. Previously only the agent's own
  process saw the variable, so Codex launched from a panel or terminal failed to
  authenticate even though the secret was correctly mounted.

### Changed

- **The in-box Codex config is now a reconciled projection.** `~/.codex/config.toml`
  is reconciled to the resolved active agent on every launch: a persona writes its
  model provider; a bare (non-persona) Codex box wipes the managed
  `model`/`model_provider` selection back to stock. Your own unrelated config
  (extra `[model_providers.*]` tables, other keys) is preserved untouched.
  Previously a box switched from a persona back to bare Codex kept silently running
  the old persona's provider. Reattaching an already-running box now prints a note
  that Codex config changes take effect after a restart. Requires
  `kanibako-agent-codex >= 0.2.4`.
- **Codex `sandbox_mode` is a box invariant** (`danger-full-access`) — the box
  *is* the sandbox, and this stops the Codex panel's app-server from stalling on a
  nested sandbox. `bubblewrap` is now part of the universal image baseline.

VS Code integration and persona agents remain **experimental**; the in-box
graphical Codex panel is a known upstream limitation.

## [1.7.1] - 2026-07-13

This release completes **codex and goose persona support** — a persona pointed at
a third-party endpoint now resolves its provider on those harnesses instead of
coming up bare (the persona feature shipped experimentally in 1.7.0 was most
complete for claude only) — and hardens the box lifecycle and the foreground
box-exit terminal handling.

### Added

- **Codex persona support.** A codex persona now resolves its model provider:
  harness-aware persona resolution writes a `[model_providers.<node>]` block into
  the codex `config.toml` at launch, pointing codex at a third-party
  (self-hosted / OpenAI-compatible) endpoint using the OpenAI **responses** wire
  API. Previously a codex persona came up bare, with no provider wired. Requires
  the `kanibako-agent-codex` plugin ≥ 0.2.2.
- **Goose persona support.** A goose persona is now wired to its endpoint through
  Goose's built-in `openai` provider.
- **`kanibako register` (also `kanibako box register`).** A new verb to readopt a
  deregistered box, or register a standalone box that exists on disk but was never
  indexed. Registration is index-only — it never re-seeds or touches the box home
  — and refuses to clobber an active box that already owns the name or workspace.

### Changed

- **Box lifecycle hardening.** `kanibako rm` now deregisters the box (and can
  purge it by name); `kanibako create` refuses to run over a deregistered or
  orphaned box home instead of silently colliding with it; and deregistered boxes
  are surfaced in listings so they no longer silently vanish. Together with the
  new `register` verb (above) this closes the `rm → deregister → register`
  recovery loop.
- **Foreground box-exit terminal handling.** On a foreground box exit the host
  terminal is now restored — kanibako leaves the alternate screen, resets SGR
  attributes, and shows the cursor — so a TUI agent that died without cleaning up
  after itself no longer wedges your terminal. On a **clean** exit at an
  interactive tty the raw captured pane is suppressed (you already saw the agent's
  output live), but a **crashing** agent's captured logs are still surfaced so you
  can see why it died. Piped output / podman logs / CI (no tty) still receive the
  captured logs verbatim.
- **Instruction directives resolve their imports to full depth.** The launch-time
  directive flattener no longer caps how deep it follows imports; an import it
  cannot resolve now degrades to inert text rather than remaining a live directive.

### Fixed

- **`kanibako code --remote` error attribution.** Errors relayed from the remote
  host are now attributed to the remote host, rather than surfacing as if they
  were local failures.

### Removed

- **BREAKING: the `resource.*` config surface is removed.** The spec-dropped
  `resource.*` settable keys, their override helpers, and the resource-only
  `--local` set flag are gone; `set resource.*` / `--local` now error as an
  unknown key / flag. This surface only ever round-tripped through its own
  get/set/reset and was never read at launch, so no launch behavior changes — but
  any configuration that named `resource.*` keys no longer has a CLI surface (a
  pre-existing inert `resource_overrides` table is filtered out of `system show`).

## [1.7.0] - 2026-07-12

This release lands the **persona agents** feature (experimental) — running a named
identity/mind on top of an agent binary, optionally pointed at a third-party
endpoint — alongside a **credential-sharing rework** (boolean `group_auth` becomes
a three-tier global/workset/box sharing model) and a set of config-key renames and
clean breaks. It also completes a large behind-the-scenes settings/keyspace overhaul
(KeyStore storage, cascade assembly, and resolution/readiness) that is
equivalence-preserving for launches. Alongside these it adds **VS Code integration**
(`kanibako code`, experimental), **always-on boxes** with an in-box session
supervisor (background/`--detach` launches and reattach), and **private boxes**
(`kanibako create --private`) that receive no host credentials.

### Added

- **Persona agents (experimental, opt-in).** `--agent` now accepts a
  `persona+harness` grammar (e.g. `--agent navigator+claude`): a **persona** — a
  named identity/mind with its own agent store and `agent.<…>.*` keyspace slot —
  runs on a **harness** (the agent binary, e.g. `claude`). The harness is
  validated against installed agents; a persona reattaches and stops as a distinct
  node. A bare `--agent claude` is unchanged and **byte-for-byte identical** to
  before, so existing boxes are unaffected. Two new per-agent keys back the
  feature:
  - **`agent.<agent>.endpoint`** — an alternate harness base-URL (a sibling of
    `model`), delivered to the harness as its base-URL env var (for Claude,
    `ANTHROPIC_BASE_URL`). When set, kanibako **does not sync the host Anthropic
    OAuth credential** to that box (a fail-safe credential fork), so your Anthropic
    token is never sent to a third-party endpoint.
  - **`<scope>.secret_path.<VAR> = <host-path>`** (all four scopes; the persona
    bearer token uses `agent.<agent>.secret_path.ANTHROPIC_AUTH_TOKEN`) — the
    first-class **SECRET category**: delivers a host-file secret (e.g. a bearer
    token → `ANTHROPIC_AUTH_TOKEN`) into the box **arm's-length** — the host file is
    read-only bind-mounted to a fixed in-box location and exported in-box by a shim
    at agent start, so kanibako **never reads the secret value** (never into process
    memory, never onto the podman argv, never in the keystore / launch snapshot /
    any box file / logs — only the path pointer is stored). Resolves through the
    `system → workset → box → agent` cascade like any category. A
    missing/unreadable/empty file warns and leaves the var unset (fail-soft).
    *(Renamed from the rc0-rc2 `agent.<agent>.env_file.<VAR>`, which read the value
    into the container env — clean break, no alias.)*

  A persona shares the bare harness's plugins/cache (via a symlink shim into the
  harness store) rather than starting empty.

  **⚠️ Experimental — harness coverage.** Personas are **experimental** in this
  release, and coverage is uneven across harnesses. The path is most complete for
  the **claude** harness (the endpoint fork + secret-token delivery above);
  persona support for **goose** and **codex** is **not yet complete** — treat
  personas on those harnesses as early/incomplete and expect gaps. Bare
  `--agent claude` / `--agent goose` / `--agent codex` (no persona) is unaffected
  and stable.

  **⚠️ Known limitation.** The OAuth credential fork *skips syncing* but does
  **not scrub** a credential already seeded into a box. Converting an **existing**
  bare box into a persona (creating it bare, then `start --agent persona+harness`)
  can leave the real Anthropic token in a box pointed at a custom endpoint. **Only
  freshly created persona boxes are safe** — create the box as a persona from the
  start.

- **Streaming native pull progress.** The launch and `setup` image-pull paths now
  stream podman's layer-by-layer progress (matching `rig prep`), so a slow first
  pull no longer looks like a hang.
- **VS Code integration — `kanibako code`** *(experimental)*. Attach a local
  VS Code window to a box's running container (via the Dev Containers "Attach to
  Running Container" flow), with your chosen agent available in the integrated
  panel and the workspace opened at the project. `kanibako code --remote
  <ssh-host>` attaches a *local* VS Code to a box on a remote machine by
  tunneling the remote container socket over a single owned SSH connection.
  `kanibako system diagnose` gained VS Code host-prerequisite checks.
  **Experimental in this release:** kanibako does not yet enforce a single
  active agent per box — running the VS Code panel and a CLI agent on the same
  box at once silently forks the session; use one surface at a time (see
  README → VS Code Integration).
- **Always-on boxes and session persistence.** A box's agent now runs under a
  small in-box supervisor as PID-1, so the box's lifetime is decoupled from any
  one agent session. `kanibako start --detach` (alias `--background`) launches a
  box in the background and self-heals a crashed agent (resuming with
  `--continue` and a handoff marker); a foreground `kanibako start` still runs
  interactively and now exits with the agent's *true* exit code; reattach with
  `kanibako start` (a `tmux attach` under the hood). `kanibako start --warm-only`
  brings a box up with no CLI agent (for a VS Code panel to drive).
- **Private boxes — `kanibako create --private`.** Create a box that does *not*
  receive your host agent credentials, for self-contained or throwaway auth.
- **Layered instruction delivery.** A shipped `KANIBAKO.md` operating guide is
  delivered into each agent's instruction slot (Claude `~/.claude/CLAUDE.md`,
  Codex, Goose) through a flatten processor, so an agent gets consistent guidance
  about the box environment it is running in. `system.instructions` locates it.
- **Credential writeback on detach.** Detaching from a shared box writes any
  refreshed agent credentials back to the host store (via a trusted host-side
  watcher), so a token rotation inside one box no longer locks out the others.
- **Agent editor extensions on attach.** Attaching VS Code to a box auto-installs
  the Codex (`openai.chatgpt`) and Goose (`block.vscode-goose`) extensions, and
  Goose's `GOOSE_MODE` permission is mirrored into the box for panel parity.

### Changed

- **BREAKING (auth): boolean `group_auth` is replaced by a three-tier
  credential-sharing model.** Credential sharing now composes across **global**
  (host home), **workset** (per-workset store), and **box** (private) tiers — a box
  can be global- and/or workset-shared, with **workset taking precedence over
  global**. A `workset.auth.global_sync` mirror pushes a workset's auth up to
  global. Sharing is capability-gated per agent (only agents that support it
  participate). The old `group_auth` keys are gone (clean break, pre-release); a
  private box is now `box.auth.global_enabled=false` /
  `box.auth.workset_enabled=false`. (See Removed for the retired `--distinct-auth`
  flag.)
- **BREAKING (config): `<scope>.meta` keys move to a top-level `meta.<scope>`
  namespace.** The protected, read-only identity keys are now `meta.box.*`,
  `meta.workset.*`, and `meta.agent.<agent>.*` (e.g. `workset.meta.root` →
  `meta.workset.path`).
- **BREAKING (config): `box.agent` config key renamed to `box.agent_name`.** The
  dotted key, the on-disk `[box]` leaf (`agent` → `agent_name`), and the
  corresponding field are all renamed. No back-compat shim (pre-release).
- **BREAKING (config file): `kanibako.yaml` → `kanibako_config.yaml`.** The general
  config file is now named `kanibako_config.yaml` (clean break, no auto-detection
  of the old name).
- **BREAKING (CLI): the overloaded `config` subcommand is retired** at every scope
  (`box`, `workset`, `system`, `agent`) in favor of four discrete verbs —
  `set` / `get` / `show` / `reset`. There is no `config` alias (clean break,
  pre-release). The old positional/flag mode-switching maps as follows:
  - `<scope> config` → `<scope> show`
  - `<scope> config --effective` → `<scope> show --effective`
  - `<scope> config <key>` → `<scope> get <key>`
  - `<scope> config <key>=<value>` → `<scope> set <key>=<value>`
  - `<scope> config --reset <key>` → `<scope> reset <key>`
  - `<scope> config --reset --all` → `<scope> reset --all`

  `set` keeps `--force` and `--local` (resource keys); `reset` keeps `--all` and
  `--force`; `show` keeps `--effective`; `get` is bare. Each scope's positional
  (box `[project]`, workset/agent `<name>`) is unchanged, as are the
  config.*-forbid guard, the cross-scope write-direction guard, and the set-time
  cascade validation — only the parser/dispatch surface changed.
- **BREAKING (config): `config.*` keys can no longer be set/reset via the CLI.**
  The keys that *locate* kanibako's storage (`config.data`, `config.settings`,
  `config.agents`, `config.primary_workset`, `config.registry`) are read-to-locate
  only; the CLI refuses to write them and points you at the config file. `setup`
  and programmatic writers still write them.
- **`setup` compatibility gate reworked into a 5-band BCV/FCV check.** The single
  `OLDEST_COMPATIBLE_SETUP_VERSION` nudge is replaced by two build constants
  (backward- and forward-compatible versions) and a five-band gate, so routine
  releases stay silent, additive releases nudge (non-blocking), and hard breaks
  error cleanly rather than silently under-configuring.
- **Under the hood: settings/keyspace overhaul (launch behavior preserved).**
  Config and settings are now backed by a unified **KeyStore** with a
  behavior-preserving cascade (base < system < `agent.default` < `agent.<active>` <
  workset < box), `@`-reference resolution with cycle detection, typed access, and
  set-time validation. A resolution/readiness layer routes home/vault/channel binds
  and identity anchors through the keyspace, adds a cross-scope write-direction
  guard and `box.agent.*` overrides, and seeds box settings at create time keyed off
  registry membership. A write-ahead **lifecycle journal** makes an interrupted
  `create` recoverable (replay-idempotent). Users do not configure these internals
  directly, and normal launches are unchanged.
- **Launch warnings print once, after the session.** The baseline-tools and
  bind-shadow warnings no longer print a (wiped) pre-launch copy; each now surfaces
  exactly once in the post-session reprint and covers reattach.
- **BREAKING: launching no longer auto-creates a box — run `kanibako create`
  first.** Creating a box is now a deliberate act. `kanibako` (shortcut for
  `start`), `kanibako start`, `kanibako code`, and `kanibako shell` no longer
  materialize a new box for a path/name that has none — they error with
  `no box at <path>. To create a new box, run 'kanibako create'` and exit
  non-zero. This closes a day-1 footgun where a typo'd project or the wrong
  working directory would silently spawn a brand-new box. Auto-*starting* an
  existing (stopped) box is unchanged. `kanibako create` gained a start hint in
  its success message, and forward-recovery of an interrupted create now belongs
  to `create` alone (re-running it completes the create); a launch treats a
  not-yet-registered box as "no box" rather than resurrecting it. For
  `kanibako code --remote`, the box must exist on the *remote* host — the remote
  "no box" error is surfaced with a hint to run `create` there.
- **A higher scope can now set defaults for the scopes it contains.** The
  config-verb scope guard follows containment (`system ⊃ agent ⊃ workset ⊃
  box`): `kanibako workset set box.image=X` stores `box.image` in the
  *workset's* settings file as an overridable default for that workset's
  boxes; a box-level set overrides it, and a box reset falls back to it.
  Writing *upward* (a box setting a `workset.*`/`system.*` key) remains
  refused. This restores the originally-ruled cascade model; the previous
  own-namespace-only refusal was a spec drift.
- **The directional rule is now enforced at the resolver, not only the CLI.**
  A hand-edited settings file contributes only keys of its own scope and of
  scopes it contains; a containing scope's table found in a lower file (e.g.
  `system:` in a box file) is dropped at assembly with a warning naming the
  file and key. A user file's top-level `meta:` table is likewise dropped —
  the identity anchors are bootstrap-materialized and read-only everywhere.
- **`get` and `reset` now tell the truth.** Plain `get <key>` returns the
  value stored at that command scope's file (including downward defaults it
  stores) or "(not set)" — it no longer fabricates a built-in default or
  leaks another tier's value; `--effective` remains the resolved cascade.
  `reset` says what it did ("Cleared <key> set on the box scope; …") instead
  of claiming a "default" that wasn't what launch resolves, and appends the
  now-effective value and its source tier when the cascade can truthfully
  supply them. `reset --all` clears nested scope tables per the same
  containment rules and reports the real removal count.
- **System settings keys are settable from the CLI.** The `system.*`
  catch-all refused every system key as "structural," pointing at a file the
  resolver never reads for them. The genuinely structural path-tier family
  keeps the file-only refusal (now naming the right file); real settings keys
  — the auth sharing gate, `default_agent`, `env.*` — route to the system
  settings file that launch actually reads, with set/get/show/launch agreeing.
- **`box.agent.*` carries categories.** A box can now supply or suppress its
  active agent's category entries (seeds, binds, caches, masks) through the
  §2b mirror as ordinary box-scope writes — including `null` suppression —
  resolved through the one cascade merge rather than a post-expansion overlay.
- **Bundled templates are refreshed through `kanibako setup`.** Curated
  template content (the base tree, each agent's `template/`, and the shipped
  `KANIBAKO.md`) was only ever installed on a host's first run, so a host set
  up under an older build never received later-shipped or updated template
  files. When the packaged templates differ from what a host last installed,
  the agent commands (`start`, `box start`, `agent reauth`) now stop with
  "run `kanibako setup`" until setup is run. `kanibako setup` shows the files
  it would add or replace, asks before applying, and refreshes them — your own
  (non-shipped) template files are never touched, but edits to a *shipped* file
  are replaced. Declining is remembered as an informed choice and clears the
  block; `kanibako setup --refresh-templates` applies the update non-
  interactively for headless hosts. A first run installs the templates and
  records their stamp silently, as before.

### Fixed

- **Host users other than uid 1000 no longer lose ownership of their project
  tree.** Plain `--userns=keep-id` mapped the calling user beside — not onto —
  the image's `agent` user, and the `:U` bind option then recursively chowned
  the box home *and the user's project directory* to an unrelated subuid,
  breaking every subsequent kanibako command. Boxes now run with
  `--userns=keep-id:uid=1000,gid=1000`, pinning the caller onto the container
  user regardless of host uid (podman ≥ 4.3; uid-1000 hosts are unchanged).
- **`$XDG_CACHE_HOME`-style variables always resolve.** Stored values naming
  an XDG variable crashed resolution ("Variable $XDG_CACHE_HOME is not set in
  this context") on hosts that don't export it — and exporting it didn't
  help, because several resolution contexts were built with partial variable
  maps. One canonical builder now supplies every context, applying the XDG
  Base Directory spec defaults when a variable is unset, empty, or relative.
- **Goose no longer flashes a raw podman error on a box's first launch.** The
  default continue mode attempted a doomed `session --resume` on a fresh box;
  the fast-dying container raced the attach into a raw "container state
  improper" error before the retry recovered. Targets now report whether a
  resumable session exists, and the first launch goes straight to a new
  session.
- **Category-key `set` finds its bind anywhere in the cascade.**
  Repointing a bind's host source (e.g. `box set box.bindings.rw.vault=~/x`)
  required the tuple to exist in the command scope's own file; it now
  resolves against the effective cascade, preserving the guest destination —
  and category-key `reset`, which was rejected outright as an unknown key,
  now removes the command-scope tuple so the cascade value resurfaces.
- **A lone-setter category `null` behaves as suppression everywhere.** A
  present-`null` category leaf that only one level set could crash the
  collector or, for `masks`, be emitted as a real mask entry instead of an
  unmask; the merge now applies the type-split to lone subtrees too.
- **`workset set default <key>` was a silent dead write — the primary workset's
  settings now live at `@config.primary_workset/settings.yaml` (spec §2c).**
  Since 1.6.0 the CLI wrote the default (primary) workset's values to
  `<data>/config.yaml` while the launch cascade read `<data>/settings.yaml`, so
  nothing set via `workset set default` (or `workset share add default`) ever
  took effect. Both the write path and every reader now converge on the one
  spec location, `<data>/primary_workset/settings.yaml`. **No automatic
  migration (clean break, covered by the 1.7.0 setup nudge):** values in the
  legacy `<data>/config.yaml` have been inert since 1.6.0 and stay ignored; a
  hand-made `<data>/settings.yaml` is no longer read (kanibako warns at
  resolve time while it exists without the spec file) — move wanted values
  into `primary_workset/settings.yaml` by hand or re-set them via
  `kanibako workset set default <key>=<value>`.
- **`kanibako workset set <workset> env.<VAR>=<value>` now works (named and primary worksets).**
  The workset handler never threaded its env-file destination into the config
  engine, so every workset-scope `env.*` set/reset failed with "no env file
  path". The workset env tier lives at `<workset root>/env` (primary:
  `<data>/primary_workset/env`), mirroring the box tier's `<box>/env`, and a
  primary-workset box's launch env now includes the primary workset's env tier
  (precedence unchanged: system < agent < workset < box).

### Removed

- **`--distinct-auth` flag removed.** With the three-tier sharing model, a private
  box is expressed as `box.auth.global_enabled=false` /
  `box.auth.workset_enabled=false` rather than a flag.
- **The `required` cascade tier and the `workset_roots` registry section are
  removed.** The settings cascade now ends at `box` (no mandatory, non-overridable
  ceiling tier). The `workset_roots` section collapses onto the `worksets` section
  (identical name→root data); no on-disk migration is needed — a stale
  `workset_roots` section is simply no longer surfaced.

## [1.6.0] - 2026-06-26

This release generalizes kanibako's agent-plugin interface so that any agent is
described by one declarative contract, and ships first-class **Goose** and
**Codex** agents alongside Claude. The `kanibako` meta-package now installs all
three by default. It also lands a large **config / settings revamp** (one breaking
change set) that splits config from settings, renames `crab` → `agent`, restructures
the `system.*` namespace, unifies worksets, rebuilds the comm system as channels,
and reworks templates.

### Added

- **Bind-shadow warning** — when a box launches and a mount destination already
  holds content in the box's home, that content is silently *shadowed* by the
  bind (it stays on disk under the outer home bind but is hidden inside the box).
  Kanibako now detects this before launch and warns, naming each shadowed
  destination, so the hidden files don't go unnoticed. The check covers every
  bind (directories and files), excludes the home/workspace base mounts and
  intentional masks, and is best-effort (never blocks a launch). The warning is
  reprinted after the session closes (the tmux alt-screen wipes pre-launch
  output), matching the baseline-tools warning behavior.
- **`kanibako rig update [<name>]`** — the everyday "get the latest" path for a
  rig. For a pulled/prefab rig it pulls the newer upstream image; for a
  template/built rig it rebuilds on the refreshed base. With no name it targets
  the configured `box.image` rig; `--all` updates every local rig. `rig prep
  --force` is kept as the full rebuild-from-scratch path.
- Friendly preflight error when rootless podman's storage (graph root) is on a
  **virtiofs** filesystem — an unsupported configuration where the box can't
  launch (overlay/`pivot_root` is denied). Instead of a cryptic runtime crash,
  kanibako now explains the problem and suggests fixes (back the graph root with
  a real filesystem, or use a rootful `KANIBAKO_DOCKER_CMD` shim). The check is
  silent under a rootful shim, on docker, or whenever the state can't be
  determined, so it never blocks a normal launch.

### Changed

- A persistent box now tears down (credential writeback + container removal) when
  its in-box session exits; a `Ctrl-b d` detach (or a dropped client) keeps it
  running and reattachable with `kanibako start`. Previously a clean exit left a
  stopped container behind, which blocked the next `kanibako shell`/`start`.
- Image-freshness notices now suggest `kanibako rig update` (was `kanibako rig
  prep --force`).

### Removed

- Dropped the vestigial default `~/workspace/vault` tmpfs mask. It only existed
  to hide the vault back when it lived inside the workspace; the vault moved out
  of the workspace in 1.6.0, so no mask is applied by default. Boxes can still
  declare explicit tmpfs masks via the `box.masks` (or `<scope>.masks`) category.

### Changed (BREAKING — config / settings revamp)

The revamp is **one breaking change set** with **no automatic migration** — see
[`MIGRATION.md`](MIGRATION.md) for the full step-by-step runbook. Summary:

- **Config vs settings split.** Layout (`system.*`, *where things live*) and
  behavior (`agent.*`/`box.*`/`workset.*` + the category keys) now live in separate
  file sets. A 5-tier settings cascade applies (`settings_base < system <
  agent.<agent> < workset < box`); `box` wins.
  The scoped shares/seeds/env collapse into one **category** primitive
  (`masks`/`bindings.ro`/`bindings.rw`/`caches`/`seeded`/`shared`/`synced`/`env`).
  ⚑ Dropping a project `.env` file no longer works — move vars to `<scope>.env.<VAR>`.
- **`crab` → `agent` rename.** The tool, its config keys, directories, and the
  config-facing commands are now `agent`; the `crab` CLI command is **cut** (its
  verbs split between `agent` and `box`). The `$CRAB` reference var is now `$AGENT`,
  and the per-agent YAML section token `crab:` is now `agent:`.
- **`system.*` namespace restructured.** `system.path.*` → `system.*` (the `.path`
  infix dropped); new `system.global`/`backup`/`settings`/`primary_workset`/
  `cache`/`runtime`; the default-agent setting `system.agent` → `system.default_agent`;
  XDG base-directory resolution honored on both host and box side.
- **Worksets + modes.** The two-axis `ProjectMode × ProjectLayout` model becomes a
  single three-mode model (`box.mode` = primary | named | standalone); **layouts are
  removed** (no more human-vault symlinks; vault always at `@workset.vault_{ro,rw}`).
  The PRIMARY workset is now a real directory; standalone state moves into `box_data/`
  and standalone boxes are registered. Trees are **drop-in importable** — detection is
  an on-disk ancestor-walk; an unregistered on-disk tree is auto-imported (with an
  alert), and a name collision is refused.
- **Registry consolidation.** `names.yaml` + `worksets.yaml` + `connected.yaml`
  merge into one `registry.yaml`, now a derived/rebuildable index (losing it no
  longer orphans boxes).
- **Comm system → channels.** The single `~/comms/` mount is replaced by the
  `~/channels/` tree (5 channel types across system + workset scopes). Mailboxes are
  partitioned by workset name (`mailboxes/<ws>/<box>`), and the broadcast log moves
  and changes format (`broadcast.log` → `chat/broadcast.md`). The box-side helper
  socket/log dest is now XDG-aware (`helper-messages.jsonl` → `helpers.jsonl`).
- **Templates + host-config import removal.** The shell-variant template tree, the
  CLAUDE.md instruction merge, and per-agent **host-config import** collapse into one
  **layered seed-once** model (base → agent → workset, last-wins, copied once).
  ⚑ **Your host agent config no longer flows into boxes** — claude `.claude.json`/
  `oauthAccount`, codex `config.toml`, and goose `extensions`/`instructions` are no
  longer imported; boxes use curated templates plus synced credentials (credential
  sync is unchanged). Set goose provider/model via `agent.goose.env.GOOSE_*` settings.
- **Box-side vault dest moved.** Inside a box the vault is now at `~/vault/ro` /
  `~/vault/rw` (was `~/share-ro` / `~/share-rw`).
- **Per-box meta file renamed.** `project.yaml` → `settings.yaml` (all modes).
  A NAMED workset's `workset.yaml` + `config.yaml` likewise consolidate into one
  `<root>/settings.yaml`; the per-agent `agents/<agent>.yaml` sibling file moves
  inside the store dir as `agents/<agent>/settings.yaml`.
- **Agent overrides keyed by agent name.** Agent-specific overrides are now read
  under `agent.<agent>` (e.g. `agent.claude`, `agent.goose`), layered over a
  reserved any-agent tier `agent.default`; the agent-specific value wins. This
  fixes "bleed" where an override (e.g. `model`) set while a box ran one agent
  kept applying after the box switched agents. The agent-agnostic
  `kanibako system config <key> <value>` writes under `agent.default`.

### Removed

- **Claude `-R` / `--resume` conversation picker.** Claude's launch modes are now
  `start` and `continue` only; `-R` / `--resume` now resolves to `--continue`.
  The resume picker remains reachable from within an interactive Claude session.
- **Dead config keys deleted (pre-public clean-house).** `shared.*`, `paths.shell`, `paths.vault`,
  `layout`, and `persistence` are removed (subsumed by newer keys: `shared.*`
  caches → `<scope>.caches.*`; paths folded into `system.*`; layouts replaced by
  `box.mode`). Setting any of them is now rejected as unknown.
- **`system.*` config keys are now file-only.** The CLI reads and shows them but
  **refuses to set/reset** them (`kanibako system config system.<key> <value>`
  errors with a pointer to the config file); `setup` and programmatic writers
  still write them. This now includes `system.default_agent` — choose it with
  `kanibako setup` or by editing the file. `box.*` and other non-`system.` behavior
  settings stay CLI-settable.
- **Arbitrary agent auto-pick removed.** `start` no longer silently launches the
  first installed agent when none is chosen and 2+ are installed — it errors instead
  (see Changed). The single-agent implicit case is unchanged.
- **`refresh -p`/`--project` removed (clean break).** No deprecation alias — use the
  blanket `--box <name-or-path>` selector instead.
- **Legacy plugin hooks removed (descriptor-only).** The legacy `Target` launch
  hooks (`build_cli_args` / `binary_mounts` / `init_home` / `generate_crab_config`)
  and the core legacy assembly branch are gone — every plugin is now driven by its
  declarative `PluginDescriptor`. The `ResourceMapping` / `ResourceScope` /
  `resource_mappings()` resource-sharing abstraction is **deleted**; agent
  resources are expressed via the `agent.<agent>.shared` / `caches` / `seeded`
  categories instead.
- **The shared store and `shared/` data dir are gone.** Per-agent plugins and
  caches now live under the per-agent store at `agents/<agent>/{plugins,cache}`
  (bound rw to `~/.claude/{plugins,cache}` in the box) as `agent.<agent>.shared.*`
  entries, instead of the old `shared/<agent-id>/plugins` store. The top-level
  `<data>/shared/` directory no longer exists; hand-move existing plugin dirs.
- **Host-deployment tooling and legacy example plugins scrubbed.** The VM/host
  provisioning kit (`host-definitions/`, `lint-vm.yml`, `docs/host-deployment.md`),
  the legacy `examples/kanibako-target-*` plugins, and the archived experimental
  Containerfiles are removed from the release tree (preserved on archival
  branches). A descriptor-based example will return later.
- **Rename-class deprecation shims removed (clean break, no aliases left).**
  - The `image` → `rig` and `container` → `box` command aliases are gone; use
    `rig` and `box` directly.
  - The deprecated `rig create` (and `rig create --template`) and `rig rebuild`
    shims are removed. Use `rig prep <name>` to build/pull a rig, `rig prep
    --force` to refresh one, and `rig extend` to build a custom rig
    interactively. (Image-freshness notices now point to `rig prep --force`.)
  - The `image` / `agent` short config-key aliases are removed; use the
    canonical `box.image` / `box.agent`. The empty `_FIELD_ALIASES` config
    scaffolding was also dropped.
  - The top-level `kanibako vault` command alias is removed; vault snapshot
    commands now live only under `kanibako box vault …`.
- **Data-relocation shims removed (clean break, no auto-migration left).**
  - **Snapshot `.tar.xz` support.** Vault snapshots are now directory snapshots
    only (`reflink` / `hardlink`); the legacy compressed-archive format is no
    longer created, listed, restored, or pruned. Pre-existing `.tar.xz`
    archives are simply ignored — migrate them manually.
  - **Config-file auto-migration from the old location.** `config_file_path`
    now resolves only `$XDG_CONFIG_HOME/kanibako.yaml`; a file left at the old
    `$XDG_CONFIG_HOME/kanibako/kanibako.yaml` is no longer detected or moved.
  - **Global env-file auto-migration from the old location.** An `env` file at
    the old `$XDG_CONFIG_HOME/kanibako/env` is no longer moved to
    `<data>/env`. Move it manually.

### Added

- **First-class Goose and Codex agents.** Two new agent plugins,
  `kanibako-agent-goose` and `kanibako-agent-codex`, join `kanibako-agent-claude`.
  All three are now built on the generalized declarative descriptor contract.
  They version independently of the cli (currently `0.1.0`) and are published as
  their own PyPI packages.
- **The `kanibako` meta-package now installs all three agents** (Claude, Goose,
  and Codex) by default. `pip install kanibako` / `pipx install kanibako` gives
  you the cli plus all three agent plugins.
- **Per-agent binding host-source overrides.** A box's bound host directory for a
  given agent resource (e.g. the plugins dir) can be redirected via the config
  key `agent.<agent>.binding.<key>` (layered over `agent.default.binding.<key>`).
  The value is a host path string, or a sub-table with a `host_src` key.
- **Independent agent publishing in the release pipeline.** `kanibako-agent-goose`
  and `kanibako-agent-codex` are built and published by the release pipeline at
  their own static versions (excluded from the shared dev version stamping), using
  skip-existing semantics so a re-run whose version is unchanged is skipped rather
  than failing. A `workflow_dispatch` `agent` input lets a single agent package be
  published on demand without releasing the whole train.
- **`setup` now selects a default agent.** `kanibako setup` gained an interactive
  numbered menu of detected agents (the only interactive prompt in the CLI) and a
  non-interactive `setup --agent <name>` flag. A "skip" option is offered; with 2+
  agents installed it is gated behind a warning + explicit `y`/`yes` confirm, else it
  re-prompts. Non-TTY runs skip selection gracefully (no prompt). The chosen default
  is written programmatically (`system.*` is otherwise file-only).
- **Setup-completion marker + nudge.** `setup` records a completion marker
  (`system.setup_completed`, the build version); agent-requiring commands print a
  **non-blocking** stderr nudge when setup has never been run (or its recorded version
  predates a setup-affecting change), then proceed.
- **Blanket `--agent` and `--box` flags.** `--agent <name>` is a uniform,
  top-precedence, ephemeral (this-invocation) agent override available on every
  agent-touching command. `--box <name-or-path>` is a universal subject/anchor
  selector — operate on a box that is not your cwd, by box name (precedence) or path;
  it coexists with the `move`/`convert` destination group (`--default/--standalone/
  --workset`). Passing either flag to an unrelated command is an error.
- **Deprecation-tracking mechanism** (`@deprecated` decorator + registry + CI gate)
  for managing post-public deprecations under the major-only breaking-change rule.
  Each deprecation records `{deprecated_in, remove_at (next major), replacement}`;
  a pytest gate fails the build once `__version__` reaches a record's `remove_at`,
  forcing the symbol's removal at the right release. The registry ships empty.
- **Box-name validation.** New box names (creation / `--name`) are checked against a
  blocklist: unicode letters/digits plus interior `_ - .` are allowed; control chars,
  whitespace, ASCII punctuation except `_ - .`, `.`/`..`, leading `-`/`.`, trailing
  `.`/whitespace, and length over 64 are rejected. Uppercase ASCII folds to lowercase.
  Pre-existing non-conforming names are flagged (warned), not rejected.

### Changed

- **The agent-plugin interface is generalized onto one declarative contract.**
  Each agent is now described by a single `PluginDescriptor` (launch command,
  modes, safe-mode toggle, settings/flags, bind mounts, and credential files),
  with generic engines that assemble the launch invocation and synchronize
  credentials. Adding or maintaining an agent is now mostly data. Claude's
  observable behavior is preserved.
- **Codex detection prefers a standalone native binary over the npm shim.** When
  a directly-runnable native `codex` executable is on `PATH` it is used directly;
  the npm-installed build (whose binary sits behind a Node shim) is the fallback.
  This avoids depending on a working Node runtime on the host. A host with only
  the npm install behaves as before; a host with only a standalone binary is now
  detected.
- **Goose secure mode (`-S`) now genuinely requires per-tool approval.** It emits
  `GOOSE_MODE=approve` so Goose asks before running any tool. Previously `-S`
  emitted nothing, leaving Goose in its unsafe `auto` default (tools auto-execute).
  The default autonomous path is unchanged. (Verified honored against a real
  provider.)
- **CI now type-checks the plugin packages** (Claude, Goose, and Codex), closing
  the gap where only the core was type-checked and a plugin could regress silently.
- **Agent resolution is now deterministic — 2+ agents with no choice errors
  (BREAKING).** A single resolver applies the cascade `--agent > box > workset >
  system default` across all agent-requiring commands; when nothing resolves, an
  **installed-count rule** decides with no ordering and no tie-break: exactly 1
  installed → used implicitly; 0 → error (install a plugin); **2+ → error (pick one
  via `setup` or `--agent`)**. This replaces the old behavior where `start` would
  arbitrarily launch the first installed agent in plugin-discovery order (the
  "goose-by-luck" footgun under the all-three meta-package). `kanibako shell` is the
  sole no-agent path and never errors on agent resolution.
- **Reattaching to a running box no longer hits the "pick an agent" error.**
  `kanibako start` against an already-running persistent box now reattaches
  even when 2+ agents are installed with no default: the resolved agent is
  stamped on the container at launch (ephemeral env, not durable config) and
  sourced back on reattach for the per-agent credential refresh, so agent
  resolution succeeds. A matching `--agent` is fine; a differing explicit
  `--agent` is a hard error; a differing system default is superseded (the
  running box wins). A brief reattach heads-up is printed to stderr.

### Fixed

- **Goose launch on Goose 1.37.0.** The bundled Goose grammar used a `session
  start` form that 1.37.0 removed, so launching Goose failed. The grammar is
  rewritten to the verified 1.37.0 tokens. (The previous Goose plugin was an
  unpublished `0.1.0`, so this is not a regression.)
- **Credential writeback now runs on every session-end path.** A box's
  in-box agent config/credentials are written back to the host on **exit,
  detach, reattach-exit, and `stop`** (previously some paths skipped it), the
  host credential file is created when absent, and for Claude the in-box
  `oauthAccount` is **merged** back into the host `~/.claude.json` without
  clobbering the machine identity.
- **Agent auth/config is now detected by launch, not a setup exit code.** When
  the pre-launch `check_auth` probe fails and an agent declares an interactive
  setup command, kanibako runs it **in-box** (`goose configure` / `codex
  login`) — also via `agent reauth` — then proceeds to the real launch and
  inspects its output for a config failure (bounded: it errors if still
  unconfigured, never loops). This replaces the post-launch output-matcher
  approach, which could not fire for agents that exit at the auth probe.
- **Goose secrets now work inside a box (`GOOSE_DISABLE_KEYRING`).** The OS
  keyring / D-Bus secret-service is unavailable in a box, so `goose configure`
  could save `config.yaml` but fail to store the provider API key, and launch
  then failed with `Configuration value not found`. Goose boxes now set
  `GOOSE_DISABLE_KEYRING=true`, so Goose stores/reads secrets in
  `~/.config/goose/secrets.yaml` (a file kanibako already syncs host↔box).
- **Goose no longer forces a provider/model.** The Goose target previously
  emitted hardcoded `GOOSE_PROVIDER`/`GOOSE_MODEL` defaults, which override
  Goose's own `config.yaml` and clobbered an in-box `goose configure` choice
  (leading to `Configuration value not found`). Unset provider/model now emit
  no env var, so Goose falls back to its own config; an explicit
  `agent.goose.provider` / `agent.goose.model` still wins the cascade and is
  emitted.
- **Goose `config.yaml` + `custom_providers/` now sync back to the host.**
  In-box `goose configure` writes provider/model (and any custom-provider
  definitions) into the box home; previously only `secrets.yaml` synced back,
  so the host-side auth gate never saw a configured Goose and re-ran
  `goose configure` on every start. These are now two-way sync targets (with
  directory support added to the credential-sync engine), so an in-box Goose
  configuration persists across restarts — parity with Claude/Codex. (This is
  a plain sync of the box's own config; the 1.6.0 host-config *import* stays
  removed.)
- **Goose now falls back to a new session when none exists to resume.** Goose's
  continue mode launches `goose session --resume`; on a fresh box there was no
  prior session, so Goose exited with `No session found to resume` and the box
  closed immediately. Goose now opts into the existing no-session fallback
  (matched case-insensitively) and relaunches with a fresh session.
- **Image-freshness banner only warns when the remote is provably newer.** The
  check previously warned whenever the local and remote `:latest` digests
  differed, so any pinned, locally-built, or retagged image — or a same-version
  rebuild of remote `:latest` — nagged on every start. Freshness now uses a
  two-prong test (compare versions when both resolve via PEP 440, else compare
  build `created` timestamps only when neither side resolves a version, else
  stay silent) and never nags on uncertainty.
- **Seed-once is now non-destructive and registry-tracked (data-loss fix).**
  A box re-seed could clobber user-edited home content (notably `~/playbook/*`):
  seed-once gated only on a `.seeded` marker file under the box metadata dir,
  and any box missing that marker (every box migrated from the pre-1.6.0 layout)
  re-seeded on launch and overwrote its owned home. The redesign closes this on
  two fronts:
  - **Seed application is create-if-absent.** Applying a `seeded` category now
    copies file-by-file and skips any destination that already exists (was a
    destructive `copytree(dirs_exist_ok=True)` / unconditional file copy). A
    seed delivers content once; existing home content is owned by the box and is
    never overwritten. Cross-layer template last-wins is preserved. This is the
    failsafe: even a mis-detected re-seed cannot lose data.
  - **Seed-once detection moved off the marker file.** The launch gate now
    derives "already seeded?" from an explicit per-box `seeded` flag in the
    registry (`registry.yaml` for primary/standalone boxes, the workset's
    `settings.yaml` for named boxes), stamped on first-start completion, ORed
    with a backstop that the box's own mailbox (inbox) dir already exists. The
    brittle `.seeded` sentinel (and its `needs_seed` / `mark_seeded` machinery)
    is **removed**.
  - **Legacy boxes are adopted automatically.** A pre-existing box with no
    registry flag is recognized as seeded via the inbox backstop and stamped
    with the flag on detect — no converter or migration step is required.

## [1.5.1] - 2026-06-16

### Fixed

- **Recurring Claude Code launch crash (`crun: … No such file or directory`).**
  Launching the Claude agent could fail with a cryptic OCI runtime error while
  `system diagnose` still reported the agent `[ok]`. Root cause: kanibako mounted
  the host's live `~/.local/share/claude` read-only and froze the container's
  launcher symlink to the version resolved at detect time; kanibako's own
  host-side auth probes woke Claude's background auto-updater, which repointed and
  pruned that version mid-launch, leaving the frozen pointer dangling. The Claude
  agent binary is now delivered **host-owned and inode-pinned**: kanibako runs a
  synchronous update gate, disables the auto-updater on every Claude invocation it
  owns and inside the box (`DISABLE_AUTOUPDATER=1`), clears the mount
  destinations, and bind-mounts the launcher and install dir **as-is** (podman
  dereferences the symlink and pins the inode at mount, so later host churn —
  prune/repoint — can't pull the file out from under a running box). If a bind
  source is missing at mount time it now fails with a clean, actionable error
  instead of a crun crash. Hardening: the Claude plugin no longer uses `$PATH`
  (`shutil.which`) to locate the binary it execs on the host and mounts into the
  box — it anchors to the contract paths (`~/.local/bin/claude`,
  `~/.local/share/claude`) and re-detects after the update gate, so validation,
  the "Using host Claude Code" line, and the bind all consume one fresh install.
- **Perpetual "a newer version is available" banner for buildx-built images.**
  Image-freshness checks compared the local **amd64 platform-manifest** digest
  against the remote **OCI index** digest — which never match for multi-arch
  buildx images (index + attestation) — so the update banner fired on every run
  even when the local image was already current. Freshness now compares a
  canonical **per-architecture** digest set for the platform actually run: it
  intersects the full set of local digests (including the index digest, which the
  old code never inspected) with the remote index plus its matching per-arch child
  manifest (skipping the `unknown/unknown` attestation entry), and warns only when
  the two sets are genuinely disjoint.

## [1.5.0] - 2026-06-14

### Added (configurable no-agent box shell)

- **`box.shell` setting.** Selects the shell launched for a **no-agent** box
  (`kanibako start` with no agent, and `kanibako shell`); it does not affect agent
  launches (agents keep their own entrypoint). Resolved first-defined-wins:
  `box.shell` (explicit path or name) → `$KANIBAKO_SHELL` (the default of
  `box.shell`) → the image's recorded login shell → `sh`. The image's login shell
  is captured at image install/prep time (via `getent passwd` for the box user)
  and stored keyed by image digest, so launch and diagnose read the recorded value
  rather than probing on the hot path.

### Changed (diagnose: resolved shell + re-graded agent checks)

- **`system diagnose` / `crab diagnose` agent checks.** The "Shell" line now shows
  the resolved no-agent shell and which step won (e.g. `Shell: /bin/bash (image
  default)`). Agent severities were re-graded: an optional agent that is simply not
  installed is now informational (`[--] not installed (optional)`) rather than an
  error; a detected agent whose binary path is missing is reported as an error
  (`[!!] binary not found at <path>`); and the built-in no-agent Shell fallback is
  no longer flagged as "not found".

### Fixed (pre-broad-release)

- **Corrupt/empty host agent binary now fails fast with an actionable error.**
  A 0-byte or non-executable host agent binary previously passed the mount check
  (`is_file()` is true for a 0-byte file) and was exec'd into a brick — in
  persistent/detached mode the user saw only the generic "Container exited before
  session could attach", with no clue it was a binary problem. The launch path now
  validates the resolved host binary (must exist, be non-zero, and be executable)
  before mounting/launching, and on failure prints a clear remediation (reinstall
  the host agent / prune stale 0-byte versions; run `kanibako system diagnose`)
  and aborts instead of launching. `system diagnose` mirrors the same check: a
  detected agent whose binary is empty or non-executable is now flagged `[!!]`
  (previously only a fully *missing* path was flagged). The validation is lenient
  (no ELF/shebang requirement) so legitimate native binaries and wrapper scripts
  are not false-flagged.
- **`box diagnose <name>` / lifecycle commands by bare workset name.** A bare
  registered *workset* name passed to `box diagnose` (or to `remap`/`move`/
  `convert`) is no longer path-ified relative to the current directory (which
  failed with a misleading `path … does not exist`); it now reports clearly that
  the token names a workset, not a single project box. The shared name resolvers
  (`resolve_any_project`, `resolve_lifecycle_target`) now honor a resolved
  workset name as well as a project name. Resolving a bare *project* name from
  any directory already worked and is unchanged.
- **`box diagnose` outside a registered project.** Running it on a moved/copied
  workspace or a plain non-project directory no longer prints a false
  `[ok] Project directory` + `[!!] Shell directory: missing`; it now reports
  clearly that no kanibako project is registered for the path.
- **`box duplicate --to default` / `--to standalone` of an external-connected
  project** now works instead of raising an uncaught `WorksetError`.
- **`kanibako shell` is now image-aware.** An interactive no-agent shell now
  resolves `box.shell` *with* the box's runtime/image, so the image's recorded
  login shell participates (previously `kanibako shell` resolved without an image
  handle and always landed on the `sh` floor when nothing was configured, even
  though `diagnose` advertised the image default). The plain-shell guarantee is
  unchanged: `kanibako shell` never launches an agent even when one is installed.
- **`kanibako system config box.shell`** (read-back) no longer reports an unknown
  config key; `box.shell` is now a recognized GET key (set / `--reset` already
  worked).
- **`kanibako system config box.bootstrap_program`** (read-back) no longer reports
  an unknown config key; `box.bootstrap_program` is now a recognized GET key (set /
  `--reset` already worked).

### Changed (base images are now pull-only; pre-broad-release)

- Base images (`kanibako-{min,oci,lxc,vm}`) are now **pull-only**: the cli no
  longer bundles or builds the base `Containerfile.kanibako`. A pull failure
  reports an actionable error instead of falling back to a local build
  (`rig prep`/`rig rebuild`/box launch all pull, never build, a base image).
  Templates (`Containerfile.template-*`) and `tmux.conf` still ship and still
  build, layering on a *pulled* base. To use a custom base, build it yourself
  from the [kanibako-images](https://github.com/doctorjei/kanibako-images) repo
  and pass it via `--image` / `box_image`.
- Image resolution now prefers a locally present **official** ref
  (`{registry}/{owner}/kanibako-<variant>`) over a non-official local build
  (e.g. `localhost/kanibako-<variant>`); a non-official local build is still
  used when no official image is present locally, and the official ref is the
  pull target when neither is local.

### Changed (v1.5.0 settings-framework rewrite — Part 1; BREAKING, pre-broad-release)

The configured-agent-in-a-box is now consistently called a **crab** (the external
decision-making entity stays an **agent**; the plugin/`Target` layer that adapts an
agent stays agent-domain). These are breaking renames with **no back-compat shims**
(the `kanibako agent` CLI noun is kept only as a typed alias for `kanibako crab`):

- **CLI / data model:** `kanibako agent …` → `kanibako crab …` (alias: `agent`);
  `AgentConfig` → `CrabConfig`; per-crab data dir `agents/` → `crabs/`
  (move the dir by hand — no auto-migration); per-crab TOML section `[agent]` → `[crab]`.
- **Config keys:** `target_name` → `crab_name`; `vault_enabled` → `enable_vault`;
  `helpers_disabled` → `allow_helpers` (**inverted** boolean); `default_args` →
  `run_args`; the project.toml `[target_settings]` section → `[crab_settings]`.
- **Auth is now a boolean:** `auth = "shared"`/`"distinct"` → `group_auth = true`/`false`
  (default `true` = shared credentials across the group). `--distinct-auth` flag
  unchanged (now sets `group_auth = false`).
- **Plugin entry-point group:** `kanibako.targets` → `kanibako.agents` (a registry of
  agent adapters). The Python import path `kanibako.targets.*` and the `Target` API are
  unchanged; reinstall plugin packages for the new group to take effect.
- **Cleanup:** removed the dead `kanibako-plugin-claude` wrapper package; fixed the
  `ws_hints` default name (`working_sets.toml` → `worksets.toml`); dropped the unused
  `paths.workspaces` config key.
- **Core package renamed:** the core distribution `kanibako-base` → `kanibako-cli`
  (matches the post-split repo name). `pip install kanibako` (the meta package) is
  unchanged; the Python import module stays `kanibako`. Old `kanibako-base` (≤1.4.0)
  remains on PyPI but is no longer updated.

### Added (v1.5.0 — default workset; Phase 2)

The default-mode projects group is now modeled as a synthesized **default
workset**, so default-workset settings use the same mechanism as named worksets.

- **Default workset is addressable.** It is a virtual workset (fixed id
  `__default__`, typeable alias `default`; never created or deleted, no on-disk
  file). `kanibako workset list` shows it (root `<default workset>`),
  `kanibako workset info default` works, and `kanibako workset config default
  <key>=<value>` sets defaults for all default-mode projects. `default` /
  `__default__` are reserved as workset names; the default workset cannot be removed.
- **Workset config tier.** A workset's `config.toml` is now applied at box
  start/status. Precedence is now `CLI > project.toml > workset config.toml >
  crab config > kanibako.toml (system) > defaults`. For a named workset the file
  is `<workset_root>/config.toml`; for the default workset it is
  `<data_dir>/config.toml`. `group_auth` set on the default workset applies to
  all default-mode projects (a project may still narrow shared→distinct).

### Changed (Phase 2; pre-broad-release)

- **Named worksets now honor their `config.toml` at box start/status** (the
  `KanibakoConfig` keys, e.g. `container_image`). Previously this file was only
  read by the `workset config` command and ignored when launching — now it
  participates in the precedence chain above. No-op for installs without a
  workset `config.toml`.

### Added (v1.5.0 — settings resolver; Phase 3)

A general configuration **resolver** now underlies all settings. Config keys use
a uniform `level.group.key` scheme resolved across the precedence stack
(`box > workset > crab > system > built-in/target defaults`), with a small grammar
in path-like values:

- **Value grammar.** `@level.group.key` references another resolved value
  (cycle-guarded); `$CRAB` / `$WORKSET` / `$XDG_*` and `~` expand (host `~` vs the
  guest `/home/agent`); `\@ \$ \\ \:` escape. An explicitly-set empty string
  (`key: ""`) is **terminal** — it suppresses an inherited value rather than
  falling through to a default (distinct from "unset").
- **Scoped shares (the dir-sharing mechanism).** `{scope}.path.share_ro.{name}` /
  `{scope}.path.share_rw.{name}` (scopes `system` / `crab` / `workset` / `box`)
  declare `host_src:guest_dest` bind mounts, accumulated `system→crab→workset→box`
  (later wins; per-`(scope,name)` identity). Source roots: `system` →
  `system.path.share_ro|rw`; `crab` → `crabs/{crab}/share`; `workset` → workset
  root; `box` → an arbitrary host path. (Mechanism only; the user-facing
  `workset share` command — see below — drives the workset scope.)
- **Init seeds.** `{level}.path.seeded.{name}` declares `host_src:guest_dest`
  pairs copied **once** into a new box at init.
- **`kanibako box config --effective`** now resolves through the exact same stack
  `start` uses (workset tier + 4-level crab walk + layered env), so it matches
  what a real launch produces.

### Added (v1.5.0 — machine config layer, configurable bootstrap, launch check)

- **`/etc/kanibako/` machine-wide config layer.** A new resolver source for all
  config, below `~/.config` user config and above built-in defaults (user wins
  over `/etc`; `/etc` wins over defaults). `/etc/kanibako/kanibako.yaml` feeds the
  general config stacks; `/etc/kanibako/image-baseline.yaml` overlays the baseline.
  Known limitation (shared by all file layers): a more-specific layer cannot
  reset a value back to one that equals the built-in default, because the overlay
  treats "equals default" as "unset" (e.g. `/etc` setting a non-default
  `box_bootstrap_program` can't be reset to the default `tmux` by user config).
  Tracked for a follow-up (explicit-set tracking).
- **Configurable bootstrap program.** The program that runs the interactive
  session is now the `box_bootstrap_program` config key (default `tmux`),
  resolver-backed so it is project/workset/box overridable. tmux keeps its
  `new-session`/`attach` shape; any other program is exec'd directly.
- **Two-tier baseline check at launch.** Before a box launches, the configured
  image is probed once: the bootstrap program is **launch-critical** (missing →
  hard stop, with a reminder that a shell is still reachable to investigate), and
  the rest of the baseline is **warn-only** (never blocks; warnings are persisted
  to `$XDG_STATE_HOME/kanibako/launch-issues.<box>` and reprinted after the
  session closes). `kanibako diagnose` (rig) gains `--all`/`--only`/`--skip` and
  defaults to the single configured image.

### Added (v1.5.0 — image baseline manifest + `baseline` command)

The set of tools every kanibako box must provide is now declared data, decoupled
from the image build so it applies to any base (including a foreign `--image`):

- **`image-baseline.yaml`** (shipped as package data) maps apt package → the
  executables it must provide (`tmux`, `inotify-tools`, `ripgrep`, `fd-find`,
  `openssh-client`). Install uses the package name; verify uses `command -v` on
  the executable (package-manager-agnostic). Same-named files at `/etc/kanibako/`
  then `~/.config/kanibako/` merge additively on top.
- **`kanibako baseline list|verify|install`.** `list` prints the package names
  (so an image build can `apt-get install $(kanibako baseline list)`);
  `--executables` prints the per-package executables. `verify [IMAGE]` probes a
  single image by default (`--all`, `--only`, `--skip`); exits non-zero if any
  executable is missing. `install` installs the package set on a debian base.
- Fixed a wheel packaging bug that omitted `containers/tmux.conf` from the built
  distribution.

### Added (v1.5.0 — workset share command)

A user-facing surface for the scoped-share mechanism, scoped to a working set:

- **`kanibako workset share add <workset> <name> <host_src:guest_dest> [--mode
  {ro,rw}]`** writes a `workset.path.share_{ro,rw}.{name}` key into the working
  set's `config.yaml` (default mode `rw`). A relative `host_src` resolves under
  the working set root; an absolute `host_src` is used as-is. Re-running `add`
  with the same name overwrites the mapping (this is how a share is "updated" —
  shares are live bind mounts and no content sync exists).
- **`kanibako workset share rm <workset> <name> [--mode {ro,rw}]`** (alias
  `remove`) deletes a configured share. With no `--mode` it removes whichever of
  ro/rw holds the name; `--mode` is required when the name exists in both.
- **`kanibako workset share list <workset> [--effective]`** (alias `ls`, default)
  lists the configured shares (raw `NAME MODE BIND`); `--effective` resolves them
  the way a launch would and prints the final `source -> dest [mode]` mounts.
- Shares are bind mounts fixed at container creation, so changes take effect on
  the **next box launch** (a running box is unaffected); each mutation prints
  this reminder. The general `kanibako share --scope …` surface is deferred.

### Added (v1.5.0 — project lifecycle commands; location/ownership split)

The project-lifecycle commands are redesigned around two explicit axes —
*where the files live* and *which mode/workset owns the project* — built on one
shared transactional routine that unwinds partial changes on error (it never
deletes a user's external source directory). A uniform target vocabulary
`--default` / `--standalone` / `--workset <ws>` (mutually exclusive) appears on
both `move` and `convert`; the target flag itself is the trigger (there is no
`--convert` flag).

- **`kanibako box remap <old> [<new>]`** (new) records-only relocation: after you
  have moved the folder yourself, update kanibako's recorded path, hash, and
  markers (workspace override / `connected.yaml` / `workspaces/<name>` symlink) to
  match the new location's inside/outside-workset status. It does not move files
  and never changes ownership. `<new>` defaults to `./`.
- **`kanibako box convert [<old>] (--default | --standalone | --workset <ws>)
  [--move [path]]`** (new) changes a project's ownership/mode. `<old>` defaults to
  `./`. In-place by default for all modes (the workspace does not move). `--move
  <path>` relocates to that path; bare `--move` moves the workspace into the target
  working set (`<ws>/workspaces/<name>`) and is only valid with `--workset`.
  `--name` renames. New capability: **workset → workset re-rooting**.
- **`kanibako box move`** gains the target vocabulary too — `move <old> <new>
  --workset <ws>` relocates and changes ownership in one step.

### Changed (v1.5.0 — project lifecycle commands; BREAKING, pre-broad-release)

- **`kanibako box move <old> <new>`** (alias `mv`) now requires **both** paths
  explicitly (previously `box move [project] <dest>`). It physically relocates the
  workspace; an optional target flag (`--default` / `--standalone` / `--workset
  <ws>`) also changes ownership (none = pure move, owner unchanged). It now also
  rewrites the project record (mode/paths/hash) and reconciles external/internal
  markers. It refuses external-connected projects — use `remap` or `convert`
  instead.
- **`kanibako box duplicate --bare`** now refuses an external-connected source
  (the connected-directory mapping is 1:1, so a bare copy cannot share the same
  external workspace). Use a non-bare copy, which lands a fresh workspace.
- **`kanibako workset connect`** now refuses a source that is inside another
  registered working set's tree or already connected, and **`kanibako workset
  disconnect`** now cleans up the `connected.yaml` entry, the `workspaces/<name>`
  symlink, and the workspace override; `disconnect --remove-files` never deletes
  the user's external source directory.

### Removed (v1.5.0 — project lifecycle commands; BREAKING, pre-broad-release)

- **`kanibako box migrate` is removed** (clean break, no aliases). It overloaded
  path-remapping and mode-conversion onto one command; those axes are now the
  separate `box remap` / `box move` (location) and `box convert` (ownership)
  commands above. Note that `convert` is **in-place by default for all modes**,
  whereas the old `migrate --to` moved the project into the target workset unless
  `--in-place` was given.

### Changed (v1.5.0 — settings resolver; Phase 3; BREAKING, pre-broad-release)

Breaking config-key and format changes, **no back-compat shims** (see the
**Migration** section below for the one-off conversion):

- **Box scalars move under `box.*`:** `container_image` → `box.image`,
  `crab_name` → `box.crab`, `share_images` → `box.share_images` (per-file section
  `[box]`).
- **System paths move under `system.path.*`:** the former `paths_*` config keys
  become `system.path.{data,boxes,crabs,comms,templates,ws_hints}` (section
  `[system.path]`), each defaulting to an `@`-ref expression (e.g.
  `boxes: "@system.path.data/boxes"`). The `KanibakoConfig.paths_*` fields are
  removed.
- **Crab config is one section.** The crab file's `[state]` table is folded into
  `[crab]` (identity keys `name`/`shell`/`run_args` plus the state knobs), and a
  project's `[crab_settings]` table becomes `[crab]`. Effective crab state is now
  resolved by a 4-level walk (`box > workset > crab > system`) with the target
  plugin's declared defaults as the floor.
- **Env layering.** Environment variables now accumulate across config levels
  `system < crab < workset < box` (box wins on collision), with target-derived
  state env and per-run `-e` on top. A named workset may contribute an `env`
  file.
- **Claude plugins relocated.** The Claude `plugins/` directory is now served via
  a crab-scoped share at `crabs/claude/share/plugins` (declared through the new
  `Target.default_shares()` API) instead of the old global SHARED mapping. No
  migration: the old plugins dir is orphaned and repopulates on next launch.
- **Vault host-side subdirs renamed** `share-ro`/`share-rw` → `ro`/`rw` (the
  in-guest mountpoints `/home/agent/share-ro` and `/home/agent/share-rw` are
  **unchanged**). See Migration for the on-disk move.
- **Config file format is now YAML.** All kanibako-owned config files are written
  and read as YAML (`*.toml` → `*.yaml`): `kanibako.yaml`, `project.yaml`,
  `config.yaml`, `workset.yaml`, `worksets.yaml`, `names.yaml`, `spawn.yaml`,
  `general.yaml`, and the crab configs. Keys and structure are identical to the
  former TOML — only the serialization changed. (`pyproject.toml` is Python
  packaging and is unaffected.)
- **Deferred (intentionally unchanged this release):** `group_auth`,
  `enable_vault`, and `layout` remain init-frozen project-identity fields in the
  `project.yaml` `[project]` meta (not moved to `box.*`); `allow_helpers` stays a
  box-level key. These may be exposed as `box.*` in a later release.

### Changed (v1.5.0 — terminology; BREAKING, pre-broad-release)

- **Project mode `local` → `default`** (BREAKING rename). The mode formerly
  written as `mode: local` in `project.yaml` is now `mode: default`.
  Existing on-disk breadcrumbs with `mode: local` are **auto-migrated** to
  `ProjectMode.default` on read via the back-compat map — no manual conversion
  needed for the mode field.
- **Default workset root display label updated.** The root column shown for
  the default workset in `kanibako workset list` is now `<default workset>`
  (previously displayed a legacy label).

### Migration (v1.5.0 — manual, one-off; no auto-migration)

There is **no migration code** — convert existing installs in a single pass:

1. **Rename config files** `*.toml` → `*.yaml` and **convert their contents to
   YAML** (same keys/sections; `[section]` → `section:` mapping, `k = "v"` →
   `k: "v"`; keep an explicit empty string as `k: ""`, never bare `k:`).
2. **Apply the key map** (old → new):

   | Old key | New key |
   |---------|---------|
   | `container_image` | `box.image` |
   | `crab_name` | `box.crab` |
   | `share_images` | `box.share_images` |
   | `paths_{data_path,boxes,crabs,comms,templates,ws_hints}` | `system.path.{data,boxes,crabs,comms,templates,ws_hints}` |
   | crab file `[state].X` | `[crab].X` |
   | project `[crab_settings].X` | `[crab].X` |

   (The Part-1 renames — `vault_enabled`→`enable_vault`,
   `helpers_disabled`→`allow_helpers` inverted, `default_args`→`run_args`,
   `auth`→`group_auth` boolean, the `agents/`→`crabs/` data dir, `[agent]`→`[crab]`
   — are already documented above and applied if migrating from pre-Part-1.)
3. **Rename vault subdirs** in every project/helper vault: `vault/share-ro` →
   `vault/ro` and `vault/share-rw` → `vault/rw` (`mv` by hand so the share-rw
   **data** is preserved, not orphaned). Guest mountpoints are unchanged.

## [1.4.0] - 2026-06-04

### Changed

- **Bundled templates are now local-build + CI-verified.** The bundled
  toolchain templates (`Containerfile.template-*`) are built locally on the
  user's host via `kanibako rig create <name> --template <name>`. CI now
  *verifies* them -- building each template and running its toolchain smoke
  checks, declared via a new `# kanibako-template-check: <cmd>` Containerfile
  header (sibling to the existing `# kanibako-template:` header) -- instead of
  publishing them. (Running the templates in CI for the first time surfaced and
  fixed three latent issues: the smoke step must bypass the base `ENTRYPOINT`;
  the `android` SDK is found via the image `ENV PATH` (non-login shell); and the
  `js` template pins `pnpm@9` since pnpm 10+ requires Node >=22.13 but the base
  ships Node 20.)
- **`rig create --template` honors the template's declared base.** Each
  template declares its base via `ARG BASE_IMAGE` (default `kanibako-oci`).
  `--template` builds on that declared base by default; `--base <image>` is now
  an explicit override (and prints a note when used).

### Removed

- **Stopped publishing `kanibako-template-*` images to GHCR.** The bundled
  templates are no longer pushed to any registry; they are local-only artifacts
  that CI build- and smoke-verifies. User-built custom rigs remain ordinary OCI
  images you can push to your own registry.

## [1.3.2] - 2026-06-04

### Fixed

- **`kanibako shell <box> -e KEY=VAL -- cmd` now applies `-e` vars when the box
  is already running.** When a persistent box was up, the shell-into-running
  shortcut exec'd the command without the per-run `-e`/`--env` vars, so the same
  command behaved differently depending on whether the box happened to be
  running (the vars were applied on a fresh launch but silently dropped on
  exec). The per-run env is now passed to the exec'd process in both cases.

## [1.3.1] - 2026-06-04

### Added

- **User-override templates are now discoverable.** `rig list` and
  `rig create --template` validation also scan the user-override containers
  directory (`$XDG_DATA_HOME/kanibako/containers/`) for
  `Containerfile.template-<name>` files, mirroring the override-first
  precedence already used when building. User-provided templates appear in
  `rig list` marked `(user)` and a user template overrides a bundled one of the
  same name. (#74b)

### Fixed

- **`kanibako rm --purge` no longer crashes on a started box.** A box whose
  shell directory contains files a rootless container created (owned by mapped
  subuids the host user cannot unlink) previously aborted `rm --purge` with a
  Python traceback. Such trees are now removed via the user namespace
  (`podman unshare`), with a clean warning if removal still cannot complete.

### Changed

- Maintenance: the CI container-image workflow now rebuilds only the bundled
  templates whose `Containerfile.template-*` changed (full rebuild only on a
  shared/base change), cutting build time (#74a). The e2e test harness gained a
  pinned-store pre-warm with diagnostics and a corrected timeout, plus new
  coverage for env forwarding, flag-after-positional parsing, shell-exec into a
  running box, `ps`/`ps -q`, and `rm --purge` (#74c, #79). No user-facing change.

## [1.3.0] - 2026-06-03

### Added

- **Bundled toolchain templates and `rig create --template <name>`.** Kanibako
  ships a curated set of toolchain templates that build on demand onto any base
  rig via `ARG BASE_IMAGE`: `jvm` (Java/Kotlin/Maven), `systems`
  (C/C++/Rust/cross-compilation), `js` (yarn/pnpm/bun/TypeScript), `dotnet`
  (.NET 8 LTS SDK), and `android` (Android SDK command-line tools + NDK).
  - `kanibako rig create <name> --template <template> [--base <variant>]` builds
    the bundled template non-interactively into a local `kanibako-template-<name>`
    image. Without `--template`, `rig create` keeps its interactive
    install-and-commit flow.
  - Templates are auto-discovered by the `Containerfile.template-<name>` filename
    convention (descriptions from a `# kanibako-template:` header); dropping such
    a file makes it appear in `rig list`, become buildable, and get published by
    CI with no code or workflow edits.
  - Prebuilt template images are published to GHCR as
    `kanibako-template-<name>-<variant>` for the `min`/`oci`/`lxc`/`vm` variants,
    via a dynamic CI build matrix.

### Changed

- Default and workset project modes were unified onto a single code path, carrying
  the distinction as data (a `ProjectGroup` descriptor) rather than control flow.
  Behavior-preserving; no user-visible change.

[Unreleased]: https://github.com/doctorjei/kanibako-cli/compare/v1.8.0...HEAD
[1.8.0]: https://github.com/doctorjei/kanibako-cli/compare/v1.7.2...v1.8.0
[1.7.2]: https://github.com/doctorjei/kanibako-cli/compare/v1.7.1...v1.7.2
[1.7.1]: https://github.com/doctorjei/kanibako-cli/compare/v1.7.0...v1.7.1
[1.7.0]: https://github.com/doctorjei/kanibako-cli/compare/v1.6.0...v1.7.0
[1.6.0]: https://github.com/doctorjei/kanibako-cli/compare/v1.5.1...v1.6.0
[1.5.1]: https://github.com/doctorjei/kanibako-cli/compare/v1.5.0...v1.5.1
[1.5.0]: https://github.com/doctorjei/kanibako-cli/compare/v1.4.0...v1.5.0
[1.4.0]: https://github.com/doctorjei/kanibako-cli/compare/v1.3.2...v1.4.0
[1.3.2]: https://github.com/doctorjei/kanibako-cli/compare/v1.3.1...v1.3.2
[1.3.1]: https://github.com/doctorjei/kanibako-cli/compare/v1.3.0...v1.3.1
[1.3.0]: https://github.com/doctorjei/kanibako-cli/releases/tag/v1.3.0
