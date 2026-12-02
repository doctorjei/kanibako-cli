# kanibako migration guides

Follow your destination release's manual guide; when skipping releases, work oldest-first.
The v1.8.0 guide's YAML examples describe that release, not today's owned format.

| Upgrading to | Guide |
|---|---|
| **v1.9.0** (from v1.8.0) | [Migrating to kanibako v1.9.0](#migrating-to-kanibako-v190) |
| **v1.8.0** (from v1.7.2) | [Migrating to kanibako v1.8.0](#migrating-to-kanibako-v180) |
| **1.6.0** (from pre-1.6.0) | [Migrating to kanibako 1.6.0](#migrating-to-kanibako-160) |

1.7.x needed no runbook — those releases moved no on-disk state. Their breaking CLI and
config notes are in the [CHANGELOG](CHANGELOG.md).

---

# Migrating to kanibako v1.9.0

## Owned documents read Yapyon and write YamlPlus

Owned config/settings, agent/default files, registries, and `spawn.yaml` read public
Yapyon and write YamlPlus, retaining `.cfg`/`.yaml`. No format selector or
legacy fallback exists. Native tool configs/workflows/templates stay native;
third-party stores, including Persona Grata's, are excluded. Do not convert every
`.yaml` file.

In 1.9.0's Python environment, preview selected legacy owned YAML as disposable
text: `kanibako.settings.config_io.convert_legacy_doc_text(text, *, source=None) -> str`.
`source` labels diagnostics, opening no path:

```bash
python -I - <<'PY'
from kanibako.settings.config_io import convert_legacy_doc_text

text = 'self:\n  model: sonnet\n  continue_mode: true\n'
print(convert_legacy_doc_text(text, source="disposable-agent.yaml"), end="")
PY
```

Text only: no discovery, file replacement, conversion CLI, key renaming,
or historical manual steps.

Normalization makes tuples lists, dates/timestamps ISO strings (preserving their
string spelling, including spaces/offsets), and bytes strings such as `"b'abc'"`.
References, environment expressions, and `~` paths stay unresolved strings.
Python-type/alias identity and source layout are not preserved; NaN/infinity is
outside scope.

Conversion retains comment occurrences and destinations; trailing comments may
precede values, and merge comments move to receiving mappings. Later registry
writes rebuild documents, lose user comments, restore the generated warning header,
and warn when dropping unknown top-level sections. Blank/comment-only bootstraps
stay unchanged.

New standalone markers contain the quoted YamlPlus string `"__STANDALONE__"`.
Raw markers stay accepted, never automatically rewritten. Raw-only
1.8.x readers, including released 1.8.0, cannot recognize quoted markers.
Before downgrading, hand-replace only the standalone marker with raw
`__STANDALONE__`. No unrestricted 1.8.x/new-reader round trip is promised:
older writers may re-emit legacy text. No 1.8.x shim.

## New workset names cannot be dunders

For new worksets—explicit, directory-derived, or imported—choose non-dunder names.
Names starting and ending with `__` (`__`, `___`, `____`, `__x__`, `__cache__`)
are refused before mutation; one-sided forms remain legal. Other name kinds,
virtual aliases, and reserved-name rules/cures stay unchanged. No automatic data
renaming/deletion occurs; legacy dunders may fail.

## Registered Persona Grata agents and one-shot credentials

Registered PG names use the public AgentStore API; explicitly named installed plugins
win collisions. Final winning manager credentials are fetched once, passed through
inherited pipes, and exported into the existing entrypoint's environment. The pipes
close before exec. No host token file, credential daemon, or lifetime wrapper is created.
Ordinary harness and `secret_path` delivery remain unchanged. A fresh launch retrieves
again; reattach does not. Independent exec shells do not inherit the startup environment.

## Remote editor suggestions follow creation-time targets

`kanibako code --remote` uses the container's `kanibako.target` label, not today's
agent selection. Existing containers are not backfilled: only an absent label
permits legacy `KANIBAKO_AGENT` parsing. Empty or invalid labels and missing plugins
suggest no extension; unreadable metadata seeds only the image/workspace config.
Image failure skips seeding; attach still proceeds.

Recreation records the newly selected target. Reconnects, supervisor restarts, and
exec leave the label unchanged. Attached configs remain image-shared and additive;
this change does not remove previously suggested extensions.

## The `auto_approve` launch refusal is removed

The v1.8.0 guide ("Settings keys renamed or retired") said a settings file still carrying the
retired boolean `auto_approve` refused the launch with a tailored cure that mapped your stored
boolean to the `access` tier (`true` → `full`, `false` → `restricted`) and printed the
level-appropriate `set`. That tailored cure was the one-release migration window, and it is now
closed.

On v1.9.0 a stored `auto_approve` is an ordinary undeclared stored key: the launch refuses it by
name with the generic §0 closed-keyspace error ("the keyspace is CLOSED … remove it BY HAND"),
so the box fails to start. Delete the `auto_approve` entry and set `access` to the tier you
meant (`true` → `full`, `false` → `restricted`).

---

# Migrating to kanibako v1.8.0

> **Audience:** a kanibako user on **v1.7.2** (the previous production release).
>
> v1.8.0 ships **no migration code**, by design: everything below is a manual step or a
> behavior note. Back up `~/.config/kanibako*` and your data directory, read the whole
> guide, then work top-to-bottom.
>
> **What a leftover key actually does.** It **stops the command** (see *An undeclared key in a
> settings file now stops the command, and the cure is a hand-edit*). The settings keyspace is
> closed, and in v1.8.0 that is enforced where the settings are *resolved* — so a retired or renamed
> key left stored in your files is not carried through inert any more: every command that builds the
> resolved view refuses and names the entry. A handful of keys carry a message written for them
> instead of the generic one, with the cure spelled out (see *Settings keys renamed or retired*).
> The retired `workset.meta` identity table refuses earlier still (see *A workset root no longer
> carries an identity table; an un-migrated root refuses*, and it is not a cascade key at all: it is
> the marker that makes a directory a workset root, and no longer lives in a settings file). ⚑ **The
> two surfaces that do not resolve handle it differently, and neither is silent**: `box show`
> without `--effective` never resolves, so it prints the entry MARKED as not a key rather than
> refusing, and `box get` / `workset get` refuse an undeclared name outright — rc 1, where v1.7.2
> answered `(not set)` at rc 0 (see *`box get` and `workset get` refuse a name that is not a key,
> and `show` marks the entry*).

Paths below: `<data>` is your kanibako data directory (default `~/.local/share/kanibako`;
whatever `config.data` points at if you moved it).

---

## 1. One page: what changed and what you must do

v1.8.0 is a deliberate **clean break** (no aliases, no deprecation window). Four released
config surfaces are removed outright: `box.agent_name`, `system.default_agent`, the `shared`
mount category, and `system.base_template`. Directory layouts also move, on the host and
inside boxes. In order of likely impact:

1. **Your first `kanibako start` (or `create`, or `agent reauth`) after upgrading is a hard error
   until you rename your config file and run `kanibako setup`.** While the v1.7.x
   `~/.config/kanibako_config.yaml` is in place and no v1.8.0 setup has run, the
   setup-compatibility gate hard-blocks (rc 1):
   `Error: /home/you/.config/kanibako_config.yaml is a kanibako v1.7 config file, which this
   version does not read. Rename it to /home/you/.config/kanibako.cfg, keep only its 'config:'
   table, then run 'kanibako setup' before agent commands.`
   Do it in that order: a `setup` run first clears the block but leaves your `config.data` and
   the other `config.*` paths unread (see *The bootstrap config files are renamed: `kanibako.cfg`
   and `base.cfg`*). This is deliberate — setup is what installs the new host-store layout (see *The
   upgrade gate: nothing new appears until `kanibako setup` runs*). Run `kanibako setup` once, right
   after upgrading. Headless: `kanibako setup --refresh-templates` (add `--agent <name>` to skip the
   menu). ⚑ Pass `--refresh-templates` on a headless run: a non-interactive setup that would
   update a shipped template file cannot ask about it, so it deliberately records nothing,
   prints `Setup Incomplete`, and exits **rc 1**, so setup is not recorded (see *The upgrade gate: nothing new appears until
   `kanibako setup` runs*). 🛑 **Rename one file, then check it, before you run that
   `kanibako setup`.** The bootstrap config file is `~/.config/kanibako.cfg` in v1.8.0; through
   v1.7.2 it was `~/.config/kanibako_config.yaml`, and nothing but that gate reads the old name (see
   *The bootstrap config files are renamed: `kanibako.cfg` and `base.cfg`*) — leave it as it is and
   every command that gate lets through runs as though you had never configured a host. So rename it
   first: `mv ~/.config/kanibako_config.yaml ~/.config/kanibako.cfg`. Then look at what is in it.
   Through v1.7.2 kanibako wrote settings there too: initializing a host emitted `system:` and
   `box:` tables, and setup recorded its marker as `system: setup_completed:`. In v1.8.0 that file
   may hold the `config.*` bootstrap paths and nothing else, and reading it refuses by name (see
   *Anything in `kanibako.cfg` that is not a declared `config.*` key stops the command*) — including
   when the command doing the reading is `kanibako setup`, which is why this comes first. So open
   the renamed `~/.config/kanibako.cfg` and look: **if any top-level table other than `config:` is
   in it, delete that table** — and if you ever hand-edited the `config:` table itself, read the key
   names under it, because an unrecognized one is refused now as well (see *Anything in
   `kanibako.cfg` that is not a declared `config.*` key stops the command*). A `setup_completed`
   marker is not worth carrying across: v1.8.0 refuses a v1.7.2 value as too old. ⚑ **Run `setup`
   straight after the rename.** The old file is the gate's only sign of a v1.7 host, so once it is
   renamed a forgotten `setup` gets the non-blocking advisory
   `kanibako isn't set up yet. Run 'kanibako setup' to get started.` instead of a stop. ⚑ **Let that
   `setup` choose a default agent; do not skip the menu.** v1.8.0 never picks an agent implicitly,
   so a host with no `system.agent` refuses every bare launch even when exactly one plugin is
   installed — which is what v1.7.2 launched for you (see *One installed agent is no longer picked
   for you*). The same section covers `pref.system.agent: null`, which means *no default is set* and
   refuses. If your v1.7.2 box ran a plain shell, it did so by NAMING the `no_agent` pseudo-agent
   (`box.agent_name: no_agent`); carry that across as `pref.system.agent: shell` and it keeps
   working.

2. **Every settings file except the system one must be renamed by hand, or it is silently not
   read** (see *Each settings file is now named for its tier: `box.yaml`, `workset.yaml`,
   `agent.yaml`*). Each cascade tier's file was called `settings.yaml`; each is now named for its
   tier — `box.yaml`, `workset.yaml`, `agent.yaml`. There is no compatibility read and no warning: a
   file left under the old name is invisible, and the box launches on defaults as though you had
   never configured it, which looks exactly like kanibako losing your configuration. It is the
   largest hand-migration in this release by file count. 🛑 `<data>/global/settings.yaml` is the
   system tier and must **not** be renamed.

3. **Your boxes will refuse to launch until you replace the agent-selection key.** Every box
   that ever chose an agent has `box.agent_name` stored; v1.8.0 refuses to launch such a box
   with an error that names the file and the exact fix (see *Settings keys renamed or retired*). One
   command per box: `kanibako box set pref.system.agent=<name>`. The system default moved too:
   `kanibako system set system.agent=<name>`. The older spelling `box.agent` — scalar (the
   pre-v1.6.0 `box.crab`) or table (the settable agent mirror) — is refused the same way, with its
   own cure per shape (see *Settings keys renamed or retired*).

4. **Every agent settings file needs one line deleted, or your boxes refuse to launch**
   (see *An agent's description is a settings key, and the agent file's `name:` is gone*).
   `kanibako setup` wrote a `name:` line into each `agents/<agent>/agent.yaml` it created — so every
   host carries them — and `name` is not a settings key. An undeclared entry in a settings file
   stops the command, by name, with the file and the line in the message. Delete the `name:` line
   from each file. Nothing replaces it: the three shipped plugins declare their own descriptions
   now, so `kanibako agent info claude` reads `Claude Code` after the edit exactly as before it
   (codex and goose read the spec's strings, which differ slightly from what setup wrote — *An
   agent's description is a settings key, and the agent file's `name:` is gone* has the table). If
   you had changed that line to a description of your own, it goes back as the key:
   `kanibako agent set <agent> label="My Claude"`.
5. **Upgrade the agent plugins WITH the base — never the base alone.** Upgrading only
   `kanibako-cli` while keeping v1.7.2-era agent plugins leaves those agents unusable: **no
   pre-1.8.0 plugin loads** on this base, so kanibako skips that agent with a named warning
   (`Warning: '<plugin>' failed to load and is being SKIPPED`) and the agent is unavailable
   (*Core module paths moved (package-ification) — the flat compatibility shims are DELETED*
   lists the affected plugin versions and why each fails). Upgrade via the `kanibako` meta
   package, or upgrade the plugins
   first (see *The kickoff — upgrade base and plugins TOGETHER*). Every plugin published
   **before** v1.8.0 pins no upper bound on `kanibako-cli`, so this is what an unpinned
   `pip install --upgrade kanibako-cli` gives you. ⚑ From v1.8.0 the plugins declare
   `kanibako-cli>=1.8.0.dev0,<2.0`, so pip refuses the mismatch instead of installing it — but that
   only protects you once the v1.8.0 plugins are the ones being resolved.

6. **Claude plugins and cache will look EMPTY unless you move two directories** before your
   first launch on v1.8.0 (see *Template and per-agent store moves*). Nothing errors — the box just
   sees empty dirs:
   `mkdir -p <data>/agents/claude/common && mv <data>/agents/claude/{plugins,cache} <data>/agents/claude/common/`

7. **The `commons` channel is now `common`** — on disk (host) and in-box
   (`~/channels/commons` → `~/channels/common`). Move the directories before you run `setup`,
   which otherwise makes an empty system `common/` beside your old, populated `commons/`; a
   workset's missing `common/` refuses the launch, naming it (see
   *Channel rename: `commons` → `common`*). Any scripts/notes of yours that reference the old path
   break silently.

8. **Instruction files move into the canon.** New boxes get `~/canon/{charter,handbook,notebook,
   workbook}` with a read-only skeleton; `~/playbook` is retired as the entry
   point. Existing boxes keep launching but their own `~/playbook` directives **silently stop
   being loaded** and need hand-triage (see *The canon books — where your instruction files now
   live*). The packaged book is named `charter`; the `1.8.0rc1` and `rc2` prereleases spelled it
   `bible`, and that rename leaves two hand-fixes behind on a box made by one of them (see *The
   packaged canon book is `charter`, and the handbook lost a level*).

9. **Two mounts at one destination now refuse to launch** where the more specific scope used
   to win silently (see *Mount collisions are now hard errors (a working config can start
   failing)*). The error says the rule changed and prints the exact YAML cure. Default installs are
   proven collision-free; only hand-added shares/binds can collide. After upgrading,
   `kanibako box show --effective` reports collisions without launching.

10. **Rename the `shared` category to `common` in your settings files** (e.g.
   `agent.claude.shared.plugins` → `agent.claude.common.plugins`). A leftover `shared` entry
   is not a key, so it stops the command rather than quietly dropping the bind it declared
   (see *Settings keys renamed or retired*; *An undeclared key in a settings file now stops the
   command, and the cure is a hand-edit*).

11. **Relative host paths in `workset share add` no longer resolve under the workset root at
    launch.** New adds are resolved and stored absolute at write time; **already-stored relative
    sources must be rewritten to absolute paths by hand** (see *Workset shares: relative host
    paths*). A bare-relative source anywhere in `bindings.ro`, `bindings.rw`, or `synced` is now
    **refused by name** rather than passed to podman, which never mounted the directory you meant —
    it created a named volume. In `common`, `caches`, and `seeded` a bare leaf is instead rooted
    under the declaring scope's store, so those entries start working (see *A bare-relative host
    source is refused, and a bare leaf is rooted where it is declared*).

12. **The box template root moved and restructured** (`global/base_template/` →
    `global/template/box/home/`). Existing boxes are untouched (seeded once, long ago). The
    forced `kanibako setup` (item 1) re-creates the NEW tree with **stock packaged content**,
    so new boxes do NOT seed empty — but **any customizations you made in the old
    `global/base_template/` are orphaned there, silently**: nothing reads the old directory,
    nothing warns about it, and new boxes seed the stock files instead of yours (see *Template and
    per-agent store moves*).

13. **System-scope binds/caches/secret pointers now live in ONE file** — `global/settings.yaml`,
    not `~/.config/kanibako.cfg`. If you ever hand-placed such entries in the config
    file (working around the old broken routing), move them (see *System-scope config now lives in
    ONE file*).

14. **A symlink anywhere in a template directory now fails box creation loudly** — if you
    symlinked template files into a dotfiles repo, replace them with real files or a bind
    (see *A symlink in a template directory now fails loudly*).

15. **If you use PERSONA agents, delete persona values you did not write yourself** from
    `agents/<node>/agent.yaml` — the store is now read live and a leftover synced value
    silently outranks it (see *Personas: the store is read live, and stray values in the agent file
    now win*). Also: a persona's whole `env` block now reaches the box, a rejected token is now a
    hard error on every `start`, and a generated agent settings file no longer carries `model` (see
    *Personas: the store is read live, and stray values in the agent file now win*; *A generated
    agent settings file no longer carries a model default*).

16. **If you pass flags to a box that may already be running, they are now refused instead of
    silently ignored** (see *Reattaching to a running box: flags are now refused instead of
    ignored*). `kanibako start -N <running box>` used to reattach you to the OLD conversation
    without a word; it now errors. Same for `--rig`, `-e` (except where a second process in the box
    will apply it — see *Reattaching to a running box: flags are now refused instead of ignored*),
    `--browser`, `--share-images`, `--no-helpers`, `--no-auto-auth`, `-C`, `-R`, `-M`, `-A`, `-S`,
    and an explicit `--persistent`/`--ephemeral`. The cure is the new
    **`kanibako --restart [box]`**, which stops the box and starts it again with your flags in
    force. Scripts that start boxes with flags are the thing to check. (Two upsides in the same
    change: a reattach no longer builds images or makes network calls it cannot use, and
    `--entrypoint` against a live box now runs your command in it as a second process instead of
    being dropped.)

17. **If anything you run deletes a box directory and lets the next `start` put it back, it now
    errors instead** (see *A launch never rebuilds anything*). A launch never rebuilds a box: with
    the registration intact and the box directory gone, `kanibako start` used to silently re-create
    and re-seed it. It now refuses and prints the command that rebuilds it
    (`kanibako create <workspace>`, or `workset disconnect`
    + `workset connect` for a workset member). A stale registration now claims its workspace's
    subdirectories too; at `$HOME` the cure is `kanibako box rm <name>`. In the same section:
    `kanibako box set box.<key>=<value>` from a directory that is **not** a box now errors instead of writing a
    settings file for a box that does not exist.

18. **Your `env` files are no longer read, silently** — and the bare `env.<VAR>` key is refused
    (see *The `env` family: the `env` FILES are gone and `env.<VAR>` is refused*). The three
    docker-style `env` files (`<data>/env`, the workset one, the per-box one) were dropped; every
    `VAR=value` line in them stops reaching your boxes. v1.7.2 seeded `COLORTERM=truecolor` into
    `<data>/env` on first run, so **essentially every pre-existing install has one of these files**.
    A launch that finds a non-empty one now prints a notice naming the file and the per-tier cure.
    Move each var with `kanibako system set system.env.<VAR>=<value>` (or the `workset`/`box`
    equivalent), then delete the file. ⚑ **One exception, and it is the `COLORTERM` line kanibako
    put there itself: do NOT move that one** — `COLORTERM` is a declared default now and passes your
    host's own value through (see *`COLORTERM` passes your host's value through, and is absent when
    your host sets none*), so it needs no key at all, and re-creating it at `system` scope would
    *refuse* your launches as a contested variable (see *An environment variable may be declared at
    ONE scope only*). Just delete the line with the file.

19. **You can no longer `set` or `reset` a bind entry from the CLI — edit the settings file
    instead** (see *Bind entries are edited in the settings file, not from the CLI*).
    `kanibako box set box.bindings.rw.home=/newhome` and
    `kanibako system set agent.claude.bindings.ro.launcher=/newsrc` both used to work; both now
    refuse, naming the key and the file to edit. **Nothing you have already configured stops
    working** — the keys are still declared, still read at launch, and the matching `get` still
    reads them back (`kanibako box get <box> box.bindings.rw`). Only the write verb is gone, and
    there is no CLI replacement. ⚑ One exception, and it is the example above: a binding at the box
    home is a separate change and does **not** keep mounting (item 21). If a script of yours
    repoints a bind, that is the thing to check. The other mount categories (`caches`, `seeded`,
    `common`, `synced`) are untouched and still settable at every scope.

20. **`workset share add` / `rm` lost their NAME argument** (see *`workset share`: the destination
    identifies a share, not a name*). `workset share add WS NAME host:guest` is now
    `workset share add WS host:guest`, and `workset share rm WS NAME` is now
    `workset share rm WS DEST` — the box destination, exactly as `share list` prints it. ⚑ **The
    stored shape changed too, and an old entry is MISREAD rather than rejected** — a two-element
    value now means `[source, options]`, so an old `name: [src, dest]` is read as a share at the
    NAME with the destination taken for mount options. Nothing lands in the wrong place: the launch
    fails at the container runtime rather than mounting, but it fails without naming the cause.
    **Re-add each existing share** (one command each), or edit the workset file to key on the
    destination. Scripts that call `workset share` are the thing to check, and so is anything that
    parses `share list`, whose columns are now `DEST / MODE / SOURCE`.

21. **If you gave a box a custom home with a binding at `~`, that box no longer starts** (see *You
    can no longer repoint a box's home with a binding*). The box home stopped being a binding — it
    is the foundation the rest of the mount set folds over — so an entry at `~` in any settings file
    is now a second claim on one place and refuses the launch by name. Nothing else moves: a binding
    *inside* home (`~/work`) is unaffected, and the mount a box receives at `~` is byte-identical to
    before. **The cure is `workset.boxes`**, the workset-scope key naming where box stores live,
    plus moving the directory yourself. Home also leaves the per-scope `bindings.*` listing in
    `kanibako box show --effective` and appears above it as a labeled foundation line.

22. **If the same environment variable is declared at two scopes, that box no longer starts**
    (see *An environment variable may be declared at ONE scope only*). `system.env.EDITOR` alongside
    `box.env.EDITOR` used to launch with the innermost scope's value and no word about the
    declaration it discarded; it now refuses, naming both keys. A variable is a slot with one value,
    and each scope acts in turn from the outside in — the same rule two bindings at one destination
    follow. **The cure is one owner:** delete one of the two keys. ⚑ Overriding is untouched — the
    *same* key in more than one file is the ordinary cascade and the nearest file still wins. ⚑
    **Check your persona if one of the keys is not in any of your files:** a persona's store config
    supplies `env:` entries as live agent-scope keys that are never written to disk (see *An
    environment variable may be declared at ONE scope only*; *Personas: the store is read live, and
    stray values in the agent file now win*).

23. **Every NAMED workset needs a one-time hand edit to its root `workset.yaml`, or it stops
    resolving** (see *A workset root no longer carries an identity table; an un-migrated root
    refuses*). The identity moved OUT of the root settings file and into the root `registry.yaml`,
    where the box membership already lives: `workset: {meta: {…}}` becomes a `workset:` table plus a
    name-keyed `projects:` map in `registry.yaml`. Until you do it, every command that has to
    resolve that workset **refuses**, naming both files and the exact move. ⚑ **This one is high on
    the impact list even though it sits low on this page:** it hits every workset made by v1.6.0 or
    v1.7.x, and there is no auto-migration. Primary-mode and standalone boxes have no such table and
    need nothing.

24. **A key kanibako does not declare, sitting in any settings file, now stops the command
    instead of resolving to nothing** (see *An undeclared key in a settings file now stops the
    command, and the cure is a hand-edit*). It used to parse, merge, resolve — and then be read by
    nobody, with no error and no warning. Every command that resolves settings refuses now, naming
    every offending entry at once and the files the resolve loaded. The cure is a hand-edit:
    `box reset <key>` cannot remove what is not a key, and `box show --effective` resolves through
    the same seam, so it refuses too. Most often this is a typo or a key retired by this release, so
    the fix is one deleted line. **`box get` and `workset get` refuse such a name too now — rc 1
    where v1.7.2 said `(not set)` at rc 0 — and `show` lists the offending lines so you know which
    ones to delete** (see *`box get` and `workset get` refuse a name that is not a key, and `show`
    marks the entry*). **`kanibako setup` stops at Step 3 and exits 1** when settings will not
    resolve, where it used to name a wrong cause and finish with `Setup Complete` at rc 0;
    `system diagnose` and `rig diagnose` print the refusal instead of `cannot check` (see
    *`kanibako setup` stops at a settings error instead of finishing, and the diagnostics name it*).

25. **An agent or persona name containing a `.` now hard-errors, and that node is stuck**
    (see *An agent or persona name may no longer contain a dot*). `kimi.k3+claude` was legal in
    v1.7.2. A node name is a keyspace segment and `.` is the key-path separator, so it is refused
    now — by *every* command that parses the ref, including any that might have fixed it. The rename
    is by hand and in order: the node's store directory under `<data>/agents/`, then
    `pref.system.agent` in each box's file and `system.agent` in the system one. Only persona names
    are affected; no plugin harness name has a dot.

26. **A `box:` table you once wrote into the SYSTEM settings file now steers every box** (see *A
    `box:` table in the SYSTEM settings file now takes effect*). `kanibako system set box.image=…`,
    `box.share_images=…`, and `box.shell=…` were accepted and stored in v1.7.2 and then read by
    nothing — the box scalars resolved on a path that never consulted that file. v1.8.0 resolves all
    three through the cascade, where the system file is a real level. Read
    `<data>/global/settings.yaml` before your first launch and delete anything under `box:` you did
    not mean to keep.

27. **Boxes created before v1.8.0 will not follow a changed default image; boxes created after it
    will** (see *`create` no longer stores the image it picked, and `--share-images` now does*).
    `create` used to store the resolved image into the new box's own settings file whether or not
    you passed `--image`; it now stores only what you pass explicitly. Nothing in the CLI labels the
    two halves — the presence of `image:` in a box's own `box.yaml` is the only tell.
    `--share-images` moved the other way and now *does* persist at create, and passing either flag
    to an already-existing box now prints a notice instead of doing nothing quietly.

28. **A path key set to a bare relative value — `workset.channelroot: comms` — is now refused
    instead of being anchored somewhere** (see *A bare relative path in a settings key is refused*).
    It used to mean *under the workset root* for the workset directory keys and *under your current
    directory* for every other path key; one key cannot have two answers, and a wrong guess here
    creates a directory that then holds your data. Respell as `{meta.workset.path}/comms` (the old
    workset-root reading, said out loud), `{config.data}/…`, an absolute path, `~/…`, or `{$XDG_*}/…`.
    Nothing kanibako ships uses this spelling, so this only bites a value you wrote by hand.

29. **Only if you ran a `1.8.0` prerelease: the packaged canon book was renamed `bible` →
    `charter`, and two things you own still spell the old path** (see *The packaged canon
    book is `charter`, and the handbook lost a level*). A claude box made by
    `1.8.0rc2` has eight hook commands under `~/canon/bible/general/scripts/hooks/` in its own
    `~/.claude/settings.json` — that file is the box's, seeded once at create, so the upgrade
    does not touch it and those hooks stop running. One `sed` per box fixes it. Any
    `bindings.ro` entry of yours pointing under `~/canon/bible/` now names a place nothing
    reads, and nothing warns about it. In the same section: the handbook's per-scope entry
    files moved up out of `directives/`, and a prerelease box's notebook stops loading until you
    rename its entry file and add one import to your handbook index. **Upgrading from v1.7.2 you
    have none of this** — the canon books are new in v1.8.0.

30. **A `.py` plugin you dropped in a `plugins/` directory is no longer loaded** (see
    *File-drop plugin directories are no longer a discovery route*). Package and install it, then
    delete the `.py` from `{config.data}/plugins/`, `<workspace>/box_data/plugins/`, or a
    standalone store's `plugins/`.

31. **A `run_args` you set for every agent now actually reaches every agent** (see
    *`agent.default.run_args` reaches a launch, and a per-agent value replaces it*).
    `agent.default.run_args` — the bare `run_args` spelling included — was settable at any scope and
    was listed by `show --effective`, and no launch read it: a box took its arguments from the
    agent's own settings file alone. It resolves through the cascade now, so flags you set once and
    saw no effect from start being passed. Read `run_args` off `kanibako system show --effective`
    before your first launch. A per-agent value replaces the default rather than adding to it.

32. **If one environment variable is named by both an `env` key and a `secret_path` key, that box
    no longer starts** (see *A variable named by both `env` and `secret_path` is refused*).
    `box.env.OPENAI_API_KEY` alongside `box.secret_path.OPENAI_API_KEY` used to launch, and the
    secret quietly won — an accident of the order the two mechanisms run in, never a rule. It now
    refuses, naming both keys, at every combination of scopes. **The cure is one owner:** keep
    `secret_path` for credential material and `env` for everything else, and delete the other key. ⚑
    **Check your persona if one of the keys is not in any of your files** — a resolved token pointer
    arrives as a live `agent.<agent>.secret_path.<VAR>` (see *Personas: the store is read live, and
    stray values in the agent file now win*). ⚑ `-e VAR=VALUE` is not a key and is not part of this
    pair.

33. **If you use `kanibako code --remote`, run it once after upgrading and accept the `dockerPath`
    update.** The `podman-dispatch` wrapper VS Code's `dev.containers.dockerPath` points at moved from
    `$XDG_DATA_HOME/kanibako/vscode-remote/bin/` to the cache root, `{system.cache}/vscode-remote/bin/`,
    on every install. One run, against any remote, regenerates it and re-points the setting; then
    delete `$XDG_DATA_HOME/kanibako/vscode-remote/`. A JSONC `settings.json` needs the line pasted by
    hand — see *The `code --remote` wrapper moved from the data store to the cache root*.

34. **A plain-shell box now writes the canon to `~/AGENTS.md`, overwriting a file already there,
    and on any persistent shell launch a `box.shell` with arguments (`bash -l`), or an
    `--entrypoint` given as one word with arguments (`--entrypoint "bash -l"`), stops working**
    (an ephemeral launch never accepted one, because podman's `--entrypoint` takes one program) —
    see *A plain-shell box writes the canon to `~/AGENTS.md`*.

35. **`kanibako shell -- <cmd>` now runs `<box shell> -lc <cmd>`, not `/bin/sh -c`, and several
    words are quoted as written, so a pipe or `$VAR` must be one quoted word** — see
    *`kanibako shell -- <cmd>` runs your box's login shell, and `--agent shell -- <cmd>` runs the
    command*.

36. **`$KANIBAKO_SHELL` is no longer read, and a host that still sets it gets no warning; set
    `box.shell` instead** — see *`$KANIBAKO_SHELL` is no longer read; set `box.shell` instead*.

37. **Stop every container still running under its pre-1.8.0 name before you rely on `stop --all`,
    `box list`, or `box ps`.** Container names are rendered anew as `kb-<workset>-<box>`, and those
    three commands see only the new names, so a container started by v1.7.x is invisible to them —
    `stop --all` reports nothing to stop and exits 0. Stop each one with `<runtime> stop <old
    name>` — see *Containers are renamed `kb-<workset>-<box>`; a pre-1.8.0 container is invisible*.

38. Smaller items: standalone boxes' `box get` got truthful (see *Standalone boxes: reads got
    truthful*); a box pointed at a new agent keeps the old one's credential files in its home (see
    *Credential residue when a box changes agent*); several never-released or expected-empty renames
    (see *Housekeeping: renames you almost certainly don't carry*); two `--null` CLI bugs fixed (see
    *Fixed: two `--null` CLI bugs*); a customized helper entrypoint script moves to
    `~/canon/notebook/scripts/helper-init.sh` (see *Helper boxes: the entrypoint script moved out of
    `playbook/`*); `workset show --effective` exits 1 on a working set file it cannot resolve, where
    it used to print what it could read and exit 0 (see *`workset show --effective` exits 1 on a
    working set file it cannot resolve*); a plain-shell box no longer takes `agent.default.model`
    or `agent.default.continue_mode` — see *The plain-shell store is `<data>/agents/shell/`, and
    `{$AGENT}` in a plain-shell box is `shell`*;
    `box duplicate --to default` is now `--to primary` and `--to workset` is now `--to named`, with
    no alias — see *`box duplicate --to` takes the mode names: `primary`, `named`, `standalone`*; a
    `bootstrap` of `null` or `""` no longer falls back to `tmux` but means no program — see *A
    `bootstrap` of `null` or `""` means no bootstrap program*; a config file that is one value or a
    list stops the command, naming the file — see *A config file that is one value or a list is
    refused instead of read as empty*; and `box move`, `convert`, `duplicate`, and `extract` copy a
    symlink as a symlink, not the file or directory it points at — see *`box move`, `convert`,
    `duplicate`, and `extract` copy a symlink as a symlink*; and a plugin's own default now beats
    your `agent.default.<key>` — for the shipped agents, from v1.8.0-rc2 only, claude's `transform`
    (and each agent's new `label`), so set those per agent; from v1.7.2 no shipped agent's key
    changes — see *An agent plugin's own default beats `agent.default`*; `box rm` no longer removes
    a workset — use `workset rm` — see *`kanibako box rm <name>` no longer removes a workset*; a
    plugin row built in Python with no `default` now inherits your `agent.default.<key>` instead of
    shadowing it with `""` — see *A `TargetSetting` built in Python with no `default` inherits
    `agent.default`*; `set --null` at a path key exits 1 and writes nothing — see *`set --null` at a
    path key is refused at the door*; and a bare `create` over an interrupted create refuses, so
    finish it with `create --recover` — see *`create` refuses an interrupted create; finish it with
    `--recover`*; and `workset connect` exits 1 for a source that is not an existing directory — see
    *`workset connect` refuses a source that is not an existing directory*; and `workset connect`
    exits 1 for a directory inside the working set that is not an existing `workspaces/<name>` leaf,
    or that is already a box's workspace — see *`workset connect` no longer creates a project*; and
    a box designation that cannot be a box name (`.hidden`, `foo.`) is a path — see *A designation
    that cannot be a box name is a path*; and `set` refuses an empty `workset.boxes` or one ending
    in `/` — see *`workset.boxes` is refused at the door at a value the launch refuses*; and a
    `system.*` path value referencing outside its tier is refused at `set` — see *A system path
    value referencing outside its tier is refused at `set`*; and a `set` whose reference names a
    key set resolved later is refused — see *A `set` whose reference names a later key set is
    refused*; and `set` refuses, unless `--force`, while a settings file it reads stores an entry
    that is not a key — see *`set` refuses while a settings file it reads stores an entry that is
    not a key*; and a `null` at `box.image`, `box.share_images`, or `box.enable_vault` that wins the
    cascade is refused at launch and at `set --null` — see *A `null` at a box scalar with a value
    default is refused, not defaulted*; and a `null` at `access`, `allow_helpers`, `continue_mode`,
    `bootstrap`, `transform`, or `label` is refused at launch and at `set --null` instead of taking
    the default — see *A `null` at an agent key with a default is refused*; and `create <name>`
    under a named workset's root makes a named box of that workset, refusing a path, a bare
    `create`, and `--standalone` there — see *`create` inside a named workset's path space*; and
    `create` refuses a directory a named box holds as its workspace — see *`create` in a directory
    connected to a workset is refused*; and an endpoint is read and stored as written, so a `\` that
    escaped a character in it must go — see *An endpoint is text: remove a `\` you wrote to escape a
    character in it*; and `system set`, `get`, and `reset` on an `agent.<node>.…` key work on the
    system settings file, not the agent's own file — see *`system set agent.<node>.*` writes the
    system settings file*.

39. **A `workset.*` directory key in the system settings file now reaches every command, and a value
    there that names no working set (`workset.boxes: /srv/kb`) makes the commands that read it exit
    1 until you change it with `system set` or `system reset`.** A box created under the default
    directory is not moved for you; `start` prints the move — see *`workset.*` directory keys set
    with `system set` now reach every reader* and *A working set directory value in the system
    settings file must name its working set*.

40. **A working set v1.7.x registered as `primary` or `standalone` now refuses every command that
    loads it, and the refusal prints the commands that register it again under another name** — see
    *A working set named primary or standalone must be registered again*.

41. **A working set v1.7.x registered under a case variant of `default` now refuses every command that
    loads it, and the refusal prints the commands that register it again under another name; such an
    entry whose directory is gone, or that points at the primary working set, is removed from the
    registry with a note instead** — see *A working set named default must be registered again*.

42. **`box duplicate --to standalone` of a workset box puts the workspace at `<dst>/workspace/`, and a duplicate or
    convert now carries a symlinked workspace or vault as a link to its target instead of a copy of its contents;
    a box is identified by its path as given, so a directory reached through a different symlink is not that box** —
    see *A duplicate or convert keeps a symlinked workspace or vault as a link*.

43. **A command that names a box after its directory refuses a directory name that is not a valid box name (`my
    project`, `-x`): `create`, `workset connect`, `box duplicate`, `box extract`, `box move`, `box convert`, and
    `fork`** — see *A box named after its directory must have a valid box name*.

44. **A box name is ASCII-only: a letter, digit, or `_`. `create --name café` is refused, and so is a
    box named after a directory named `café`** — see *A box name is ASCII-only*.

45. **The tweakcc cache mounts at `~/.kanibako/cache/tweakcc` in the box and its helpers; its host directory
    moved, so the first start re-patches the binary once.** Nothing to do unless a helper script read the old
    path — see *The tweakcc cache mounts at `~/.kanibako/cache/tweakcc` in the box*.

46. **`box remap` onto another box's workspace or standalone root exits 1 even with `--force`; into, or onto a
    directory holding, another box's tree it needs `--force`** — see *`box remap` onto another box's path is
    refused*.

47. **A `box purge` that cannot remove something exits 1 and parks the box; v1.7.x could exit 0** — see
    *A `box purge` that cannot remove everything exits 1 and parks the box*.

48. **`box purge` and `box rm --purge` exit 1 on a running box unless `--force`** — see
    *`box purge` and `box rm --purge` refuse a running box*.

49. **kanibako no longer needs tmux on the host; a plain `start` is persistent without it** — see
    *`start` no longer looks for tmux on the host*.

50. **The goose, claude, and codex VS Code panels use the box's own permission setting, not the box's `access` tier.**
    The launched agent still gets the tier — see *The VS Code panel uses the box's own permission setting*.

51. **`create` inside, or holding, another box's workspace, standalone root, or store needs `--force`; on another
    box's workspace or standalone root it exits 1 even with `--force`** — see *`create` on another box's path is
    refused*.
52. **A box, workset, agent, persona, or harness name may not hold `-` or `.`, or start with a digit. A box or
    workset you named `my-box` before is refused at `start` until you rename it; a box kanibako names after
    a directory writes `_` for each `-` and `.`** — see *Names are ASCII letters, digits, and `_`*.
53. **`kanibako shell`, `box info`, `config reset`, and `agent info` read the values an agent settings file sets
    under `self:`; a value an agent launch refuses now stops `kanibako shell` and `box info`** — see *Every command
    reads an agent settings file's own values*.
54. **`box move`, `box convert`, `box duplicate`, `workset create`, and `workset connect` into another box's
    tree need `--force`; a move that carries another box away, `duplicate --force` onto another box's
    workspace or root, and `workset connect` onto a standalone box's own workspace exit 1 even with
    `--force`** — see *`move`, `convert`, `duplicate`, `workset create`,
    and `workset connect` on another box's path are refused*.
55. **`workset connect --force` removes a standalone box's `registry.yaml` mark, so after
    `workset disconnect` the directory is a plain one, not a standalone box** — see *`workset connect
    --force` removes a standalone box's marker*.
56. **`-e VAR=value` now beats a `secret_path.VAR` key for that launch; the secret used to win** — see *`-e`
    beats a `secret_path` key*.
57. **A reference is written in braces — `{a.b.c}` for a key, `{$NAME}` for a variable — and an old
    `@a.b.c` or `$NAME` that kanibako recognizes stops the command** — see *References are braced:
    `{a.b.c}` names a key and `{$NAME}` a variable*.
58. **A persistent box (a plain `start`, or `start --detach`) has helpers; the helper hub keeps running
    until the box stops. In a box the socket is `~/.kanibako/state/hub/helper.sock`** — see *A
    persistent box has helpers, and the helper socket moved into `~/.kanibako/state/hub/`*.
59. **A `model: ""` in a settings file now passes the empty model; write `null` to pass none** — see
    *An empty `model` now passes the empty model*.
60. **A persona store config's `"model": null` or `""` now beats `agent.default.model`: `null` passes no
    model, and `""` passes the empty model unless the harness plugin declares `empty: omit`** — see *A
    persona's `null` model means its own default, and `""` means no model*.
61. **`workset.registry` is no longer a setting, and a standalone box is marked by a `registry.yaml`
    holding `__STANDALONE__`; a stored `workset.registry` or `registry: null` stops the command** — see
    *The workset registry is a fixed file, and a standalone box is marked in it*.
62. **A directory under `workset.workspaces` that `registry.yaml` does not list is not a member** — see
    *An unregistered directory in a working set is not a member*.
63. **A plain `None` in a settings file or in `set <key>=None` is `null`; quote it to mean the text**
    — see *A bare `None` is `null`, in a settings file and in `set`*.

---

## 2. Per-area detail

### 2.1 Settings keys renamed or retired

| old (v1.7.2) | new (v1.8.0) | left in place, it is… |
|---|---|---|
| `box.agent_name` | `pref.system.agent` (workset/box files only) | **hard launch error** (below) |
| `box.agent` (scalar — the v1.6.0 rename of `box.crab`) | `pref.system.agent` (workset/box files only) | **hard launch error** (below) |
| `system.default_agent` (stored as `agent: default: default_agent:` in `global/settings.yaml`) | `system.agent` (same file, `system: agent:`) | **hard launch error** (below) |
| `<scope>.shared.<name>` (the `shared` mount category) | `<scope>.common.<name>` | **hard refusal** at the resolve (see *An undeclared key in a settings file now stops the command, and the cure is a hand-edit*) |
| `system.base_template` | `system.template` (and it now names a template ROOT — *Template and per-agent store moves*) | **hard refusal** at the resolve (see *An undeclared key in a settings file now stops the command, and the cure is a hand-edit*) |
| `@meta.runtime.ws_settings` (reference target) | `{meta.workset.settings}` | plain text: a bare-relative path refusal in a path value, silent elsewhere (below) |
| settable `box.agent.*` mirror (a `box: agent:` **table**) | read-only `meta.box.agent.*` read-back; write via `pref.agent.<agent>.<key>` | **hard launch error** (below); write verbs refuse with the pref cure |
| `auto_approve` (the boolean permission switch) | `access` — a tier, `restricted` \| `editing` \| `full` | **hard launch error** of its own, mapping your stored boolean to a tier (below) |
| `workset.registry` | read-only `meta.workset.registry`, fixed at `<workset root>/registry.yaml` | **hard refusal** of its own, naming the cure (see *The workset registry is a fixed file, and a standalone box is marked in it*) |

**What a stale stored key actually does, per surface** (measured on the shipped code):

| surface | behavior |
|---|---|
| launch / `box show --effective` | **hard refusal**, naming the entry and the files the resolve loaded (see *An undeclared key in a settings file now stops the command, and the cure is a hand-edit*) |
| `box show` / `workset show` / `system show` (stored view) | **listed and marked** — the entry is printed under an `(undeclared …)` heading naming the file (see *`box get` and `workset get` refuse a name that is not a key, and `show` marks the entry*) |
| `kanibako box get <box> <stale key>` | **loud** — refused naming the key and why, rc 1 (see *`box get` and `workset get` refuse a name that is not a key, and `show` marks the entry*) |
| `kanibako workset get <workset> <stale key>` | **loud** — refused naming the key and why, rc 1 (see *`box get` and `workset get` refuse a name that is not a key, and `show` marks the entry*) |
| `kanibako box get <stale key>` (no box argument) | `Error: Unknown project or workset: '<key>'` — the unknown key is taken for a project name |
| `kanibako system get <stale key>` (typed) | **loud** — refused naming the key and why, rc 1 (see *`box get` and `workset get` refuse a name that is not a key, and `show` marks the entry*) |
| `kanibako system set <stale key>` (typed) | **loud** — refused naming the key and why, rc 1; nothing is written |
| `box.agent_name` / `box.agent` / `system.default_agent` stored anywhere in the cascade | **hard refusal** at launch and in `box info`, carrying that key's OWN message and cure (below) |
| `auto_approve` stored in the system settings file | **hard refusal**, likewise with its own message and cure (below) |

**The retired agent-selection keys get a refusal of their own**, carrying the cure rather than
just the name, because a guessed agent would silently run a *different* agent and seed that
agent's credentials into your box. The launch error (verified verbatim on a scratch box; `box
info` and `box show --effective` stop with the same message instead of printing their report):

```
'box.agent_name' is RETIRED and is still set in the box settings file <path> (as `box: agent_name:`).
The RULE CHANGED in kanibako 1.8.0: a box no longer names its agent with a key of its own — it
REQUESTS one at the key that resolves earlier (`pref.system.agent`, spec §2h), and the system
default is now `system.agent` (§2g). Refusing rather than running: kanibako cannot tell which
agent you meant, and guessing would launch a DIFFERENT agent and seed that agent's credentials
into this box.
  Delete the `box: agent_name` entry from <path> FIRST — and `box:` with it, if that leaves it
  empty: a table left with nothing under it parses as null, and a null there is refused the same
  way. The fix below is a `set`, and §2a refuses a write that collides with a retired entry still
  stored in the files it reads.
  Fix: kanibako box set <box> pref.system.agent=claude
```

⚑ **The delete comes before the fix, and it names the parent tables too.** The `set` resolves
through the settings cascade, and §2a refuses a write that collides with a retired entry still
stored in the files it reads — so the stale line has to go first. And a table left with nothing
under it parses as `null`, which is refused in its own right: deleting only the leaf can strand
`box:` here, or `agent: default:` / `agent:` on the system-key cures, in exactly that state — and
the fix the same message printed then fails with nothing pointing at the cause. Take the parents
with the leaf when the leaf's removal empties them.

⚑ **This is the message you get, even though the check that stops you is the one in *An undeclared
key in a settings file now stops the command, and the cure is a hand-edit*.** A retired key is an
undeclared key too, so the closed-keyspace refusal reaches it first — and before printing its own
text it asks whether anything more specific is known about the file, which for these keys there is.
It asks only of the tables the file actually contributes: a block your settings drop before the
merge (§0 directional enforcement, or a `pref:` outside a workset or box file) never supplies the
message, because a cure for a line that was already doing nothing would send you to fix the wrong
thing. Once the box is resolved (`start`), the cure names it as it resolves anywhere:
`<workset>/<box>` for a named member, the root path for a standalone. Earlier (`box info`), it is a
`<box>` / `<workset>` placeholder; use the file path.

The cure is level-appropriate, with your own stored value interpolated so it is copy-pasteable.
It names the verb that matches the file it found the key in, and always carries that verb's
subject:

- `box.agent_name` in a **box** settings file:
  `kanibako box set <box> pref.system.agent=<value>`
- `box.agent_name` in a **workset** settings file:
  `kanibako workset set <workset> pref.system.agent=<value>`
- `box.agent_name` in a **system or agent** file: REMOVE it — a request may be written ONLY in
  a workset or box settings file (spec §2h), so this key has no equivalent at that scope. If
  you meant the host-wide default: `kanibako system set system.agent=<value>`. If you
  meant one box, set the request in THAT box's settings file:
  `kanibako box set <box> pref.system.agent=<value>`.
- `system.default_agent` (anywhere): `kanibako system set system.agent=<value>`

**`box.agent` is refused too, and which refusal you get depends on the value's shape.** One
spelling in your file, two different retired keys behind it — kanibako tells them apart by what
the leaf holds, because they were retired for different reasons and the cures point at different
places:

- A **scalar** (`box: {agent: claude}`) is the old agent-*selection* key — `box.crab` renamed to
  `box.agent` in v1.6.0, then to `box.agent_name`. It gets the same message and the same
  `pref.system.agent` cure as `box.agent_name` above, with `box.agent` as the name.
- A **table** (`box: {agent: {model: sonnet}}`) is the settable agent *mirror*, the row in the
  table at the top of this section. You were not naming an agent, you were tweaking one, so the
  message says so and the cure is the `pref.agent.<agent>.<key>` request:

```
'box.agent' is RETIRED and is still set in the box settings file <path> (as `box: agent:`).
The RULE CHANGED in kanibako 1.8.0: a box no longer carries a SETTABLE mirror of its agent's
settings — it REQUESTS a tweak with `pref.agent.<agent>.<key>` (spec §2h) and reads the effective
value back at the read-only `meta.box.agent.<key>` (§2b). Refusing rather than running: an
undeclared key is not read at all, so this box would come up on the agent's UNTWEAKED settings and
every override in this table would silently vanish.
  Delete the `box: agent` entry from <path> FIRST — and `box:` with it, if that leaves it empty: a
  table left with nothing under it parses as null, and a null there is refused the same way. The
  fix below is a `set`, and §2a refuses a write that collides with a retired entry still stored in
  the files it reads.
  Fix: kanibako box set <box> pref.agent.<agent>.model=sonnet
```

The mirror cure is level-appropriate the same way the selection cure is, and it names **every**
leaf your table holds, one request each:

- In a **workset or box** settings file: `kanibako box set <box> pref.agent.<agent>.<key>=<value>`,
  or `kanibako workset set <workset> pref.agent.<agent>.<key>=<value>` from a workset file.
  ⚑ `<agent>` stays a placeholder — this check runs *before* kanibako picks an agent, so
  substitute the agent you mean yourself.
- In a **system or agent** file: REMOVE it — a request may be written only in a workset or box
  file (spec §2h). To tweak an agent everywhere, set it on the agent itself:
  `kanibako agent set <agent> <key>=<value>`.

⚑ **This is the change most likely to surprise you**, because until now a `box: agent:` table was
*inert*: the box launched, the table was silently discarded, and nothing told you your override
was doing nothing. That silence is what was fixed — the box refuses to launch instead. If you have
been running such a box and were happy with it, you were running the agent's untweaked settings all
along; the refusal tells you what you actually asked for and how to ask for it now.

**`auto_approve` gets its own refusal too, and it is a permission key**, which is why it is not
left to the generic *An undeclared key in a settings file now stops the command, and the cure is a
hand-edit* message: an undeclared key is not read at all, so a box you deliberately restricted would
have come up at the default tier — permissive — with nothing said. The refusal translates your
stored boolean rather than making you look the mapping up (`true` → `full`, `false` → `restricted`),
and the cure matches the file it found the key in:

```
'auto_approve' is RETIRED and is still set in the system settings file <path> (as `agent.claude.auto_approve`).
The RULE CHANGED in kanibako 1.8.0: the permission axis is no longer a boolean — it is the TIER key
`access` (restricted | editing | full, default full). Refusing rather than running: an undeclared key
is not read at all, so this box would come up at the DEFAULT tier and a deliberately restricted box
would silently run permissive.
  Your stored `auto_approve: true` means `access: full` (true → full, false → restricted).
  Delete the `agent.claude.auto_approve` entry from <path> FIRST — and `agent: claude:` / `agent:`
  with it, if that leaves them empty: a table left with nothing under it parses as null, and a null
  there is refused the same way. The fix below is a `set`, and §2a refuses a write that collides
  with a retired entry still stored in the files it reads.
  Fix: kanibako system set access=full
```

An unparseable stored value maps to no tier, and the message then names the three you may choose
from rather than guessing one for you. Where the key sits decides the cure, and the VERB is the
tier — `kanibako agent set <agent> access=<tier>` for the agent's own `agent.yaml`,
`kanibako box set <box> pref.agent.<agent>.access=<tier>` in a box file,
`kanibako workset set <workset> pref.agent.<agent>.access=<tier>` in a workset file, and
`kanibako system set access=<tier>` for the system or `/etc` base file. Pasting a `box set` line
at a workset would either hunt for a box named after the key or write to whatever box your cwd
resolves to, so the verb is not interchangeable.

⚑ **Two spellings are answered differently, and one of them is not answered at all.** A request
written as `pref.agent.<agent>.auto_approve` still stops the launch, but as a *request whose target
is not a key* — it names the file and the level without translating your boolean, so set
`pref.agent.<agent>.access` instead. An `agent: <name>: auto_approve:` table in a **workset or box**
file is a different case: a file may not set a containing scope's keys (§0), so that table was never
read at all. It is dropped with a warning rather than refused — if you put one there, it has been
doing nothing since you wrote it, and deleting it changes nothing.

Notes:
- An **empty** leaf (`box: agent_name:` with no value) still counts as the retired key and is
  refused the same way (verified).
- The new on-disk shape of a request is a **nested table** in the box's `box.yaml` or the workset's
  `workset.yaml` (`pref: {system: {agent: <name>}}`) — never a dotted literal; `kanibako box set`
  (or `kanibako workset set <workset>`) writes it for you.
  Suppression ("this box runs no agent") has its own spelling: `kanibako box set --null
  pref.system.agent`. `--null` writes a real YAML `null`; the sibling `reset` VERB
  (`kanibako box reset <box> <key>`) instead *removes* the entry. ⚑ There is no `--reset` flag.
- A stale `box: {agent_name: ""}` row may also sit in `~/.config/kanibako.cfg` — old
  versions wrote it into every freshly-initialized host. Nothing ever read it there, and it does
  **not** trigger THIS section's launch refusal (verified) — but that file may no longer carry a
  `box:` table at all, so it stops every command and names `box.agent_name` (see *Anything in
  `kanibako.cfg` that is not a declared `config.*` key stops the command*). Deleting it is required
  now, not tidiness.
- **`shared` → `common`:** rename the category token in your settings files, keeping scope,
  agent name, entry name, and value (`shared:` table → `common:`). There is no alias.
- **Underscore key spellings are gone — type the dots.** `kanibako system set box_image=…` used to
  be accepted as a second spelling of `box.image`, and so did the flat form of every other routed
  key (`box_enable_vault`, `system_agent`, `workset_channels_broadcast`, …). It only ever half
  worked: `set` and `reset` took it, `get` answered `Error: unknown config key: box_image` for the
  same string, and the two spellings wrote **different files** — the flat form landed in
  `~/.config/kanibako_config.yaml`, which sits *underneath* the system settings file the dotted
  form writes, so which spelling you typed decided which value won. The flat form is now refused by
  name at every verb, and a successful `set` echoes the dotted key back. **Nothing on disk changes**
  — no release ever stored the underscore spelling, only accepted it as input — so the only thing
  to update is any script or habit that types one.

### 2.2 Mount collisions are now hard errors (a working config can start failing)

Until v1.8.0, two entries landing on one in-box destination were resolved silently (the more
specific scope won). v1.8.0 refuses instead. Your files did not change; **the rule did** —
and the error says so. Two cases flip from silent to fatal:

**Two explicit bindings at one destination** (verbatim template):

```
Two bindings target the same box destination '<box_dest>':
<the colliding keys and their sources, one per line>
A destination may be bound exactly once. Choosing one silently would give you a
read-only mount where the other declaration asked for read-write.

⚑ THIS RULE CHANGED IN kanibako 1.8.0. Until 1.8.0 the more specific scope won, silently — a
configuration that launched before can refuse to launch now. Your files did not change; the
rule did.

To change what occupies a destination you must SUPPRESS the entry you do not
want and then declare the one you do. An override is not enough: these are two
different KEYS, so both survive the cascade. Set the unwanted key to null in the
settings file for its scope (a file may write its own scope and the scopes it
contains):

Either entry may be the one you keep — the block below suppresses '<key>';
use whichever key you do NOT want.

<scope>:
  <group>:
    <name>: null
```

**A `common`/`caches` entry landing on a destination an explicit binding already occupies**
(verbatim template; the explicit binding survives, the derived extension is refused):

```
'<extension key>' extends onto '<box_dest>', which
'<base key>' already binds.
'common', 'caches' and 'seeded' are ABSTRACT declarations: each derives a
bindings.rw entry. The explicit binding is the BASE and survives; the derived
extension is refused.

⚑ THIS RULE CHANGED IN kanibako 1.8.0. Until 1.8.0 a 'common' silently overrode a binding at
the same destination, and a 'caches' silently lost to one — two abstractions, two opposite
silent outcomes. Both are now refused.

<the same suppress-then-add block as above>
```

(When the entry being suppressed is agent-scope, the message adds: *"⚑ In the per-agent
settings file itself the node is spelled 'self.<node>' rather than 'agent.<node>'; the form
above is what a CONTAINING scope's file writes."*)

Practical notes:
- **The cure is a hand-edit of the owning scope's YAML file.** There is deliberately no CLI
  verb for suppression of another scope's key; the message prints the exact YAML.
- A same-scope abstraction-vs-abstraction overlap now **warns** at every launch (not fatal).
- **Default installs cannot hit this** — all twelve shipped configurations were verified
  collision-free byte-for-byte, with standing tests keeping them that way. Exposure is
  limited to `workset share` entries, `set`s you ran at any scope, and hand-written
  settings-file entries that duplicate a destination.
- **Check before you hit it:** `kanibako box show --effective` (new in 1.8.0) resolves the
  real launch pipeline and *reports* any collision in its output instead of raising — run it
  per box after upgrading.

### 2.3 Channel rename: `commons` → `common`

One word now names both the mount category and the channel. Three things move at once:

| what | old | new |
|---|---|---|
| system channel dir (host) | `<channelroot>/commons` | `<channelroot>/common` |
| workset channel dir (host) | `<workset>/channels/commons` | `<workset>/channels/common` |
| in-box path (every agent, every session) | `~/channels/commons` (and `~/channels/workset/commons`) | `~/channels/common` (and `~/channels/workset/common`) |
| settings keys | `system.channels.commons`, `workset.channels.commons` | `…channels.common` |

What you must do, **before your first launch on v1.8.0**:
1. `mv commons common` at the system channel root and in every workset's `channels/` dir.
   (If you run `setup` first, it makes an empty system `common/` beside your old, populated
   `commons/`; a workset's missing `common/` refuses the launch, naming it.)
2. If you ever set a `…channels.commons` key (`kanibako workset set <workset>
   workset.channels.commons=<path>`, or `kanibako system set system.channels.commons=<path>`):
   the stored value is now **orphaned** — the launch silently ignores it and reverts to the
   default location. Edit the settings file and rename the nested `channels: commons:` slot to
   `common:`. (Typing the *old key* at the CLI is loud — `Error: 'workset.channels.commons'
   cannot be set: 'workset.channels.commons' is not a declared key`, followed by the declared
   slots — but nothing at launch tells you about a stored one.)
3. Fix your own boxes' notes/scripts that reference `~/channels/commons` — they break silently.

The packaged agent guide (now the canon charter) is updated by the upgrade itself.

### 2.4 The canon books — where your instruction files now live

The per-box instructional layout (`~/playbook` + `~/notebook` + `~/workbook`, entered via the
playbook) is replaced by a four-book **canon** under one root, entered at
`~/canon/COLLECTION.md`:

| book | in-box path | contents | writable? |
|---|---|---|---|
| charter | `~/canon/charter/` | packaged core guidance, per-chapter (`general/`, `workset/`, `box/`), plus a per-agent chapter (`charter/agent/`, from your agent plugin) | **no** (bound read-only from the packages) |
| handbook | `~/canon/handbook/` | host-side guidance, assembled from per-scope chapters: `general/` from the system store, `agent/`, `workset/`, `box/` from each scope's own `canon/handbook` contribution | **no** (bound read-only from the host) |
| notebook | `~/canon/notebook/` | box-specific directives/procedures (seeded at create) | yes (box-owned) |
| workbook | `~/canon/workbook/` | box working state (devnotes, plans, tasks…; seeded at create) | yes (box-owned) |

The delivery is a set of **sibling binds onto mountpoints the box home already contains**: the
charter and `COLLECTION.md` come from the base package, the `charter/agent` chapter from your
agent plugin, the handbook chapters from the host (`<data>/global/canon/handbook` for `general`;
`<data>/agents/<agent>/canon/handbook`, `<workset>/canon/handbook`, and the box store's own
`canon/handbook` for the per-scope chapters — each per-scope chapter is skip-if-absent). The
host-side handbook is ordinary user-owned content: edit it freely; that is where host-shared
guidance now lives.

What a v1.7.2 user needs to know:

- **New boxes get a protected skeleton.** `box create` builds a canon skeleton in the box home
  (chapter mountpoints plus 0-byte import-fallback files, so the entry chain resolves even before
  content is bound), and launch binds `~/canon` read-only over it. Consequences you should not
  mistake for bugs: an agent cannot create, rename, or delete anything under `~/canon` except
  inside `notebook/` and `workbook/`, which are writable but cannot themselves be removed.
- **Existing boxes keep launching** (including on LXC — the launch self-heals missing canon
  mountpoints rather than dying on crun's mkdir limitation), and they receive the new charter +
  `COLLECTION.md` automatically at their next launch after the upgrade, because those are
  package binds. **But** the directive chain now *enters* at `~/canon/COLLECTION.md`, and the
  handbook it reaches imports the notebook from `~/canon/notebook` — which an existing box never
  had seeded. Net effect: an existing box gains the new charter/handbook and **silently stops
  loading its own `~/playbook`/`~/notebook` directives.** Nothing errors, and the missing
  notebook is skipped without a warning.
- **Migrating an existing box is a hand job, deliberately.** The recipe:

  | from (box home, still on disk) | to |
  |---|---|
  | `home/playbook/general/**` | `<data>/global/canon/handbook/general/**` (host) |
  | `home/playbook/agents/default/**` | `<data>/agents/<agent>/canon/handbook/**` (host) |
  | `home/playbook/workset/**` | `<workset_path>/canon/handbook/**` (host) |
  | `home/notebook/**` | `home/canon/notebook/**` (in the box home) |
  | `home/workbook/**` | `home/canon/workbook/**` (in the box home) |
  | `home/playbook/box/**`, `home/playbook/agents/directives/**` | no single destination — triage by hand, see below |
  | `home/playbook/CONTENTS.md` | nothing to carry — the canon index (`~/canon/COLLECTION.md`) supersedes it |

  The first three rows leave the box entirely — a handbook chapter is host content,
  contributed by a scope, not stored in the box. Triaging is yours to do: one box's playbook
  cannot be promoted wholesale into the shared handbook without imposing it on every other
  box. Existing-box migration stays deferred; new boxes only.
- ⚑ **A box older than the three-part handbook keeps everything under `home/playbook/box/`,
  and the mapped rows do not reach it.** Those rows assume a box that already had
  `home/notebook/` and `home/workbook/` split out as their own trees. On an older box you
  will instead find `home/playbook/box/directives/**` holding that box's own directives
  *alongside* its `devnotes.md` and `tasks.md` — real, hand-written content that matches no
  row above and is therefore easy to leave behind. Send the directives to
  `home/canon/notebook/` and the devnotes/tasks to `home/canon/workbook/` — the same two
  destinations the table already gives that content, just reached from a different source
  path. There is deliberately no mechanical rule here: which of a box's directives belong in
  a shared handbook chapter and which are only ever this box's own is a judgment call, and
  only you can make it. An older box spells the agents scope `agents/directives/**` rather
  than `agents/default/**`, and needs the same treatment.
- **The playbook-equivalent tree is now read-only in-box.** An agent that edits its
  `~/playbook` today cannot edit `~/canon/handbook` tomorrow; its own writing goes to the
  notebook and workbook. Do not report this as a regression — edit the handbook host-side.
- ⚑ **A box store now holds TWO different `canon` directories** — do not confuse them:
  `<box_dir>/home/canon/` is the box's assembled guest view (`~/canon`), while
  `<box_dir>/canon/` is the box's *contribution* root whose `handbook/` is one chapter bound
  read-only at `~/canon/handbook/box`. A file placed in the wrong one is shadowed by the
  mounts and never read.
- ⚑ **The shared `<data>/agents/default/canon/` no longer reaches any agent** (a plugin
  agent, a persona, or a plain-shell box). Its handbook chapter comes from its own store,
  `<data>/agents/<agent>/canon/handbook/` (`agent.default.canon` is `{meta.self.path}/canon`).
  A plugin that ships no chapter gets kanibako's own stamped into that store, once and
  create-if-absent; a persona shares its harness's. Files you placed in
  `agents/default/canon/handbook/` are not carried: copy them into each agent's
  `<data>/agents/<agent>/canon/handbook/`, or point every agent at one directory with
  `kanibako system set canon=<dir>`. An agent's own `agent.<agent>.canon` still wins.
- An old box also keeps a stale `home/playbook/kanibako/**` stub tree on disk. It is not
  necessarily empty — on a box of any age it holds kanibako's own environment guide and
  helper scripts — but every file in it is kanibako-owned and delivered by the running
  release, so there is still nothing to carry forward: harmless residue, and a handy "this
  box predates the canon" marker.

### 2.5 Template and per-agent store moves

**(a) Claude commons — the one that loses visible data if skipped.** The per-agent shared
dirs move one level down, into a `common/` subdir of the agent's store dir:

| | old | new |
|---|---|---|
| claude plugins | `<data>/agents/claude/plugins` | `<data>/agents/claude/common/plugins` |
| claude cache | `<data>/agents/claude/cache` | `<data>/agents/claude/common/cache` |

Do this before your first launch on v1.8.0:

```
mkdir -p <data>/agents/claude/common
mv <data>/agents/claude/plugins <data>/agents/claude/common/plugins
mv <data>/agents/claude/cache   <data>/agents/claude/common/cache
```

If you skip it, `setup` makes an **empty** `common/plugins` and the launch binds it over
`~/.claude/plugins` — every installed claude plugin appears gone, with no message. The old dir
is still on disk; move it and relaunch. (If those dirs are mount points on your host — e.g.
NFS — re-point the mount instead of `mv`.) Any *user-declared* agent commons entry with a
relative source moves the same way; absolute sources are unaffected. Persona stores also carry
stale top-level symlinks (`agents/<persona>/<leaf>`) that should be swept in the same pass —
they are harmless but will dangle if the old harness dirs are later removed.

**(b) The box template root — verified end-to-end on a simulated upgraded store.**
`system.base_template` is retired; the new key `system.template` names a template **root**,
and the box-home seed lives two levels down (`global/template/box/home/`). What actually
happens when you upgrade a store that still has the old `global/base_template/` (the sequence is
forced, not optional):

1. Your first `start` / `create` / `agent reauth` hits the setup-compatibility gate: a hard rc 1
   error telling you to run `kanibako setup` (see *The upgrade gate: nothing new appears until
   `kanibako setup` runs*). Setup is what rebuilds the template store, and a setup run that could
   not rebuild it records no completion (see *The upgrade gate: nothing new appears until
   `kanibako setup` runs*), so the gate keeps erroring: you cannot create a box on the unmigrated
   store, and the "new box seeds empty" hazard is **unreachable without an informed decline**. A
   decline is possible only when setup would also UPDATE a shipped file: then it prompts, and
   declining there, which setup warns you leaves the store "out of date … an unblessed state
   you're choosing knowingly", is the one way out. A plan that only ADDS files has no prompt.
2. `kanibako setup` re-creates the NEW tree — `global/template/{box,workset,agent}` and
   `global/canon/handbook` — with **stock packaged content** (reported as
   `Templates installed (N added).` when it only adds files, `Templates refreshed.` when you
   accept the prompt, or `Templates refreshed (N added, M updated).` under
   `--refresh-templates`), and records the setup completion.
3. Your old `global/base_template/` is **orphaned but preserved**: untouched on disk, read by
   nothing, and mentioned by nothing — setup does not warn about it. New boxes now seed the
   stock content, **not yours**. That masking is the real exposure: if you customized the old
   `base_template/`, your customizations silently stop reaching new boxes.

To carry customizations forward, note the packaged payload also **restructured**: the new
`template/box/home/` seeds the canon notebook/workbook skeleton; the old `playbook/`,
`notebook/`, `workbook/` roots are gone from the package. So:
- home dotfiles and files you added → `global/template/box/home/<same relative path>`;
- old `base_template/playbook/**` guidance has **no matching template destination** — that
  content belongs in the host handbook now (`global/canon/handbook/**`, the recipe in *The canon
  books — where your instruction files now live*).
Then remove the old `global/base_template/` when you have taken what you want.

If you had *set* `system.base_template` explicitly: the key is gone (typed `set`/`get` refuse
it by name as `not a declared system key`, and a stored value stops the resolve — *An undeclared key
in a settings file now stops the command, and the cure is a hand-edit*). Re-point via the new key,
and note it names the **root** (`…/template`), not the box dir.

Agent-level and workset-level template dirs restructure the same way: the seed sources are now
`<data>/agents/<agent>/template/box/home/` and `<workset>/template/box/home/`. `kanibako
setup` self-heals the store **layout** (create-if-absent, never rewriting your files), but any
content you placed at the old flat paths needs the same hand-move as above.

**(c) The box's own handbook chapter has one repoint route: `<scope>.template`.** Beside
`box/home/`, each template root has a `box/canon/handbook/` subtree, and `box create` copies all
three of them — system, then agent, then workset, later overlaying earlier, per file — into the
new box's `canon/handbook` directory, which is then bound read-only into the box at
`~/canon/handbook/box`. Nothing about that changed; what changed is **how you repoint it**:

- **To change what a new box's handbook chapter starts with**, edit
  `<data>/global/template/box/canon/handbook/`, `<data>/agents/<agent>/template/box/canon/handbook/`,
  or `<workset>/template/box/canon/handbook/` — or move the whole root by setting
  `system.template`, `agent.<agent>.template`, or `workset.template`. These are ordinary settable
  keys and are the only route.
- **To change where the chapter is written and read**, set `box.canon`; the copy and the bind both
  follow it, as before.
- **The copy is no longer a `seeded` entry, so the cascade cannot reroute it.** kanibako used to
  declare three `seeded` entries for the handbook (`system.seeded.handbook`,
  `agent.<agent>.seeded.handbook`, `workset.seeded.handbook`, all writing
  `@box.canon/handbook`); an override of one in a settings file repointed that layer's *source*.
  Those entries are **gone**, and so is that override route. The handbook templates are *host*
  templates — they fill a host directory that a separate read-only bind later delivers — so they
  are copied host-side at create rather than routed through the box's seed category.
- **DELETE any leftover `handbook:` entry under a `seeded:` table in your settings files** —
  do not merely stop relying on it. It no longer names the handbook layer, but neither does
  it go inert: it still parses as an ordinary *user-declared* `seeded` copy, and its
  destination is now read as a **box-side** path instead of a host one. Either way the copy
  is mishandled silently — it is dropped with a `skipping` warning, or, on a host whose own
  user home is `/home/agent` (the same path the box uses), it is written *underneath* the
  box home, where the read-only `~/canon/handbook/box` mount hides it while `create` reports
  success. Delete the entry and repoint `<scope>.template` instead.

This affects nobody upgrading from **v1.7.2**, which had neither those entries nor the box
handbook chapter; it is written down because the `1.8.0rc1` prerelease declared them.

**(d) A persona's store directory is renamed — rename it by hand or the persona starts over.**
A persona node is spelled `navigator+claude`: on the command line, in a settings key, and on disk.
kanibako also reads the internal form `navigator℘claude` in a settings file, so a file written by
an earlier version keeps working; a file that spells one node both ways is refused.
v1.7.2 let that internal spelling reach the disk, so a
persona's store sat at `<data>/agents/navigator℘claude/`. It is the `+` form now, everywhere
kanibako composes it — `agent.yaml`, the per-node `canon` and `template` stores, and the
symlinks sharing the harness's plugins and cache. Do this before your first launch on v1.8.0:

```
mv '<data>/agents/<persona>℘<harness>' '<data>/agents/<persona>+<harness>'
```

If you skip it, nothing reports an error: every store path is create-if-absent, so kanibako
makes a fresh empty directory beside the old one and the persona launches with no settings and
no canon of its own. The old directory is still on disk — move it and relaunch. Keys need no
change: `agent.<node>.*` still canonicalizes internally, and both spellings still address the
same store.

### 2.6 The kickoff — upgrade base and plugins TOGETHER

The "kickoff" is the file that boots a box's whole instruction chain
(`~/.config/kanibako/kickoff.md`). In v1.7.2 each agent plugin shipped it. In v1.8.0 the base
package also ships it as a core bind (pointing at the canon), and the base *yields* to a
plugin-supplied kickoff (the yield is keyed on the delivery destination, so the two can never
collide into a launch error).

⚑ **Every kickoff now carries exactly ONE import, `@~/canon/COLLECTION.md`.** Earlier v1.8.0
prereleases shipped plugin kickoffs carrying a second, pre-canon import as a transition aid;
that line is gone, along with the tree it addressed. Its content moved into the canon, which
the one remaining import already reaches — nothing is lost by its removal.

What that costs you, and what to avoid:

- **Base and plugins must move together.** A plugin now needs a base that binds the canon
  (`kanibako-cli` 1.8.0 or newer), and the base needs plugins built against it. A v1.7.2-era
  plugin beside a 1.8.0 base **does not load**: kanibako skips it with a named `failed to load
  and is being SKIPPED` warning, and that agent is unavailable. The v1.7.2 plugins pin no base
  version, so `pip install -U kanibako-cli` alone puts you exactly there. The 1.8.0 plugins pin
  `kanibako-cli>=1.8.0.dev0,<2.0`, so pip refuses the reverse mix.
  **Cure: upgrade via the `kanibako` meta package, or upgrade the three agent plugins and the
  base in one step.**
- **No more launch warning.** A mid-transition install used to print one `unresolved import`
  line on stderr at every box launch. With a single import in every kickoff there is nothing
  left to warn about, so if you still see one, something in your chain is addressing content
  that is not there.
- Plain-shell boxes: the kickoff file is bound but nothing consumes it yet; no
  action, no breakage.

### 2.7 Workset shares: relative host paths

`kanibako workset share add` documented that *"a relative host_src is resolved under the
working set root"*. That launch-time join is gone: in v1.8.0 the command resolves a relative
path **at write time** and stores it absolute (telling you when it rewrote what you typed).
⚑ A bare-relative source can no longer reach a bind category through a `set` at all — that write
route is gone at every scope for all six bind-shaped categories (see *Bind entries are edited in the
settings file, not from the CLI*), so the key itself is refused rather than the source shape. A
bare-relative source authored **by hand** into a bind category in the settings YAML is a defect too,
and is now **refused by name** wherever it is declared (see *A bare-relative host source is refused,
and a bare leaf is rooted where it is declared*).

**Already-stored relative sources are NOT rewritten for you, and they now stop the command.** They
used to pass through to podman as you typed them, which never mounted the directory you meant —
*A bare-relative host source is refused, and a bare leaf is rooted where it is declared* has the
detail and the message you will see. Check every workset's `workset.yaml` for
`workset.bindings.{ro,rw}` entries whose source does not start with `/`, `~`, or `{`, and
rewrite each to the absolute path it was supposed to resolve to: `<workset root>/<relative>`.

One behavior change on an already-broken shape: `share add` on the **default** workset now
refuses a relative source (it never had a root to join under — the old behavior silently made a
named volume or a CWD-relative path, not a feature).

### 2.8 System-scope config now lives in ONE file

At system scope, mount-category keys (`system.bindings.{ro,rw}.*`, `caches`, `seeded`,
`common`, `synced`) and `secret_path.<VAR>` pointers now read, write, and reset in the **system
settings file** (`<data>/global/settings.yaml`) — the file the launch actually reads. In
v1.7.2 the verbs disagreed: `set` wrote to `~/.config/kanibako_config.yaml`, `get` read the
settings file, and the launch never saw the value.

If you ever worked around that by hand-editing `~/.config/kanibako.cfg`: look there
for a `system:` table containing `bindings:`, `caches:`, `seeded:`, `common:`, `synced:`, or
`secret_path:` and move those sub-tables **verbatim** into the `system:` table of
`<data>/global/settings.yaml`. The shape is identical; only the file changes. Confirm with
`kanibako system get <key>` — it now answers. Only the `config.*` bootstrap keys belong in the
config file and must **stay** there.

The twelve `system.*` **path** keys — `system.template`, `system.canon`, `system.backup`,
`system.cache`, `system.state`, `system.runtime`, `system.channelroot`, and the five
`system.channels.*` type-roots — are settings keys, and `kanibako system set` accepts them (all but
one used to be refused as "structural config keys" and sent to the config file; `system.state` is
new in this release and was refused by name before it, never redirected). A set lands in the
`system:` table of `<data>/global/settings.yaml`, and `get`/`reset` read and clear it there. **If
you hand-placed any of these in `~/.config/kanibako.cfg`, move them out** — a `system:` table there
does not apply, and reading that file now refuses by name (see *Anything in `kanibako.cfg` that is
not a declared `config.*` key stops the command*). To see what is actually in effect, use
`kanibako system show --effective`.

**These repoints now move the directories they name, not just the cascade.** If you set one of
these keys on an earlier 1.8.0 build, check it. The value was stored and the launch honored
it — binds, seeds, and `show --effective` all moved — but kanibako's own path resolver read the
config file only, so anything asking directly for "the template root" or "the channel root" still
got the default. A `system.template` repoint did not move the seed source; a `system.channelroot`
repoint did not move the channel tree. **Nothing is required of you** — the stored value was always
the one you meant, and it now takes effect everywhere. But if you set one of these and worked
around it by *also* moving files by hand or by pointing something else at the old location, that
workaround may now be doing the opposite of what you want: run `kanibako system get <key>`,
confirm it names the directory you actually want, and undo the workaround.

**`system.setup_completed` is settable and resettable now, and it MOVED.** It used to be refused by
every verb with advice to hand-edit `~/.config/kanibako_config.yaml`. It now lives in the `system:`
table of `<data>/global/settings.yaml`, and `kanibako system set system.setup_completed=…`,
`kanibako system get system.setup_completed`, and `kanibako system reset system.setup_completed` all
work against it directly. Clearing it is the supported way to get back to *"setup has never run"*.
⚠️ There is no validation on the value, exactly as there was none on the hand-edit: a marker newer
than your installed kanibako makes the next command stop and tell you to upgrade or re-run
`kanibako setup`.

One loud case: `kanibako system set` against a bind-shaped key (`bindings.{ro,rw}.*`, `caches`,
`seeded`, `common`, `synced`) is refused **unconditionally, wherever the entry lives** — not with
a cascade-existence message (no such string — *"cannot create key … it must already exist in the
cascade"* — exists anywhere in the code; a repo-wide search turns up only this line). The real,
current refusal and its cure are those of *Bind entries are edited in the settings file, not from
the CLI*: the *write verb* for these categories is retired outright, full stop, so moving the
entry to `<data>/global/settings.yaml` does **not** make a subsequent `set` succeed — the fix is
to edit that file directly. A stale entry left in `~/.config/kanibako.cfg` is not inert
any more — it refuses (see *Anything in `kanibako.cfg` that is not a declared `config.*` key stops
the command*); one left in the settings file is simply unread, exactly as it already was.

Box and workset scopes are unaffected. Agent-scope binds already routed correctly.

### 2.9 Standalone boxes: reads got truthful

Standalone boxes gain a real box-scope settings file, `<root>/box_data/box.yaml` (absent
until first written); the project-root `workset.yaml` is the workset tier. No data
moves and existing boxes resolve identically, but two read surfaces change on a box whose
`box.*` values sit in the root file (every standalone box created before v1.8.0):

- `kanibako box get box.<key>` prints `(not set)` where it used to print the value — a plain
  `get` reports what is stored *at box scope*; the value still resolves and the launch still
  uses it (`box show --effective` shows it).
- `box show --effective` drops the `(override)` marker on such values (they are now
  workset-tier defaults, not box overrides).

To make a value a genuine box override again: `kanibako box set <root> box.<key>=<value>`
(this now writes the box tier, which wins). Also note: previously-inert `workset.{boxes,
vault_ro,vault_rw,logs}` entries in a standalone root file become **live** and would silently
relocate the box home/vault mounts — remove any you did not mean (see *Housekeeping: renames you
almost certainly don't carry*).

### 2.10 Credential residue when a box changes agent

`create` seeds the resolved agent's credentials into the box home as part of forming the box.
If you later point the box at a different agent (`kanibako box set pref.system.agent=<name>`), the
first agent's credential files **remain in the box home and simply go stale** — nothing refreshes
or writes back credentials for an agent the box no longer runs. This is accepted,
documented behavior (boxes are trusted-user surfaces; a created box stays fully formed
and inspectable). Manual cleanup if you want the residue gone: remove the agent's credential
files from the box home under its config dir — e.g. `<box_dir>/home/.claude/…`, `…/.codex/…`,
`…/.config/goose/…`.

### 2.11 Housekeeping: renames you almost certainly don't carry

Each of these is expected to find nothing in real stores; listed so a grep of your own files is
quick. **They are four different kinds of thing and they behave differently — each bullet says
which**; only the first is a stale key that can stop the resolve, and only in some files.

- **Bare `agent.<category>.*` keys** (e.g. `agent.common.plugins` with no agent name): an
  internal launch-built form that should never have been persisted. **Not a key — and what that
  costs you depends on which file it is in**, because a top-level `agent:` table is only ever an
  input at three of them (verified for `agent.common.plugins` in each):
  - the system's `<data>/global/settings.yaml`, the machine-wide `/etc/kanibako/settings_base.yaml`,
    and an agent's own **`agents/<agent>/agent.yaml`** **stop the resolve, naming the key**
    (see *An undeclared key in a settings file now stops the command, and the cure is a hand-edit*).
    In 1.7.2 and 1.8.0-rc2 the agent's settings file (`settings.yaml` in 1.7.2) was read for its
    `self:` table alone, so there the relic printed nothing; its `agent:` table is read now (*"An
    agent's settings file has ONE level: everything sits directly under `self:`"*);
  - a **`box.yaml` or `workset.yaml`** may not set a containing scope's keys (§0), so the whole
    `agent:` table is dropped before the merge — a warning in the launch log, and the resolve
    continues.

  Grep for it wherever it might be: only the first case tells you it is there. If a settings file
  carries one, discriminate it: `agent.<agent>.<category>.<rest>`. (`agent.default.*` is
  legitimate — leave it.) A double-prefixed relic like `agent.claude.agent.goose.…` should be
  unwound.
- **`<data>/agents/<agent>/share/` is deleted** (it was only ever a join root and was verified
  empty on inspection). **A DIRECTORY, not a key** — nothing refuses, it is simply gone. If
  yours has content, it belongs to a hand-set relative agent binding — absolutize that binding
  (the rule in *Workset shares: relative host paths*); don't just delete the dir.
- **`workset.{boxes,vault_ro,vault_rw,logs}` overrides become live** where they were inert
  (standalone: all four; `workset.{vault_ro,vault_rw}` and `workset.logs`: all modes). **These ARE declared
  keys — do not delete one** on the strength of this section; the change is that a value you
  already set now takes effect. The corresponding mount moves; a missing new `rw` location is
  created, with a `Note:` line. ⚑ **`workset.boxes` and `workset.logs` no longer move the mount alone.**
  They used to: kanibako's own writes went to the default location while the mount followed your
  setting. Both now steer the writes as well, in every mode — read *A repointed `workset.boxes`
  or `workset.logs` now takes effect* (see *A repointed `workset.boxes` or `workset.logs` now takes
  effect*) before you next start a box, because it means data you already have may be in the other
  place. ⚑ **`workset.{vault_ro,vault_rw}` now also steer the verbs that DELETE.** `box rm --purge`,
  `kanibako box purge`, `box move`, and `box convert` remove the vault at the resolved location, not
  the old composed one — check the value before you purge a box you set it on. Two safeguards limit
  what that can take. For a primary or named box only the per-box `<box-name>` directory under the
  arm is ever removed, never the arm itself. For a **standalone** box the arm *is* the vault, so an
  arm pointing outside the box's own root is treated as yours: it is kept and named on screen
  (`Note: left the vault at <path> in place`), and you remove it yourself. An arm inside the root is
  deleted with the box. ⚑ `workset.boxes` draws the same line for the box's **store**, on resolved
  paths and strictly below the root, and the Note is the same shape:

  ```
  Note: left the box store at /path/to/store/box_data in place — not strictly inside /path/to/box, so it is yours to remove.
  ```

  The doors differ in what they leave behind: `box rm --purge` and `kanibako box purge` keep the
  box's root settings file, so the box stays whole; `box move` and `box convert` remove it — the
  box has left. See **Standalone boxes: a relocated store is read where it is, and never deleted
  for you**.
  🛑 **A value that cannot be resolved now stops these commands instead of being ignored.** In
  1.7.2 both keys were accepted and never read, so an unresolvable value sat in a settings file
  doing nothing. It is read now, and a purge or move refuses by name
  **before deleting anything** rather than part-removing the box. If `box rm --purge` exits 1
  saying `workset.vault_ro is set to ... which cannot be resolved`, fix or unset the value and run
  it again; nothing was removed.
- **`@meta.runtime.ws_settings`** in any settings file: replace with `{meta.workset.settings}`
  (identical resolved value). **This one is inside a value, not a key path**, and it names no key
  now, so it is plain text. In a path value (a bind source or a path key) it is refused as a
  bare-relative path; anywhere else, such as an env value, it is kept as written without a word.
  Grep for it.

### 2.12 The upgrade gate: nothing new appears until `kanibako setup` runs

The v1.8.0 host stores — `global/template/{box,workset,agent}`, `global/canon/handbook`, and
the restructured `agents/<agent>/{template,canon/handbook}` stores — are installed by first-run
init or by `kanibako setup`, **never by `pip install`** (installing a package runs no code),
and the lazy first-run installer never re-fires on an already-initialized host. The designed
trigger for an upgrade is `setup`, and the **setup-compatibility gate forces it**: v1.8.0
raises the setup baseline (`SETUP_BCV`). For a v1.7.x upgrader the gate keys on the old
`~/.config/kanibako_config.yaml`: while it is in place and no v1.8.0 setup has run, every
`start` / `box start` / `create` / `box create` / `agent reauth` hard-errors (rc 1) with
`Error: /home/you/.config/kanibako_config.yaml is a kanibako v1.7 config file, which this
version does not read. Rename it to /home/you/.config/kanibako.cfg, keep only its 'config:'
table, then run 'kanibako setup' before agent commands.`
This is a one-release migration guard. The rename removes the file it looks for, so after the
rename and before `setup`, these commands print the non-blocking advisory instead.

⚑ The separate per-digest **template-staleness gate of the v1.7.x line is retired**. It read
and wrote an undeclared `system.templates_stamp` key — a closed-keyspace violation — and
hard-blocked hosts whose only sin was never having recorded a digest. Its protection folds
into the band above: packaged content that changes with a RELEASE is announced by a
`SETUP_FCV` nudge or a `SETUP_BCV` block. The accepted loss is that template drift *within one
version* (a dev build, or a plugin pip-installed after first run) is no longer detected; the
cure is the same `kanibako setup`. A `[system] templates_stamp` leaf left in
`~/.config/kanibako.cfg` is no longer inert: that file may not carry a `system:` table, so
reading it refuses and names the leaf (see *Anything in `kanibako.cfg` that is not a declared
`config.*` key stops the command*). Delete it along with the setup marker.

**What clears the block.** Only a `setup` run that reached a settled template state: one that
refreshed the store, one that found nothing to do, or an interactive one where you were asked
and knowingly declined. A run that only ADDS files (fresh data, for example) replaces nothing,
so it applies without asking, headless or not. A HEADLESS run that would UPDATE a shipped file,
with no `--refresh-templates`, cannot ask, so it refreshes nothing, prints `Setup Incomplete`,
exits **rc 1**, and records **no** completion — the block stays up rather than being cleared
against a store setup never touched. `kanibako setup --refresh-templates` is the headless path
that both refreshes and completes.

In the window before setup runs, non-gated verbs (e.g. `shell`, config/list commands) still
work; a launch in that window has no `{system.canon}/handbook` yet, so `SYS_CONTENTS.md` is
dropped with one warning, the `general` chapter is dropped silently, and `~/canon/handbook` is
empty in-box.
Nothing is lost — run setup and relaunch. Setup reports what it added, what it refreshed in
the shipped staging, and which files it KEPT because your copy differs from the shipped one
(your own files are never overwritten; `--refresh-templates` consents to refreshing *shipped*
files only).

### 2.13 A symlink in a template directory now fails loudly

The template/seed copier now refuses, rather than follows, a symlink on either side of a copy
(spec §2a: a template layer must not reach outside its subtree — a symlinked source could
exfiltrate e.g. an SSH key into a box home). If your `global/template/box/home/`,
`agents/<agent>/template/box/home/`, or `<workset>/template/box/` symlinks a config file into
a dotfiles repo — a perfectly ordinary pattern before this rule — **`box create` /
`kanibako setup` now fails loudly**, naming the offending path (`TemplateScopeError`). Nothing
is lost; the operation is just interrupted. Check with `find <template_root> -type l`. Cure:
replace the symlink with a real file (`cp --dereference`), or deliver the content through a
`bindings.ro`/`bindings.rw` key instead — a bind is the right mechanism for "keep this live".

### 2.14 Fixed: two `--null` CLI bugs

- **A flag now works wherever you type it.** `kanibako box set <box> --null <key>` failed with
  `unrecognized arguments: <key>` — a flag written *between* two positionals stranded
  everything after it, so `--null` (and `--force`, `--box`, `--agent`) only worked before
  them. Every subcommand now accepts its flags in any position; a `--` still ends flag
  parsing.
- **`kanibako agent set --null <key>` performed a silent read** — it printed the current value
  and exited 0 without writing. It now writes a present `null` to the agent's own file, as
  `system set --null agent.<agent>.<key>` does. A `--null` token is a key, never `key=value`,
  and a bind-shaped category is still refused by name.

### 2.15 Personas: the store is read live, and stray values in the agent file now win

If you use persona agents (`<persona>+<harness>`, e.g. `navigator+codex`), the way their endpoint,
model, and bearer token reach a box has changed shape.

- **Before:** every start reparsed the persona-grata store, verified the values with a probe, and
  on PASS wrote endpoint, model, and the token pointer into `agents/<node>/settings.yaml`. The
  launch then resolved that file. On a FAIL it kept the previously-written values and launched.
- **Now:** the store is read fresh on every launch and resolved directly, as a cascade level below
  the agent settings file and above the harness defaults. **Nothing is written.** A launch leaves
  `agents/<node>/agent.yaml` byte-identical, and `kanibako create` no longer imports anything.

**What you must do: delete persona values you did not write yourself.** This is the one action this
change requires, and nothing warns you about it.

The agent settings file outranks the live store, so any `endpoint`, `model`, or `secret_path.<VAR>`
that the old sync wrote into `agents/<node>/agent.yaml` (kanibako ≤ `v1.8.0-rc1`) keeps
overriding the store — you edit the persona's `settings.json` and nothing changes, silently. Remove
those keys. A value that MATCHES the store is always safe to delete (the live tier supplies it). A
value that DIFFERS is now, by definition, a deliberate user override: keep it if you meant it.

**Behavior changes to expect:**

- **A broken store config now blocks the launch** instead of silently running on stale values. The
  error names the cause — malformed JSON, no endpoint, an unusable token pointer. There is no
  last-known-good to fall back on, because nothing is kept.
- **A token the endpoint positively rejects (401/403) is a hard error.** A persona `start` that
  LAUNCHES a box probes the endpoint with a minimal request first, and it applies to
  keyspace-configured personas with no store entry at all — not only store personas. An UNREACHABLE
  endpoint is *not* an error: it warns and proceeds. `kanibako create` only ever warns, so a fixable
  credential never blocks a create. ⚑ A `start` that merely **reattaches to an already-running box
  does NOT probe** (see *Reattaching to a running box: flags are now refused instead of ignored*):
  its agent is already running and authenticated, so there is nothing for the probe to protect — and
  a probe there could refuse to reconnect you to a working box.
- ⚑ **NEW: a persona's whole `env` block is now delivered into the box.** Previously kanibako read
  exactly three values out of a persona's `settings.json` (endpoint, model, token var) and ignored
  the rest of its `env`. Now every string-valued entry in that block is exported inside the box,
  minus `ANTHROPIC_BASE_URL` and `ANTHROPIC_AUTH_TOKEN`, which ride their own channels. **If you
  put a variable in a persona's `settings.json` for the benefit of the host harness, it now also
  reaches the container.** Review those blocks before upgrading. (Claude personas only — the codex
  reader carries no `env`.)
- Deleting a value from the store now simply stops it resolving on the next launch.
- **The probe asks for the model list first, without naming a model.** It sends that request with
  the token and, if it is accepted, again without one (once, without, when there is no token), then
  sends the model request as before. A refusal now says what each request showed, for example
  `The endpoint refused this credential with and without a model.`, and never says the token is
  bad. One new warning: when the endpoint refuses the model-free request and requires a model the
  persona does not name, `start` warns and launches (it was silent).
- **A refused model can warn instead of block.** When the endpoint accepts the token on a request
  that names no model but refuses the model request, `start` warns and launches if the probe could
  not send the box's own model id: the persona names no model (the box sends its default), or a
  claude tier alias (`sonnet`, `opus`) the box may map to another id. A full model id, and any
  codex model, still blocks on the refusal.

### 2.16 A generated agent settings file no longer carries a model default

`kanibako setup` and first use used to seed a new agent settings file with the plugin's own default
(claude wrote `model: opus`, codex wrote `model: gpt-5.5`). A stored default outranks the defaults
floor, so every install seeded that way stayed pinned to the value current when it was created, even
after the plugin's default moved on. New agent settings files no longer carry it.

⚑ **This is not persona-only** — it applies to bare agents too. **`kanibako agent get <agent> model`
on a fresh install now reports `(not set)` where 1.7.2 reported `opus`.** `agent get` reads the file
and the file no longer states a value. ⚑ **As of this release the *floor* no longer supplies one
either** — see *"Kanibako no longer passes a model, and that exposes a bad line in some boxes"*.

**Existing files are not touched.** A `model: opus` line left in place keeps working and keeps
pinning. ⚑ **Deleting it is no longer a no-op:** with the plugin floors emptied, nothing supplies a
model at all and the harness picks its own. A hand-typed pin is indistinguishable from the seed, so
if you meant it, leave it.

⚑ **A behavior change beyond the file, codex personas only.** The launch resolve deliberately drops the
harness `model` default, so that an own-endpoint default never reaches a third-party provider block.
On a first launch there is no settings file, so the seed had been re-supplying exactly the value that
exclusion dropped. A fresh codex-persona box whose store config names no model now launches with no
model instead of silently running against `gpt-5.5`: there is no `--model` and no root `model` in
`config.toml`, and codex uses its own default, which a third-party provider may not serve; the
server then reports it. To pin one, set `agent.<node>.model`, or name a model in the store config.
`agent.<node>.model: null` also launches with no model; it used to refuse as a conflict.

⚑ **A missing model is not, by itself, invalid.** Some endpoints do not require one — a provider may
serve a single model or apply its own default. No harness declares a model required any more:
kanibako passes none, and the harness and its endpoint decide. An unset goose persona model used to
refuse at the pre-flight; it now launches, and goose uses its own config's model or refuses to start.

---

### 2.17 Reattaching to a running box: flags are now refused instead of ignored

Starting a box that is **already running** reattaches you to it. Previously that reattach still ran
the whole launch preamble — it could resolve, **build or pull an image**, spawn a throwaway
container to probe the launch baseline, and make a network call to verify a persona endpoint —
and then attach to the running session, which none of that work could affect. Worst case, a persona
whose token had since been revoked got a **hard error and no reattach**, locking you out of a box
whose agent was up and working. v1.8.0 skips all of it: a reattach now does only what reattaching
needs (refresh credentials, print the config notice, attach).

**What you must do:** nothing, unless you pass flags to a box that is already up.

**The behavior change to expect:** flags that a running container cannot adopt are now **refused
by name, with a nonzero exit**, where most of them were previously accepted and silently dropped.

| Flag | Previously | Now |
|---|---|---|
| `--rig`/`--image`, `--browser`, `--share-images`, `--no-helpers`, `--no-auto-auth` | silently ignored (`--image` was even recorded, then ignored) | error |
| `-e`/`--env` | silently ignored | error — *unless* it reaches a second process in the box, which does apply it: `--entrypoint`, or `kanibako shell --persistent` at a box that is running an agent. ⚑ **Known defect:** paired with `--detach` it is still accepted and still dropped (see below) |
| `-N`, `-C`, `-R`, `-M`, `-A`, `-S` | **silently ignored** — `kanibako start -N <running box>` reattached to the OLD conversation | error |
| `--persistent`, `--ephemeral` (typed explicitly) | reattached / hit a generic error | error, leaving the running session untouched |
| `--entrypoint` | silently ignored; you got the agent session instead | **runs the command as a second process in the box** |
| `-- <command>` on `kanibako start`, for any agent, `--agent shell` included, with or without `--detach` | silently ignored; you were attached to the running session (with `--detach`, told the box was already running) | error. `kanibako shell <box> -- <command>` is unchanged: it runs the command as a second process in the box |
| `--attach`, `--detach`, `--print-container`, `--warm-only` | honored | unchanged |

⚑ **If you script `kanibako start` with flags, check whether the box may already be running.** A
script that passed `-N` (or `--rig`) to a live box was silently getting something other than what it
asked for; it now gets a clear failure instead.

⚑⚑ **`--detach` and `--warm-only` refuse the per-run flags too.** At a box that is already running,
a detached invocation runs nothing — the box is already up, so kanibako says so and exits. A
`--entrypoint` or `-e` passed alongside it is therefore **refused by name**, where 1.7.2 accepted
both and silently dropped them at rc 0. If you have a script doing
`kanibako start --detach --entrypoint <cmd> -e VAR=x <box>` and believing the command ran, it never
did; drop `--detach` to actually run it as a second process in the box.

**The cure, and the new flag:** `kanibako --restart [box]` stops the box and starts it again with
your flags in force. It is the one thing that bypasses these refusals — passing it *is* the
statement "I know this needs a fresh container". `kanibako stop` followed by `kanibako start` does
the same thing by hand.

```console
$ kanibako start -N mybox
Error: Box 'mybox' is already running, so -N/--new cannot be applied to it (a running
box keeps the container and the agent session it was launched with).
  Restart it: kanibako --restart mybox
  Or stop it: kanibako stop mybox

$ kanibako --restart mybox      # stop, then start fresh with -N in force
```

---

### 2.18 A launch never rebuilds anything

Two places used to materialize something rather than tell you it was missing. Both now refuse.

**A registered box whose directory is gone.** A box's registration and its box directory are
separate things: `box rm` without `--purge` drops one, and deleting `<data>/…/boxes/<name>` (or
losing the volume it lived on) drops the other. With the registration intact and the directory
gone, `kanibako start` used to silently re-create the directory and re-seed the home, printing
nothing about it. That is a repair, not a launch — and a repair has to be asked for by name — so
the launch now errors before touching the filesystem:

```console
$ kanibako start
Error: box 'myproj' is registered, but its box directory is gone
(/home/you/.local/share/kanibako/primary_workset/boxes/myproj).
  A launch will not rebuild it — rebuilding a box is a repair, and a repair has to be
  asked for by name.
  Rebuild it:  kanibako create /home/you/myproj
```

**What you must do:** nothing up front. If you hit the error, run the `Rebuild it:` line — it
rebuilds the box in place and keeps its registration. For a **workset member** the rebuild is
`kanibako workset disconnect <workset> <box> && kanibako workset connect <workset> <workspace>`
(`create` refuses inside a workset member with "project already initialized"); the message prints
the right one for the box you are launching.

**A stale registration claims its subdirectories.** Detection used to skip a registered primary box
whose box directory was gone, so a launch from inside its workspace resolved to the subdirectory.
Membership alone decides now: the stale box claims its workspace and every subdirectory, and the
launch refuses it with the error above. When that workspace is `$HOME`, where `create` refuses a
primary box, the cure line is `Remove the stale entry:  kanibako box rm <name>`.
`kanibako system diagnose` lists stale primary entries on its `Registry` line.

⚑ **Check scripts and cleanup jobs that delete box directories** and rely on the next `start` to
put them back — they now need the explicit rebuild command. A dedicated `repair` verb is planned;
when it lands it replaces the `Rebuild it:` line and nothing else about this error changes.

**Unaffected**, because they materialize a box legitimately: `kanibako create`, `kanibako box extract`,
and the **first launch of a box added with `workset connect`** — connect registers the box and
creates its directory but deliberately never seeds it, so that first `start` is the box's real
materialization and still works exactly as before.

**A box-config verb with no box.** `kanibako box set box.<key>=<value>` with no box named, run
from a directory that is not a box, used to write `boxes/__unregistered__/settings.yaml` and exit
**0** — a settings file for a box that does not exist, which no launch ever reads. The same held
for `box get`, `box show`, and `box reset`. All four now error:

```console
$ cd ~/somewhere-that-is-not-a-box
$ kanibako box set box.image=myimage:1
Error: no box at /home/you/somewhere-that-is-not-a-box — kanibako has no box registered
for this directory, and a setting has to belong to a box.
  Name the box:   kanibako box set <box> <key>=<value>
  Or make one:    kanibako create
```

**What you must do:** if you have a stray `<data>/<workset>/boxes/__unregistered__/` directory
from before the upgrade, delete it — nothing reads it. Any values you meant to set are still
unset; re-run the command with the box named.

### 2.19 The `env` family: the `env` FILES are gone and `env.<VAR>` is refused

Three things moved together, and they had to — any two without the third leaves the env family
unusable.

**1. The three `env` FILES are no longer read at all.** v1.7.2 layered `<data>/env`, the
workset's `env`, and the box's `env` into every container environment. v1.8.0 does not read
them: the whole reader is deleted. Nothing about the files changed — they simply reach nothing.

⚑ **This is the one that can bite you, and kanibako does not warn you about it.** v1.7.2 wrote
`COLORTERM=truecolor` into `<data>/env` on first run, so **essentially every pre-existing install
has such a file**, and anything you ever added to one with `kanibako <noun> set env.FOO=…` reached
your box yesterday and does not today. **Nothing is printed when a stale file is found** — the
files simply reach nothing, silently. Check the three locations yourself:

```
<data>/env                    e.g. /home/you/.local/share/kanibako/env
<workset-root>/env
<box-metadata>/env
```

Move any values you still want with `kanibako system set system.env.<VAR>=<value>` — or the
`workset`/`box` noun for the other two tiers — and delete the files. Nothing reads them, so
leaving them in place is harmless; they are simply dead.

⚑ **The `COLORTERM` line in that file is *ours*, not yours — DELETE it, do not migrate it.**
`COLORTERM` is a declared default in v1.8.0 and carries your host's own value (see *`COLORTERM`
passes your host's value through, and is absent when your host sets none*): it reaches every box
with no key stored anywhere, so moving it to `system.env.COLORTERM` as the other lines do would
create a *second* declaration of a variable kanibako already declares at box scope, and that refuses
the launch (see *An environment variable may be declared at ONE scope only*). Every other line in
the file migrates exactly as described.

**2. The bare `env.<VAR>` spelling is RETIRED and refuses by name.** It was an undiscriminated
variant that meant something *different* from the key of the same name: it wrote a file, not a
setting. `kanibako box set <box> env.EDITOR=vim` now errors with the cure:

```
Error: 'env.EDITOR' cannot be set — the bare env.<VAR> spelling is RETIRED (the env family is
scoped, spec §2a). Use 'box.env.EDITOR', which is stored in the box settings file and exported
into the box at launch. The docker .env files the bare spelling wrote are no longer read at all.
```

**3. `<scope>.env.<VAR>` is now reachable from the config verbs** — `box.env.FOO`,
`workset.env.FOO`, `system.env.FOO`, at `set`, `get`, and `reset`. The key was already declared
and its launch-side delivery already worked; only the verbs were missing, so it used to error as
an unknown key. The per-agent form is `kanibako agent set <agent> env.FOO=bar` (the agent noun
takes the tail under an already-named agent, and is not affected by the refusal above).

**What you must do.** For each of the three files, move every `VAR=value` line to the matching
key and delete the file — **except the `COLORTERM` line kanibako seeded itself, which is deleted and
not moved** (see above, and *`COLORTERM` passes your host's value through, and is absent when your
host sets none*):

```console
$ kanibako system set system.env.<VAR>=<value>            # <data>/env
$ kanibako workset set <workset> workset.env.<VAR>=<value>  # <workset>/env
$ kanibako box set <path> box.env.<VAR>=<value>             # <box>/env
```

⚑ **An env VALUE follows kanibako's reference grammar, not your shell's.** `$` is an ordinary
character, so `$HOME/bin` reaches the box as written. `{$NAME}` names a kanibako variable, and any
other name is refused at set time. For this release, a bare `$NAME` that names a kanibako variable
is refused too, with the braced spelling (see *References are braced: `{a.b.c}` names a key and
`{$NAME}` a variable*):

```console
$ kanibako box set <box> box.env.MY_PATH='$HOME/bin'
Set box.env.MY_PATH=$HOME/bin
$ kanibako box set <box> box.env.MY_PATH='{$HOME}/bin'
Error: 'box.env.MY_PATH': Unknown variable: {$HOME}
$ kanibako box set <box> box.env.MY_PATH='$AGENT/bin'
Error: 'box.env.MY_PATH': malformed value '$AGENT/bin': Old reference spelling '$AGENT' at: '$AGENT/bin' — references are braced now: write '{$AGENT}'.
```

A `{key}` reference is validated the same way (`box.env.X={meta.nope.key}/x` is refused as a
dangling reference).

---

### 2.20 Bind entries are edited in the settings file, not from the CLI

**What changed.** Two CLI routes are retired:

```
kanibako box set     box.bindings.rw.home=/newhome                # was: "Set … host source to …"
kanibako system set  agent.claude.bindings.ro.launcher=/newsrc    # was: exit 0
```

Both now refuse, naming the key and pointing at the settings file. The matching `reset`
(`kanibako box reset`, `kanibako system reset`) refuses the same keys symmetrically — a reset is
a write.

**What did NOT change, and this is the part worth reading.** The keys are **not** retired:

- they are still declared keys;
- they are still read by the launch cascade, so **every binding you already have keeps mounting**;
- they are still authored by hand in the settings YAML;
- **`box get`, `workset get`, and `system get` all still read them at their OWN scope**, naming
  the subject (`kanibako box get <box> box.bindings.ro`, or `kanibako system get
  system.bindings.ro`). ⚑ The `system` noun was the odd one out for most of the 1.8.0 cycle — it
  answered `Error: unknown config key: system.bindings.ro` for a key it does in fact store — and
  it reads its own scope like the other two nouns now. ⚑ **Ask a noun for another scope's
  category key and it is refused** (`kanibako system get box.caches`): the noun already names
  the scope, so there is nothing for a cross-scope read to mean. The refusal names the key and
  the noun that does read it. ⚑ This is still not a complete read surface — see the
  known-limitation note in *Bind entries are keyed by DESTINATION; entry names are gone* before
  relying on it.

Only the *write verb* is gone.

⚑ **One exception has appeared since, and it is the example above.** A binding at the box home
(`~`) does *not* keep mounting — home stopped being a binding at all, and an entry there now refuses
the launch. See *You can no longer repoint a box's home with a binding*; everything in this entry
holds for every other destination.

**Why there is no replacement command.** A `bindings.{ro,rw}` arm **is** a single key whose
value is a map keyed by the mount **destination**, and the destinations inside that map are values,
not key segments. So there is no per-entry key for `set` to name — not a route that moved, a route
that no longer has anything to address. Rather than invent a spelling that would have to be retired
again, the refusal names the real surface: the file. *Bind entries are keyed by DESTINATION; entry
names are gone* covers the stored shape itself.

**The cure.** Edit the settings file for the scope you want, and re-launch the box. For a box-scope
bind that is the box's own settings file; for an agent-node bind it is
`agents/<node>/agent.yaml`. For a box- or workset-scope bind you can read the current value
first with `kanibako box get <box> <key>` — naming the subject, which is required. An agent-node
bind reads back on its own noun, with the node as the subject and the rest as the key:
`kanibako agent get <node> "bindings.ro.~/.ro/x"`. ⚑ The `system` noun reads an *entry* but
refuses the whole-category key; see *Bind entries are keyed by DESTINATION; entry names are gone*.

**⚑ This now covers EVERY bind-shaped category, not just the two arms.** `caches`, `seeded`,
`common`, and `synced` have lost their CLI `set` route as well — including the source-only
repoint, which used to let you change an entry's host source without touching its destination.
All six bind-shaped categories are **YAML-only**.

```
kanibako box set  box.caches.sock=/new/sock          # was: repointed the host source
kanibako box set  agent.claude.common.plugins=/new   # was: repointed the host source
```

Both now refuse, naming the key and pointing at the settings file, exactly as the two arms do.
The matching `reset` refuses them symmetrically.

**The test for whether a script of yours is affected** is therefore *not* "does the key contain
`bindings.ro`/`bindings.rw`" any more — it is **"is the key bind-shaped at all"**, i.e. does it name
`bindings.ro`, `bindings.rw`, `caches`, `seeded`, `common`, or `synced`. If it does, and the script
*writes* it, the write now refuses.

**What is genuinely unaffected, for all six.** The categories are still declared, still read by the
launch cascade so every entry keeps being delivered, still authored by hand in the settings YAML,
and **readable at the box and workset nouns** — but ⚑ read them at the CATEGORY key now
(`kanibako box get <box> box.caches`), which returns the whole map. The per-entry spelling
`box.caches.<destination>` is no longer a *key* — it has no `set` — but `get` still reads that far
into the value, so an entry you have just hand-edited can be checked one at a time; *Bind entries
are keyed by DESTINATION; entry names are gone* shows the file shape and records where that read
stops.

**Why the repoint went too.** The same reason the arms lost theirs: these categories **are** single
keys whose value is a map keyed by the mount **destination**, so there is no per-entry key left for
`set` to name. Keeping a write route for four categories while the other two refused would have
meant two rules for one shape.

---

### 2.21 `workset share`: the destination identifies a share, not a name

**What changed.**

```
# before                                    # now
workset share add WS NAME host:guest        workset share add WS host:guest
workset share rm  WS NAME                   workset share rm  WS DEST
```

`rm` takes the **box destination**, typed exactly as `share list` prints it. The raw listing's
columns change from `NAME / MODE / BIND(host:dest)` to **`DEST / MODE / SOURCE`**, and the messages
follow it: `Added rw share 'data'` → `Added rw share at '/home/agent/data'`, and the error
`no share 'x'` → `no share at 'x'`. `share list --effective` still prints `source -> dest [mode]` for
every share a box actually receives; a share that a `masks` entry or another binding swallows now
prints as `dest [mode] (declared: source)` with the reason it produces no mount indented beneath. If
the working set's declarations collide, `--effective` refuses instead of listing — one line saying it
cannot answer and why, then the refusal a launch gives, at rc 1.

**⚑ ACTION REQUIRED IF YOU HAVE EXISTING WORKSET SHARES — re-add them.** The stored shape changed
too, and at launch an old entry is **not** rejected: it is misread. A share written by an earlier
version looks like

```yaml
workset:
  bindings:
    rw:
      mydata: [/host/data, /home/agent/data]   # name -> [source, destination]
```

and now parses as **destination `mydata`** with `/home/agent/data` read as **mount options**, because
the destination is the key and a two-element value means `[source, options]`. Both shapes are legally
two elements, so nothing can tell them apart.

Nothing gets mounted somewhere unexpected: a path is not a valid mount option, so the launch fails
at the container runtime instead. But it fails *without naming this as the cause*, which is why the
entry has to be rewritten rather than left to be discovered.

**The fix takes one command per share** — re-add it, which rewrites the entry in the new shape:

```
kanibako workset share list <WS>                 # see what you have
kanibako workset share add  <WS> /host/data:/home/agent/data --mode rw
```

Or edit the workset settings file by hand: key on the destination and drop it from the value —
`{/home/agent/data: [/host/data]}`. **`share list` will not print an old entry at all** — it refuses
the file and names the offending entry, because a share whose key is a bare name has no honest
destination to show in the `DEST` column. That refusal is how you find them.

**Why the name went.** It never identified anything. Two shares at one destination were already an
error, and that error was always decided on the **destination** — never on the name. So the name was
a label that could not change any outcome, while making it possible to write two entries that looked
distinct and were not. Making the destination the identity turns a rule that was enforced by hand
into one the data structure enforces by construction.

**Re-adding is how you repoint.** `share add` at a destination that already has a share replaces its
source, and says `Updated` rather than `Added`. There is no separate edit verb.

**One thing that did NOT change, so you are not surprised by it.** A destination is unique *within
one mode*. Adding the same destination `--mode rw` and then `--mode ro` still puts one destination in
both arms, which is a launch-time collision — the same outcome as before, when it took two different
names to produce it. The share help text used to claim two shares could never target one
destination; that claim was wrong before this change and has been corrected.

### 2.22 New fixed box directory `~/.kanibako/`; the helper socket and log moved into it

**What changed.** Inside a box, the helper hub socket and the helper message log are now mounted at
fixed paths under a new directory, and no longer follow that box's `$XDG_STATE_HOME`:

| Inside the box | v1.7.x | v1.8.0 |
|---|---|---|
| helper socket | `$XDG_STATE_HOME/kanibako/helper.sock` | `~/.kanibako/state/hub/helper.sock` |
| helper message log | `$XDG_STATE_HOME/kanibako/helpers.jsonl` | `~/.kanibako/state/helpers.jsonl` |

`~` is the box's home, so in practice `/home/agent/.kanibako/state/`. Both filenames are unchanged,
and the **host-side** log path is untouched.

**You are still served at the XDG location.** Once the box is up, kanibako points
`$XDG_STATE_HOME/kanibako` at `~/.kanibako/state` with a symlink, so anything that resolves the XDG
way finds the same files. With no `XDG_STATE_HOME` set that means `~/.local/state/kanibako` — the
exact path v1.7.x used — keeps working. The projection is made **after** the box is live, which is
the only time the box's own XDG settings can actually be read.

**⚑ The one case that needs a hand: a box created before v1.8.0.** Such a box already has a real
directory at `~/.local/state/kanibako` (it was a mount destination), and kanibako will **not** delete
a directory you own. It leaves it alone and logs a warning, so the symlink is not created and that
old path keeps showing stale, empty files. Nothing breaks — `kanibako helper` and `kanibako fork`
read `~/.kanibako/state` directly — but to get the XDG path served again, remove the stale directory
inside the box once and relaunch:

```
rm -rf ~/.local/state/kanibako     # inside the box; it holds nothing but dead mountpoints
```

**Who else this affects: a box that sets `XDG_STATE_HOME` to a non-default absolute path.** The
mount itself no longer follows that setting — but the post-boot symlink does, so a reader using
`$XDG_STATE_HOME/kanibako/hub/helper.sock` still lands on the socket. Only something that ran *before*
the box finished starting would see the difference.

**Why.** A mount destination is written into the container runtime's arguments before the box
exists, and a `seeded` copy runs at `create` with no container at all — so a destination containing
`$XDG_STATE_HOME` had to be resolved by the **host**, guessing what the box would say. That guess
was maintained by hand in four places, and they were already out of step: kanibako derived the mount
destination from `$XDG_STATE_HOME` while hardcoding the matching directory creation at
`~/.local/state`, so a box that set the variable got its directory made in one place and its socket
mounted in another. `~/.kanibako/` is a fixed location that resolves identically on both sides,
always — and it is the general answer for anything else in this class, so the same fix does not have
to be re-invented per feature. XDG compliance comes back afterwards, properly, from inside the live
box.

---

### 2.23 Bind entries are keyed by DESTINATION; entry names are gone

**What changed.** Every bind-shaped category — `bindings.ro`, `bindings.rw`, `caches`, `seeded`,
`common`, `synced` — is now a **single key** whose value is a map from the box **destination** to
`[host_src]`. The entry NAME no longer exists anywhere.

```yaml
# v1.7.x — name-keyed: the name is the key, the destination is inside the value
box:
  caches:
    npm:  ["/host/npm-cache", "~/.npm"]
    pip:  ["/host/pip-cache", "~/.cache/pip", "Z,U"]

# v1.8.0 — dest-keyed: the destination IS the key
box:
  caches:
    "~/.npm":       ["/host/npm-cache"]
    "~/.cache/pip": ["/host/pip-cache", "Z,U"]
```

The value's optional second element is still the mount options, exactly as before.

**⚑ You must edit your settings files. There is no shim.** v1.8.0 is a deliberate clean break, so
kanibako does not read the old shape and does not rewrite it for you. A file still in the old shape
is **refused loudly**, naming the entry and the category — it is not silently ignored, and it does
not half-load.

**Where to look.** Any settings YAML you have hand-written: the system settings file, a workset's,
a box's, and `agents/<node>/agent.yaml`. Check for a `caches:`, `seeded:`, `common:`, or `synced:`
table whose sub-keys are names rather than paths. (`bindings.ro` / `bindings.rw` already moved to
this shape earlier in v1.8.0 — see *Bind entries are edited in the settings file, not from the CLI*
and *`workset share`: the destination identifies a share, not a name*.)

**Two entries that shared a destination cannot both survive.** The destination is now the identity,
so a category cannot hold two entries at one path. If you had two names pointing at the same
destination, keep the one you meant; kanibako refuses the pair rather than silently dropping one.
(*Different* categories, or different scopes, at one destination are unaffected — those are
different keys, and the collision table in *Mount collisions are now hard errors (a working config
can start failing)* decides between them exactly as before.)

**Reading a category.** `get` reads the CATEGORY key and returns the whole map — but you
must **name the subject box or workset**. Given a single positional argument, kanibako reads
`box.caches` as a *project name*, not as a key:

```
kanibako box get <box> box.caches                     # the map
kanibako workset get <workset> workset.caches         # the map
kanibako box get <box> "box.caches.~/.cache/uv"       # one entry, by its destination
kanibako agent get <node> caches                      # the agent node's own map
kanibako agent get <node> "bindings.ro.~/.ro/x"       # one bindings entry
```

Quote a destination at the shell: most of them contain `~` and `/`. ⚑ On the **`agent`** noun the
key is spelled as a **tail** — the node is the subject, so `agent get claude caches`, never `agent
get claude agent.claude.caches`, which repeats the node inside the key and refuses.

This closes a gap: `box.bindings.ro`, `box.bindings.rw`, and `box.masks` previously read back
`(not set)` even when set, because nothing claimed the bare key.

**⚠️ Known limitation — three gaps in that read surface,** all real at v1.8.0:

- **A category key is readable only at its OWN noun.** `kanibako system get system.caches` works;
  `kanibako system get box.caches` is refused and points you at `kanibako box get <box>
  box.caches`. The reason is that these tables are merged *entry by entry* across tiers, so any one
  noun holds a fragment rather than the value — asking the `system` noun for `box.caches` would
  print a partial map no box ever sees. There is no one place to see every scope's category tables
  side by side; for that, use `kanibako box show <box> --effective`, which resolves the whole
  cascade for a real box.

- **A *per-agent* category key is not readable at a file-scope noun.** `kanibako system get
  agent.<agent>.caches` — and the other six categories under `agent.<agent>` — is refused, because
  the table lives in `agents/<agent>/agent.yaml` and the file-scope nouns do not open that file.
  The refusal points at `kanibako agent get <agent> caches`, which does read it, so the surface
  exists; it is just at a different noun. (The any-agent tier is not affected: everything under
  `agent.default.` — the seven `<category>` tables *and* the behavior leaves, `agent.default.model`
  and the rest — is stored in the system settings file and reads at `system get` like any other
  system key. There is no `agents/default/agent.yaml`, so `kanibako agent get default …` is not the
  spelling for it.)
- **`masks` has no per-destination read anywhere.** `kanibako box get <box> "box.masks.~/.m"` is
  refused by name — a mask's value is a marker rather than a source, and nothing claims the
  per-entry slot. Read the whole `masks` map instead.

⚑ The per-destination read of the other five categories is a read *into* one key's value, not a
key of its own — which is why there is no matching `set`, and why the `agent` noun refuses
`caches.<destination>` **by name** (only its `bindings` arms answer a per-entry read). That is a
refusal, not a silent miss: it tells you the entry lives in the file.

**So how do you check the edit you just made?** Use the read above to confirm the YAML parsed into
the shape you meant — it *echoes* the stored map and does not validate it — and then run `kanibako
box show <box> --effective` on a box the edit applies to. That resolves the real launch snapshot,
so a malformed entry in the box, workset **or** system tier is named there. An agent node's file
echoes back the same way (`kanibako agent get <node> caches`), but only the echo half:
`kanibako agent show <node> --effective` does not report category entries at all, so for the
validating half rely on the launch to refuse a bad entry.

**Seed and sync destinations moved to guest spelling.** The three template seed layers
(`system.seeded` / `agent.<agent>.seeded` / `workset.seeded`) target `~/` instead of a host path
under the box store, and kanibako resolves that to the box store when the copy runs.
**Nothing about where your files land changes.** If you had declared a `seeded` or `synced` entry
with an absolute *host* destination, respell it as the guest path you actually want written.

**⚑ `seeded` and `synced` are still COPIES.** They share a way of writing an entry down with
`bindings`; that says nothing about what is done with it. A seed still copies once at `create` and
never clobbers existing content, and a `synced` entry is still re-copied per launch behind its mtime
gate.

**Why.** A destination can be bound exactly once, so it is the thing that actually identifies an
entry — while a name was free-floating: two names could claim one destination with nothing able to
tell which was meant, and renaming an entry silently created a second one. Keying by destination
makes the ambiguity **unrepresentable** rather than merely detected, and it makes one shape serve
all six categories instead of two shapes that were 2-element-legal with opposite meanings.

---

### 2.24 `masks` is a map keyed by destination; a list is refused

**What changed.** `<scope>.masks` names the box paths to hide behind a tmpfs. In v1.7.x it was
written as a **list**; it is now a **map keyed by the box destination**, like every other
destination-keyed category (see *Bind entries are keyed by DESTINATION; entry names are gone*) — but
its value is not a source, because a mask has none. The value is a three-state marker.

```yaml
# v1.7.x — a list of destinations
box:
  masks:
    - "~/secret"
    - "~/workspace/private"

# v1.8.0 — keyed by destination
box:
  masks:
    "~/secret":            true
    "~/workspace/private": true
```

**⚑ Edit your settings files.** Until now a list was **silently dropped**: no tmpfs was mounted, no
warning was printed, and the path you meant to hide stayed readable inside the box. It is now
refused by name, so a leftover list stops the launch and tells you what to write instead. If you
carried a `masks:` list forward from v1.7.x, **it has not been masking anything** — check what that
path exposed before you assume the mask was in force.

**The three states.** `true` (or a bare key with no value) masks the path. `null` **unmasks** it —
it removes a mask inherited from a wider scope, which a list had no way to express. Omitting the key
inherits whatever the wider scope said.

```yaml
box:
  masks:
    "~/shared-secret": null   # the workset masks this; this box does not
```

**Where to look.** Any settings YAML you hand-wrote: the system settings file, a workset's, a box's,
and `agents/<node>/agent.yaml`. Check for a `masks:` table written with `-` bullets.

**Why.** Keying by destination is what makes the containment rules in *Mount collisions are now hard
errors (a working config can start failing)* decidable at all — a mask and a bind at one path, or a
mask inside another mask, are questions about destinations. It also makes the per-entry cascade
real: a box can now override *one* inherited mask instead of replacing a whole list, and unmasking
becomes expressible rather than impossible.

---

### 2.25 A mask now hides its path instead of making it read-only

**What changed.** A `masks` entry mounts a tmpfs over the box path. That tmpfs was created with
podman's default `tmpcopyup`, which **copies whatever already sits at the destination up into the
new tmpfs** — so everything under a masked path stayed plainly visible inside the box, merely
read-only. The tmpfs is now mounted `notmpcopyup` and the masked path shows **empty**.

**⚠️ This changes what your existing masks do, at the next launch, with no config change.**

```
# before                                # now
$ ls ~/private                          $ ls ~/private
notes.md  keys.txt                       (empty)
$ cat ~/private/keys.txt                $ cat ~/private/keys.txt
<the file's contents>                   cat: ...: No such file or directory
```

**What you must do.**

- **If you were relying on reading through a mask** — some boxes ended up using a mask as a
  "read-only bind of the box's own home directory" — that no longer works, and it never was what a
  mask meant. Declare a `bindings.ro` entry for the path instead: it is the category that means
  *put this here, read-only*.
- **If you were masking a path to hide it** — the common case — nothing to do; it now does what you
  asked. **Check what was exposed in the meantime**: anything under a masked path has been readable
  inside every box that mask applied to.

**Nothing on the host moves or is deleted.** A mask has never touched host content; it only decides
what the box sees. Whatever lives under the masked path in the box's home directory is still there
on the host, untouched, and is visible again the moment the mask is removed.

**Why.** A mask says NOTHING MAY BE HERE — it is the inverse of a binding, not a variant of one. A
void with the old contents copied into it is not a void, and the difference is a security one: the
paths people mask are the ones they most want gone.

---

### 2.26 Masks now work in a box with the vault disabled

**What changed.** If your box has the vault turned off (`box.enable_vault` false), **every mask you
declared was silently discarded** — no tmpfs, no warning, nothing in the log. `<scope>.masks` is an
ordinary key that has nothing to do with the vault, so a declared mask is now emitted either way.

**⚠️ This changes what a vault-disabled box sees, at the next launch, with no config change.** A
path you asked to mask has been readable all along in these boxes; now it is actually hidden.

```
# a box with the vault disabled and `box.masks: {~/private: true}`
# before                                # now
$ ls ~/private                          $ ls ~/private
notes.md  keys.txt                       (empty)
```

**What you must do.**

- **If you have a vault-disabled box with masks declared** — the mask starts working. **Check what
  was exposed in the meantime**: anything under it has been readable inside that box for as long as
  the mask has been declared.
- **If you were (knowingly or not) depending on the mask NOT applying** — remove the mask entry
  rather than turning the vault back on. The vault was never what suppressed it.
- **Every other box is unaffected.** Boxes with the vault enabled already emitted their masks.

**Why.** The gate was left-over wiring, not a decision. When the only mask was a single hardcoded
tmpfs over `~/workspace/vault`, it genuinely was part of the vault, and it sat in the same block as
the vault's own mounts. Those mounts moved out to the category resolver and the default mask was
dropped, but the `if vault enabled` wrapper stayed behind and kept gating a user key on an unrelated
setting. A declared category that disappears without a word is the one outcome the closed keyspace
forbids — the same defect as *`masks` is a map keyed by destination; a list is refused*, on a
different axis.

---

### 2.27 A mask hides the binds nested under it

**What changed.** Your box's mounts are now assembled by folding every scope's declarations over the
box home, in scope order, into one map keyed by destination. In that fold a mask **clears everything
at or inside its destination**. Until now a bind declared *inside* a masked directory was mounted
anyway and stayed plainly visible through the mask.

**⚠️ This changes what a box with a mask over a bind sees, at the next launch, with no config
change.**

```
# box.masks: {~/private: true}   +   box.bindings.ro.~/private/notes: /host/notes
# before                                # now
$ ls ~/private                          $ ls ~/private
notes                                    (empty)
```

**What you must do.**

- **If you declared a mask and a bind underneath it and wanted both** — they were never compatible;
  the mask was simply not enforced. Move the bind to a destination outside the masked directory.
- **If the bind is the one you want** — remove the mask, or mask a narrower path that does not
  contain the bind.
- **A box with no mask, or with no bind under a mask, is unaffected.** Same destinations, same
  sources. One ordering note: the whole mount set is now emitted shallowest-first — the agent's own
  delivery binds (its binary, launcher, and shared install dir) included, where they used to be
  emitted ahead of everything else — so a nested mount always follows the mount it sits inside.

**Scope direction decides which of two things happens, and both are new.** The fold applies each
scope in turn — `system`, then `agent`, then `workset`, then `box` — and a mask clears what is
already there. So the sweep above is what you get when the mask is declared at the **same scope as
the bind or a more specific one**, which is the ordinary case (both in your box's settings file, or a
box mask over a workset bind): the bind is dropped and the box starts.

The reverse — a mask at a **broader** scope than the bind nested inside it, say a workset mask over a
box bind — **stops the launch** with an error naming the bind, the mask, and the destination. It is
the same rule; the fold simply meets that arrangement in the other order, and a declaration it has
already placed is refused rather than silently removed. See *A mount set that cannot be assembled
now stops the launch*, which lists this among the arrangements that now refuse.

Either way, a bind inside a mask is not a supported arrangement and has not been one — until now it
survived only because the mask was never enforced against it.

**A mask and a bind at the SAME destination.** This is the other half of the same rule, and it moved:
the declaration at the more specific scope takes the destination. A `box.bindings.ro` entry at the
destination of a mask your agent or workset declares is now mounted there, where the mask used to win
that destination outright and hide it. The masks a box receives are read off the assembled mount set,
so a mask that lost its destination is not mounted over the bind that took it.

```
# agent.<agent>.masks: {~/contested: true}  +  box.bindings.ro.~/contested: /host/dir
# before                                # now
$ ls ~/contested                        $ ls ~/contested
 (empty — the mask won)                  (the contents of /host/dir)
```

**Two cosmetic differences you may notice.** Read-write mounts now carry an explicit `rw` in their
options (`Z,U,rw` where `podman inspect` used to show `Z,U`) — podman's default either way, so
nothing about access changes. And the warning for a read-only bind dropped because its source is
missing now names the destination as kanibako resolves it (`/home/agent/canon`) rather than as you
spelled it (`~/canon`). ⚑ The same is true of the two warnings on the **create-time seed** path (a
seed whose source is missing, and a seed whose destination falls outside the box home): they name
the resolved destination too, for the same reason — the seeds are assembled by the same fold, and an
entry's destination is now its identity, so there is no separate name left to print.

**Why.** A mask is the inverse of a bind, not a peer of it: it exists to make a path empty inside the
box. Emitting a mask and then mounting something into the space it was supposed to empty left the
guarantee half-kept, and which half you got depended on path depth. Assembling the whole mount set
once, in one place, is what makes "a mask is a void" a property of the result rather than a hope
about ordering. This is the same correction as *`masks` is a map keyed by destination; a list is
refused*, *A mask now hides its path instead of making it read-only*, and *Masks now work in a box
with the vault disabled*, on the last axis where a mask could still be quietly defeated.

### 2.28 A missing bind source is handled by destination, not by who declared it

**What changed.** When a bind's host source does not exist at launch, kanibako has three answers:

| what happens | which destinations |
|---|---|
| the launch stops with a clean error | the agent's own delivery binds — its binary, launcher, and shared install dir — and kanibako's packaged core canon |
| the launch stops, naming the path and a cure | the workspace, and the system and workset channel roots |
| the source is created, with a `Note:` line | every other `rw` source |
| the bind is dropped silently | every handbook chapter except `SYS_CONTENTS.md` (which warns), the agent's best-effort shares, and a plugin's charter chapter when the plugin ships none |
| the bind is dropped with a warning | everything else |

**⚠️ A launch no longer creates a workspace or a channel root.** `setup` makes the system roots and
the primary workset's, `workset create` a named workset's, and `create` a box's workspace and inbox.
A host or a workset whose roots were never made (one created before v1.8.0 and never launched)
refuses its first launch, naming each root and its cure: run `kanibako setup`, or `mkdir -p` the
path it names. A standalone box's missing workspace refuses too; it is no longer recreated empty.

Which answer a bind got used to depend on how it was **declared** rather than on where it lands: the
agent's delivery binds were emitted separately, carrying their own rule, and the silent case was a
flag on the declaration itself. The whole mount set is assembled in one place now (see *A mask hides
the binds nested under it*), so the answer is attached to the **destination** and applies to
whichever declaration wins it — at any scope.

**⚠️ A `general/` chapter you have not created is now silent rather than warned.** A `general/`
chapter under `~/canon/handbook/` that you never made is dropped with no output at all, as the
per-scope chapters already were: one rule now covers every handbook chapter, and a warning at every
launch is the noise that trains you to ignore warnings. `SYS_CONTENTS.md` is the exception, and still warns.

**⚠️ For the agent's delivery binds this changes one case, and it is one you would have to have gone looking for:** a bind of your
own at one of the agent's delivery destinations. Repointing `~/.local/bin/<agent>` (or the agent's
launcher or install dir) at a source that is not there no longer warns and starts the box anyway —
it stops the launch:

```
Error: <agent> mount source disappeared before launch: binding '/home/agent/.local/bin/<agent>'
source missing: /your/path
```

**⚠️ And the clean error now covers kanibako's own packaged core canon, which refuses
`kanibako create` too, not only the launch.** A box cannot be delivered a canon it was never given:
`COLLECTION.md`, the charter's contents, and the charter's `general`, `workset`, and `box` chapters are read
straight out of the installed package, and a missing, empty, or incomplete packaged canon root is a
broken install rather than a canon-less box. `kanibako create` resolves the same bind table a launch
does, so it stops at the same place, on stderr and with exit 1:

```
Error: kanibako's packaged canon root is missing: <path>/kanibako/data/rom/canon
```

An empty root refuses the same way, naming only the root; an incomplete one names the entries it
did not find.

**What you must do.**

- **If you repoint one of the agent's delivery destinations**, make sure the source exists. That is
  the same safe-fail the agent's own binds have always had — a box whose agent binary did not mount
  is a box that cannot run its agent, and it is better to hear that than to be dropped into it.
- **If `kanibako create` refuses over a missing packaged canon source**, repair the install and
  re-run it as `kanibako create --recover <path>` (`kanibako create --standalone --recover <root>`
  for a standalone box). That re-run completes the create the refusal interrupted; a bare
  `kanibako create` now refuses and names it.
- **If a named workset box's first launch refuses this way**, the box is left without its canon
  skeleton, and no command recovers it yet.
- **If you do not repoint them, nothing else changes.** Every destination not named above keeps the behavior it had:
  a read-only bind with a missing source is dropped with a warning, a read-write one has its source
  directory created.

**Why.** The policy was never a fact about *who declared* a bind — it is a fact about *what lives at
that destination*. Carrying it on the route meant one destination could be answered two ways
depending on which emitter reached it, and it is exactly the destination the agent needs that must
not be the one that degrades quietly.

---

### A link a box could have planted in a channel directory stops the launch

**What changed.** Any box can write the channel directories bound into it, so any box can swap a
directory there for a link to elsewhere on the host. A launch no longer follows one. It stops, naming
the path, when a channel root nested in another channel directory is a link, or when a bind source
there (another box's inbox, a `share_global` directory) has a link at or above it. A directory there
that cannot be read stops it too: it cannot be checked. A channel root nested in no other may still be
a link. This extends the missing-root refusal in *A missing bind source is handled by destination, not
by who declared it*.

**What to do.** Run the cure the refusal prints:

- a link a box made: `rm` it (and `mkdir -p` a nested root, as printed);
- a workset's mail you linked elsewhere: move the whole partition instead, with
  `kanibako workset set <workset> workset.channels.mailboxes=<target>` (a standalone box has no
  workset to set, so only the `rm` applies);
- a nested root you linked: point its key at the target (`kanibako system set` or `workset set`, as printed);
- an unreadable directory: `chmod u+rwx` it.

A directory a box made with `sudo` belongs to a host subuid, so the refusal prefixes that cure with
`podman unshare`.

A single bind source has no `set` cure; see *Bind entries are edited in the settings file, not from the CLI*.

---

### 2.29 A `synced` entry lands inside the bind that covers it, and is applied later in the launch

**What changed.** `<scope>.synced` entries — the files re-copied into the box on every launch, which
is how host credentials reach it — are delivered from the assembled mount set now (see *A mask hides
the binds nested under it*) rather than from a pair of hardwired paths. Three consequences, in the
order you are likely to notice them.

**1. A synced destination inside one of your own binds now arrives where the box can see it.** A
synced destination is written box-side (`~/…`), and until now exactly two of them worked: anything
under `~/workspace` was written into the project directory, and everything else under `~` was written
into the box's home directory. If you pointed a synced entry at a path that some *other* bind covers
— a vault path, a channel path, a directory you bind yourself — the copy was written underneath the
mount rather than into it, so the box never saw the file and nothing said so. The destination is now
resolved through whichever bind covers it, and the copy lands in that bind's host source:

```
box:
  bindings.rw:
    "~/notes": ["/srv/notes"]
  synced:
    "~/notes/today.md": ["/srv/inbox/today.md"]     # -> /srv/notes/today.md, visible in the box
```

**⚠️ If you were relying on the old landing spot, the file moves.** Nothing that was *visible in the
box* changes location — the old path was shadowed by definition — but a host-side script that read
the copy out of the box home directory will not find it there any more.

**2. A synced destination inside a read-only bind, or under a `masks` entry, is skipped with a
warning.** There is no host location to deliver to in either case: a mask is a tmpfs with no source
at all, and writing into a read-only bind's source would put content on the host that the box is
mounted read-only against. Both used to be written under the box home, i.e. behind the mount, where
nothing read them. A destination that no bind covers at all is skipped the same way:

```
synced /home/agent/private/notes.md: /home/agent/private is a mask (tmpfs, no host source); skipping
synced /home/agent/vault/ro/x: /home/agent/vault/ro is bound read-only; skipping
synced /srv/x: no binding covers this destination; skipping
```

These three messages replace the single `guest_dest … is outside /home/agent` warning, and they name
the destination as kanibako resolves it (`/home/agent/x`, not `~/x`) for the same reason the ones in
*A mask hides the binds nested under it* do.

**One arrangement is not skipped, and it is the mask's *own* destination.** A synced entry whose
source is a single **file**, aimed at exactly the path a mask names, is delivered — and that mask is
**not mounted for the box at all**. One file filling one void is total, so nothing is left
half-hidden. A **directory** copied at that same destination is still skipped, since it would leave
the mask partly populated; and a mask *above* the destination still skips both.

```
box:
  masks:
    "~/.config/agent/creds.json": true    # a void at one file path
    "~/private": true                     # a void at a directory
  synced:
    # a FILE at the mask's own point -> delivered, and no tmpfs is mounted there
    "~/.config/agent/creds.json": ["/srv/creds.json"]
    # a DIRECTORY at a mask's own point -> skipped, and the mask still applies
    "~/private": ["/srv/private"]
    # anything UNDER a mask -> skipped, file or directory alike
    "~/private/notes.md": ["/srv/notes.md"]
```

**⚠️ A mask you rely on stops applying if a synced file is aimed at its exact destination.** Declaring
both was previously a contradiction that resolved in the mask's favor and delivered nothing; now the
file wins the destination outright. If you meant the void, remove the synced entry — or aim it
somewhere the mask does not name.

**3. Synced entries are applied later in the launch, after credential sync.** The pass now runs once
the mount set is final — which is also after the plugin's own credential refresh, and after the three
checks that can abort a launch (an unusable host agent binary, a failed authentication check, an
agent bind whose source vanished). Two differences follow: a launch that fails one of those checks no
longer refreshes your synced files on the way out, and where a `synced` entry and the plugin's
credential sync write the *same* host file, the `synced` entry is applied second and wins. It used to
be applied first and lose.

**4. A synced destination that is exactly a bind's destination is now allowed, and both are
delivered.** This one used to refuse the launch: *"Category collision at '…': a 'synced' copy and a
'binding' mount target the same destination. A copy cannot override a live mount"*. It no longer
does, and nothing else refuses it in its place. Consequence 1 above is the reason — the copy is
written *through* the bind that covers it, so at the exact destination it is written into that
bind's own host source:

```
box:
  bindings.rw:
    "~/notes": ["/srv/notes"]
  synced:
    "~/notes": ["/srv/inbox/notes"]     # -> contents copied into /srv/notes; the bind stays
```

**The mount is not replaced and the rest of the bound directory is untouched** — the copy overwrites
what it names and nothing else. If the covering bind is read-only the copy is still skipped with the
warning consequence 2 describes; a `masks` entry skips it too, except at the mask's own destination
with a file source, which consequence 2 spells out.

**⚠️ A configuration that refused to launch now launches.** If you declared this pair deliberately,
expecting the error to stop you, it will not any more. There is no configuration that launched before
and refuses now.

**What you must do.** Nothing, unless you have a `synced` entry aimed at a destination covered by
some bind other than home or the workspace. Check the launch warnings once: the three messages above
name every entry that is now being skipped, and each names the bind that decided it.

**Why.** A destination means whatever the box's mount set says it means; that is the whole point of
assembling the mounts in one place. Resolving a copy against two hardwired paths instead made the
answer right for the two binds that were hardwired and silently wrong for every other one — and
"silently wrong" for `synced` means the wrong credentials, or none, with a launch that reports
success.

---

### 2.30 `synced` is written once at box creation, and a `seeded` entry sharing that destination is kept

**What changed.** Two things, and they only make sense together.

**1. `box create` now writes every `synced` entry once, unconditionally.** It happens immediately
after the box is seeded, into the bind that covers the destination (see *A `synced` entry lands
inside the bind that covers it, and is applied later in the launch*), before anything is launched. A
launch still re-copies synced entries, still only when the host source is newer than the copy
already in the box — that is unchanged.

**2. A destination declared under both `seeded` and `synced` now keeps both entries.** The seed is
applied first, at create, and the sync then overwrites it. Until now the seed entry was discarded and
only the sync was ever delivered.

**Why the two go together.** A launch decides whether to re-copy a synced entry by comparing
timestamps: if the copy in the box is at least as new as the host source, there is nothing to do.
**That comparison only means anything if the copy in the box was written by the sync.** Nothing made
that true. `seeded` entries are copied once, when the box is created, and the copy preserves the
source file's own timestamp — so if a seed source happened to be newer than a sync source aimed at
the same place, the seed's content sat at that destination looking up to date, and every launch
thereafter skipped the sync. Permanently, with nothing in the log, at a destination that is usually a
credential.

Writing the sync once at creation, irrespective of timestamps, makes the assumption true from the
box's first moment: the destination holds sync-written content, and the launch check compares against
the sync's own previous write. The arbitration that used to paper over this — dropping the seed entry
— is no longer needed, so a declared entry is no longer thrown away.

**What you must do.** Nothing for an existing box: this changes what happens at `create`, and an
existing box has already been created.

For a **new** box, check for any destination you have declared under both categories:

```yaml
box:
  seeded:
    "~/.config/tool/config.toml": ["/etc/skel/tool.toml"]   # applied first, at create
  synced:
    "~/.config/tool/config.toml": ["~/host/tool.toml"]      # then overwrites it, at create
```

Both are delivered now, in that order, so the sync's content is what the box ends up with — the same
end state the old arbitration produced, reached by delivering both rather than by discarding one. The
difference is visible only if the two sources are directories: the seed's files that the sync does not
also carry now survive underneath, where before they were never written at all.

⚑ The refusal for a `seeded` destination outside the box home is unchanged, and a `synced` entry at
the same destination does not excuse it. It is still reported by name.

**Why.** The timestamp check is an optimization — it exists so an unchanged source costs nothing —
and an optimization was deciding which of two declared entries a box received. Making the sync write
its own destination once at creation fixes the assumption the check was built on, instead of deleting
one of the user's entries to keep the assumption from being tested.

### 2.31 A mount set that cannot be assembled now stops the launch

**What changed.** A box's mounts are assembled by folding every scope's declarations over the box
home in scope order (see *A mask hides the binds nested under it*). That fold has always had rules
about what an arrangement may be, and until now it applied them silently: when a configuration broke
one, the fold was abandoned, the launch quietly fell back to the older mount-resolution route, and
the box started anyway — usually with the arrangement you asked for, sometimes with an arrangement
nobody asked for. **The fold's refusals now stop the launch, by name, with the reason.** Your files
did not change; the rule did.

**This cannot happen on a default install.** Every arrangement below requires a binding, mask, seed,
or sync entry that you wrote. Nothing kanibako ships declares one, in any box mode, with or without
an agent.

**The six arrangements that now refuse:**

- **A binding at or above another binding's destination.** A binding may nest INSIDE another; it may
  not take another's exact destination, nor sit above one. Mount order follows the path, not the
  order you declared things in, so the one underneath could never be reached.
- **A binding inside a mask.** A mask is a void; a binding inside it would be swallowed. (A mask
  INSIDE a binding is fine, and is what *A mask hides the binds nested under it* describes.)
- **A mask on another mask** — at its point or inside it. A void within a void hides nothing the
  outer one is not hiding already.
- **A mask at or above the box home.** Home is the foundation everything else folds over. A mask
  there would leave the box with no home at all.
- **A `seeded` entry with a destination outside the box home.** Seeds are copied into the home store
  before any binding folds, so a destination outside it has nowhere to land. Give it a destination
  inside home, deliver it as a binding, or declare it `synced` — which is not home-only (see *A
  `synced` entry lands inside the bind that covers it, and is applied later in the launch*).
- **A binding whose options contradict its arm.** `ro` in the options of a `bindings.rw` entry, or
  `rw` in a `bindings.ro` one. The mode IS the arm — declare it in the arm that means it.

**And one more, which is new rather than newly-enforced: nothing may be bound at the box home.**
Home is not a binding — it is the foundation the whole set folds over, and kanibako builds it for
every box (see *You can no longer repoint a box's home with a binding*). A `bindings.ro` or
`bindings.rw` entry at `~` is a second claim on that one place, and it now refuses instead of
producing a box whose real home is ambiguous. There is no binding to suppress and nothing to
override; *You can no longer repoint a box's home with a binding* has the cure.

**What you must do.** Nothing, unless you declare one of the arrangements above. To find out before
you hit it, `kanibako box show --effective` resolves the same settings and reports the same refusal
without starting anything.

**The cure is the same one *Mount collisions are now hard errors (a working config can start
failing)* describes**, and the message says so: SUPPRESS the entry you do not want and then declare
the one you do. An override is not enough — these are two different keys, so both survive the
cascade. Set the unwanted key to null in the settings file for its scope:

```yaml
box:
  bindings:
    ro:
      "~/somewhere": null      # suppressed
    rw:
      "~/somewhere": ["/host/path"]
```

**Why.** A refusal that is not raised is a rule that is not enforced. The fold decides what the box
receives; if it rejects an arrangement and the launch proceeds on a different route, then the rule
the fold was applying was never a rule — and the box you get is decided by which route happened to
run. Two of the arrangements above (a binding under a mask, a mask over home) produced a box that
does not match any reading of the configuration. It is better to be told.

---

### 2.32 You can no longer repoint a box's home with a binding

**What changed.** Giving a box a custom home used to be a binding: you wrote an entry at `~` in a
box (or workset, or system) settings file, it overrode the one kanibako ships, and it won.

```yaml
box:
  bindings:
    rw:
      "~": ["/somewhere/else"]     # used to work; now REFUSED
```

**That is gone, and it now refuses the launch by name.** The box home stopped being a binding at
all. It is the *foundation* — the one place the rest of the mount set is folded over, established
before any binding is considered — so there is nothing at `~` to override, and an entry there is a
second claim on the same place. The refusal is the same one you get for any two bindings at one
destination (see *A mount set that cannot be assembled now stops the launch*), and it names both.

**What you must do instead.** Move the box's *store*, which is what its home is derived from. Boxes
live under `workset.boxes`, and a box's home is a directory inside its own place there:

```yaml
workset:
  boxes: /somewhere/else          # box homes become /somewhere/else/<box>/home
```

`workset.boxes` is a **workset-scope** key: write it in the workset settings file (or the system
one), not a box's — a box settings file may not write a scope that contains it, and a top-level
`workset:` table there is dropped with a warning. It relocates the store for the whole workset,
which is the level a box store belongs to. For a lone box, a **standalone** project is the shape
that gives one box its own store to point wherever you like. **Move the existing directory yourself
before the next launch** — kanibako creates a home where it does not find one, so a repoint without
a move gives you an empty box home and leaves the old one where it was.

**If you only wanted a directory from elsewhere inside the box, you did not need this** — bind it
at a destination *inside* home (`~/work`, `~/somewhere`), which is unaffected and always was. This
entry is only about `~` itself.

**Where home shows up now.** `kanibako box show --effective` lists it first, on its own line,
labeled as the foundation rather than as a settings key:

```
  (foundation) meta.box.home = /data/ws/boxes/mybox/home -> /home/agent
  box.bindings.rw./home/agent/workspace = /code/myproject -> /home/agent/workspace  [Z,U]
```

It is no longer among the per-scope `bindings.*` lines, because it is no longer one of them.
`meta.box.home` is a derived, read-only value: it is shown so you can see what your box gets, and
it is not something you can set. Set `workset.boxes` and read `meta.box.home` back to check.

**Why.** There can only be one home, and everything else in the box is somewhere inside it. While
home was one binding among many, that had to be enforced with rules — and the rules could be
argued with: suppress the shipped entry and declare your own, override it at a deeper scope, put a
mask over it. Making home the foundation removes the question instead of answering it. The path a
box's home comes from is now stated in exactly one place, and relocating a box is a property of
where the box lives rather than of its mount table.

---

### 2.33 An environment variable may be declared at ONE scope only

**What changed.** `<scope>.env.<VAR>` entries used to be gathered from every scope and handed to the
launch in scope order, where the last one seen won. So a variable declared at two scopes — say

```yaml
# in the system settings file
system:
  env:
    EDITOR: nano
```

```yaml
# in a box settings file
box:
  env:
    EDITOR: vim
```

started the box with `EDITOR=vim` and nothing said the other declaration existed. **kanibako now
refuses that launch and names both keys:**

```
Error: the environment variable 'EDITOR' is claimed by two keys: 'system.env.EDITOR' at the
'system' scope already holds it, and 'box.env.EDITOR' at the 'box' scope names it again. …
```

**Why.** A variable is a slot with one value, and kanibako assembles a box by letting each scope act
in turn from the outside in — system, then agent, then workset, then box — with the first one to
claim a place keeping it. That is the same rule two bindings at one destination have always
followed, and the refusal is how a slot says it is taken. Two declarations for one variable meant one
of them could never take effect, and you were not told which.

**This cannot happen on a default install.** Nothing kanibako ships declares an `env` entry at two
scopes.

**⚑ But kanibako ships SIX `env` declarations of its own, and your key can contest any of them.**
Each is an ordinary key at exactly one scope, so a key of yours naming the same variable at a
*different* scope is the second declaration this section refuses — even though only one of the two
keys is in a file you wrote:

| kanibako's key | scope | see |
|---|---|---|
| `box.env.COLORTERM` | **box** | *`COLORTERM` passes your host's value through, and is absent when your host sets none* |
| `agent.default.env.TERM` | **agent** | *Every agent now gets the host's `TERM`, so a `TERM` key at another scope refuses* |
| `system.env.KANIBAKO_NAME` | **system** | *The four `KANIBAKO_*` variables kanibako sets for itself are settings now* |
| `system.env.KANIBAKO_AGENT` | **system** | *The four `KANIBAKO_*` variables kanibako sets for itself are settings now* |
| `system.env.KANIBAKO_DIRECTIVE_SEED` | **system** | *The four `KANIBAKO_*` variables kanibako sets for itself are settings now* |
| `system.env.KANIBAKO_AGENT_MARKERS_DIR` | **system** | *The four `KANIBAKO_*` variables kanibako sets for itself are settings now* |

**The cure is always the same, and it is a re-spelling, not a move:** write your value on
*kanibako's own key* — `box.env.COLORTERM`, `system.env.KANIBAKO_NAME`, and so on — in whichever
settings file is nearest the box. That is the *same* key, so it is the ordinary cascade and the
nearer file wins; a `COLORTERM` at system scope, or a `KANIBAKO_NAME` at box scope, is the contest.
The two sections above spell out what each of these variables is for and what changing it costs.

⚑ **A plugin's own variables are agent-scope keys and count too**, and they are not in the table
above because which ones exist depends on which plugins you have installed. Two kinds: the ones a
plugin ships as declared `agent.<node>.env.<VAR>` defaults (claude's
`CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC` and `DISABLE_AUTOUPDATER`), and the *realized* ones
kanibako computes from a setting and installs at the same scope (`ANTHROPIC_BASE_URL`,
`GOOSE_MODEL`, `GOOSE_MODE`, `GOOSE_PROVIDER`, `OPENAI_HOST`). Naming either at some *other* scope
is this refusal. *An agent's own environment variables are settings now, and you can override them*
covers the first kind and *Realized variables are settings entries, and setting one by hand now
refuses* the second, each with its own cure.

**What you must do.** Give the variable **one owner**: keep the key at the scope the value belongs to
and delete the other one. `kanibako box show --effective` resolves the same settings and reports the
same refusal without starting anything, so you can find them before a launch does.

**⚑ One of the two keys may be one you never wrote in any file — check your persona.** If the box
runs a **persona**, that persona's store config supplies its `env:` entries as live agent-scope keys
(`agent.<agent>.env.<VAR>`) on every launch. They are resolution inputs, not file contents — nothing
is written to `agents/<node>/agent.yaml` — so grepping your settings files for the second key
will not find it. A persona that sets `EDITOR` plus your own `box.env.EDITOR` is exactly this
refusal, and the message names the agent-scope key. **The cure there is one of two things:** delete
your own key and let the persona own the variable, or remove that variable from the persona's store
config and keep yours. The "keep the key at the scope the value belongs to" advice above is about
keys in **settings files**; a persona value is not one, so moving it between scopes is not an
option.

**Overriding a value is a different thing, and it still works exactly as it did.** The rule above is
about two *different keys*. The **same** key written in more than one file is the ordinary cascade and
is untouched: a system file may write `box.env.EDITOR` as a default for every box, and a box's own
file may write `box.env.EDITOR` and win.

```yaml
# system settings file — a default for every box
box:
  env:
    EDITOR: nano
```

```yaml
# this box's settings file — wins, and no refusal: it is the SAME key
box:
  env:
    EDITOR: vim
```

So the cure for a refusal is usually one line: move the value you want onto the key you are keeping,
in whichever file is nearest the box.

---

### 2.34 An agent's own environment variables are settings now, and you can override them

**What changed.** Every agent plugin sets a few environment variables its harness needs — claude
disables its in-box self-updater and its non-essential traffic, goose turns off the OS keyring it
cannot reach in a box and names the context files it should load, and each agent names the file
kanibako writes your flattened guidance to (`KANIBAKO_DIRECTIVE_FINAL`). Those used to be handed to
the container on a private path that ran *above* your whole configuration, so no settings key could
touch them.

**They are ordinary settings now.** Each one is a declared default at the agent scope:

```
agent.claude.env.DISABLE_AUTOUPDATER                      = 1
agent.claude.env.CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC = 1
agent.claude.env.KANIBAKO_DIRECTIVE_FINAL                 = ~/.claude/CLAUDE.md
agent.codex.env.KANIBAKO_DIRECTIVE_FINAL                  = ~/.codex/AGENTS.md
agent.goose.env.GOOSE_DISABLE_KEYRING                     = true
agent.goose.env.CONTEXT_FILE_NAMES                        = [".additionalContext.md","AGENTS.md",".goosehints"]
agent.goose.env.KANIBAKO_DIRECTIVE_FINAL                  = ~/.config/goose/.additionalContext.md
```

**To override one, write the same key** in a settings file that may set it — the agent's own
`agents/<node>/agent.yaml`, or the system settings file:

```console
$ kanibako agent set claude env.DISABLE_AUTOUPDATER=0
```

```yaml
# agents/claude/agent.yaml — the same thing, written by hand.  ⚑ `self:` IS
# `agent.claude`, so the env table sits DIRECTLY under it: there is no second
# `claude:` level, and this is the shape the command above writes.
self:
  env:
    DISABLE_AUTOUPDATER: "0"
```

That was not possible at all before this release. ⚑ **And the agent file's half of it needed one
more fix to work** — see *An agent's own environment variables now resolve where an agent-scope key
should*: until that landed, a value written in the flat `self: env:` table above was delivered
*below* the plugin's declared default rather than above it, so this override would not have taken
effect. (A hand-written second `claude:` level under `self:` did reach the cascade and did beat the
plugin default. That spelling is refused outright now — *An agent's own environment variables now
resolve where an agent-scope key should* has the move.)

**What you must do — one case only: if you already set the same variable at another scope.** Because
these are ordinary keys, they take part in the one-owner rule of *An environment variable may be
declared at ONE scope only*. A configuration like

```yaml
# a box settings file
box:
  env:
    DISABLE_AUTOUPDATER: "0"
```

used to launch, with the plugin's value silently winning and yours discarded. **It now refuses the
launch and names both keys.** The cure is the one in *An environment variable may be declared at ONE
scope only* — give the variable one owner — and here that means dropping your `box.env.*` key and
writing the plugin's key instead, with the value you want. Nothing else in your configuration is
affected: a variable no plugin declares is untouched, and overriding by the same key is the ordinary
cascade.

**The variables kanibako does NOT declare are deliberate.** goose's `GOOSE_PROVIDER` / `GOOSE_MODEL`
stay undeclared, because goose owns those in its own persistent config and a kanibako default would
overwrite your choice on every launch. Set them yourself with `agent.goose.env.GOOSE_MODEL` if you
want kanibako to own them, and leave `model` unset or `null`: a `model` that resolves to a value,
`""` included, realizes `GOOSE_MODEL` itself, and the two refuse (*Realized variables are settings entries, and setting one by hand now refuses*).

### 2.35 An agent's own environment variables now resolve where an agent-scope key should

**What changed.** A variable set in an agent's own settings file —

```console
$ kanibako agent set claude env.EDITOR=vim
```

```yaml
# agents/claude/agent.yaml
self:
  env:
    EDITOR: vim
```

— was handed to the container on a path of its own rather than resolved through the settings
cascade with every other key. It arrived *underneath* all of them. **It is an ordinary
`agent.claude.env.EDITOR` key now**, resolving where the agent scope resolves: above `system`,
below `workset`, and expanded like anything else.

**Four things change for you, all of them things that used to happen silently.**

1. **A `system.env.EDITOR` twin now refuses the launch** where it used to win in silence. Two
   keys at two scopes naming one variable is the one-owner rule of *An environment variable may be
   declared at ONE scope only*, and the agent file is an ordinary participant in it now — before,
   the system value simply arrived and yours did not. See the first "what you must do" bullet below.
   Where there is *no* twin, what changed is the cascade position: the agent scope outranks system,
   and the delivery agrees with that now.
2. **A plugin's declared default no longer beats it.** *An agent's own environment variables are
   settings now, and you can override them* says you override a plugin variable by writing the same
   key in a nearer file; from the agent file's flat `env:` table — the one `agent set` writes — that
   did not work, because the plugin's value came through the cascade and yours came in underneath
   it. It works now, and the `agent set` command above is the shortest way to do it. (A hand-written
   second `<node>:` level *did* override, and is refused now; see the third bullet below.)
3. **A persona's stored value no longer beats it.** A persona's store config supplies `env:`
   entries as live agent-scope keys, and the rule has always been that your file wins — the file
   holds your own edits and nothing else, while a persona value is re-read on every launch. The
   env half did not honor that. **If you were relying on a persona value while also having the
   same variable in the agent file, the file's value is what you get now.**
4. **`~` and `{$VAR}` in the value are expanded**, exactly as in a value written in any other
   settings file. Before, an agent-file `env` value reached the box as literal text, so
   `EDITOR: ~/bin/ed` delivered the tilde itself. ⚑ **A reference resolves against kanibako's
   own namespace, not your shell's, and an unknown name is REFUSED**, as in `<scope>.env.<VAR>`:
   `{$HOME}` stops the launch with `Unknown variable: {$HOME}`. A bare `$HOME` is plain text and
   reaches the box as written. The host paths kanibako does know are `{key}` references
   (`{config.data}`, `{meta.box.home}`). For `~` meant for the box, see below.

**What you must do.** Nothing, unless one of these is true:

- **You have the same variable at another scope as well.** An agent-file `env.EDITOR` plus a
  `box.env.EDITOR` are two keys for one slot, which *An environment variable may be declared at ONE
  scope only* refuses — and the box used to take the box-scope value without a word. Give the
  variable one owner.
- **You wrote `~` into an agent-file `env` value and meant it to be delivered as written.**
  Write it as `\~`. A `$` needs no escape (see *References are braced: `{a.b.c}` names a key and
  `{$NAME}` a variable*).
- **You wrote an `env:` or `secret_path:` table under a second `<node>:` level by hand**
  (`self: claude: env:`). **That spelling is refused by name and stops the launch.** See the box
  below — it is the one part of this section that can affect a file you never edited.

#### `self:` is an alias, so nothing nests under it

This one is broader than `env`, and it is the case that can bite a file you never hand-edited.

**`self:` is not a key.** It is an alias that stands for `agent.<that agent>`. So in
`agents/claude/agent.yaml`, a table written like this:

```yaml
self:
  claude:            # ← a second `claude:`
    env:
      EDITOR: vim
```

reads `agent.claude.claude.env.EDITOR` — `self` already *is* `agent.claude`, so the node is named
twice. There is no such key and there never was one. **kanibako now refuses it by name and tells
you the key your spelling reads**, rather than quietly resolving it as though you had written it
the short way.

**It applies to `env:` and `secret_path:` alike, and to any second level** — a literal `default:`
included (`self: default: env:` reads `agent.claude.default.env`, equally impossible). The fix is
always the same: **move the table up one level.**

```yaml
# agents/claude/agent.yaml — the whole of it
self:
  env:
    EDITOR: vim
  secret_path:
    ANTHROPIC_AUTH_TOKEN: ~/.config/claude/token
```

The `agent set` verb writes exactly that shape, so these two are the shortest cure:

```console
$ kanibako agent set claude env.EDITOR=vim
$ kanibako agent set claude secret_path.ANTHROPIC_AUTH_TOKEN=~/.config/claude/token
```

⚑ **Entries you wrote under `self: default:`** — meaning "for every agent" — have no agent-file
spelling at all, because the flat table above belongs to *this* agent. Write that tier in the
**system** settings file:

```yaml
# the system settings file
agent:
  default:
    env:
      EDITOR: vim
```

**Why refuse it rather than keep accepting it?** Because it was never one spelling — it was two,
and the other one won. A file carrying both a nested and a flat table of the same category lost
the nested one *wholesale*: an entry spelled only under `<node>:` was not overridden, it was
absent, with no message. `secret_path` is the one to check first, since that spelling predates the
move to the flat table and may sit in a file you have not opened in a while — and a silently
dropped token pointer looks like an auth failure, not a config error.

⚑ **`bindings:` moved too, and its own section has the detail.** At the time this section was
first written it was the one table still nested; it is flat now, like everything else, and the
nested spelling is refused with the rest. See **"An agent's settings file has ONE level: everything
sits directly under `self:`"**, which covers every category in one go.

`kanibako box show --effective` resolves the same settings a launch does, so it will show you the
resulting values (and report the refusal, if any) without starting anything.

### 2.36 The four `KANIBAKO_*` variables kanibako sets for itself are settings now

**What changed.** Every box has always come up with four variables kanibako sets from the launch
itself:

| variable | what it carries |
|---|---|
| `KANIBAKO_NAME` | the box's name — what the channel system addresses your mailbox by |
| `KANIBAKO_AGENT` | the resolved agent this box is running, in the spelling you type (`navigator+claude`) |
| `KANIBAKO_DIRECTIVE_SEED` | the in-box path of the kickoff file your guidance chain starts at |
| `KANIBAKO_AGENT_MARKERS_DIR` | the in-box directory agent sessions write their liveness markers to |

They were written onto the container's environment *after* your settings had been resolved, so they
sat above every settings file, above a persona, and above `-e`. **They are ordinary
`system.env.<VAR>` keys now** — kanibako derives them at launch and enters them at the system scope's
floor, and they reach the box through the same one channel every other variable does. `kanibako box
show --effective` lists them among the box's environment variables, as `env KANIBAKO_NAME = …` —
the bare variable name, not a dotted key, because those rows report the merged environment rather
than any one key.

**What you must do — one case only: if you set one of these four at another scope.** They are
ordinary keys, so they take part in the one-owner rule of *An environment variable may be declared
at ONE scope only*. A configuration like

```yaml
# a box settings file
box:
  env:
    KANIBAKO_NAME: something-else
```

used to launch, with kanibako's own value written over yours a moment later and nothing said. **It
now refuses the launch and names both keys.** The cure is the one in *An environment variable may be
declared at ONE scope only*: give the variable one owner — delete the `box.env.*` key and write
`system.env.KANIBAKO_NAME` instead, in whichever settings file you like.

**Two things you could not do before, and now can.**

- **Override one by writing the same key.** `system.env.KANIBAKO_AGENT_MARKERS_DIR` in your system
  settings file wins over kanibako's derived value, because it is the same key in a nearer file —
  the ordinary cascade, and nothing refuses.
- **`-e` reaches them.** `kanibako start -e KANIBAKO_NAME=scratch` now wins for that launch. It used
  to lose in silence: the variable was set on the container after the `-e` values were merged in, so
  the flag appeared to be accepted and had no effect.

⚑ **They are overridable because the settings system has one rule and these variables are not an
exception to it — not because overriding them is usually a good idea.** Three of the four are read
back by kanibako itself: `KANIBAKO_AGENT` is what `kanibako stop`, `kanibako code`, and the
credential watcher inspect to learn which agent a running box carries, and
`KANIBAKO_AGENT_MARKERS_DIR` must name the same directory the in-box supervisor is watching.
`KANIBAKO_DIRECTIVE_SEED` must name the file kanibako binds your kickoff to, or the flatten step at
agent start finds nothing. Change one and you are telling kanibako something about the box that has
to be true.

⚑ **On a PERSONA box the value of `KANIBAKO_AGENT` changed spelling.** v1.7.2 stamped the internal
form, `navigator℘claude`; it is the typable `navigator+claude` now — the same node, written the way
you write it everywhere else. Nothing inside kanibako cares (every reader accepts both, so a box
still running under the old version keeps working), and a bare agent such as `claude` is unchanged.
**If your own scripts or directives compare `$KANIBAKO_AGENT` against a literal, check the
separator.** Comparing against the harness alone — `${KANIBAKO_AGENT##*+}` — is the sturdier habit.

### 2.37 An agent's settings file has ONE level: everything sits directly under `self:`

**Read this if you have ever hand-edited an `agents/<agent>/agent.yaml`, or if a box that
started yesterday refuses today naming a `self.…` table.** This is the section that the `env` and
`secret_path` note in *An agent's own environment variables now resolve where an agent-scope key
should* grew into: the same rule, now applied to *every* category, `bindings` included.

**What changed.** `self:` is not a key. It is an alias standing for `agent.<that agent>` — the file
already belongs to one agent, so its root already *is* that agent's node. Anything written under a
second level inside it therefore names the node twice:

```yaml
# agents/claude/agent.yaml — REFUSED
self:
  claude:                       # ← a second `claude:`
    bindings:
      ro:
        ~/ref: [/store/ref]
```

`self: claude: bindings:` reads `agent.claude.claude.bindings`. There is no such key and there
never was one. **Every category is written flat now**, and the nested spelling **refuses the
launch, naming the table it found and the key your spelling reads:**

```yaml
# agents/claude/agent.yaml — the whole shape
self:
  model: opus                   # behavior keys: directly under the root
  env:
    EDITOR: vim
  secret_path:
    ANTHROPIC_AUTH_TOKEN: ~/.config/claude/token
  bindings:
    ro:
      ~/ref: [/store/ref]
  caches:
    ~/.cache/uv: [/store/caches/uv]
  seeded:
    '~': [/store/template]      # quoted: a plain ~ is YAML's null
  common:
    ~/.claude/plugins: [/store/agents/claude/common/plugins]
  synced:
    ~/.config/x: [/store/x]
  masks:
    ~/.ssh: true
```

**What you must do.** Nothing, unless one of these is true:

- **You have a `self: <agent>:` level in an agent settings file.** Delete that level and move what
  was inside it up one — the content itself does not change, only its depth. `bindings:` is the
  one to look for first: it was the last table still written that way, so a file that has not been
  touched since 1.7.2 will have it nested.
- **You have a `self: default:` level**, meaning "for every agent". That tier has **no agent-file
  spelling at all** — the flat tables above belong to *this* agent. Write it in the **system**
  settings file, which is where that tier lives:

  ```yaml
  # the system settings file
  agent:
    default:
      caches:
        ~/.cache/uv: [/store/caches/uv]
  ```

- **You have agent-file *state* nested** — `self: claude: model: opus`. Same cure, one level up
  (`self: model: opus`), and the same refusal if you leave it. This one had a second failure of its
  own: a flat `model:` in the same file silently beat the nested one, so the nested value was not
  overridden, it was ignored.
- **You have a key *beside* `self:`** — `model: opus` at the top of the file instead of under the
  root, say. Nothing but `self:` was read at that level (1.7.2 read it the same way), so the key was
  ignored without a word and never reached a box. It now **refuses, naming the key and the file**.
  Move it under `self:` if it is one of this agent's settings; otherwise delete it. A top-level
  `system:`, `meta:`, `pref:`, or `binding_derivations:` table is still dropped with a warning, and
  an `agent:`, `workset:`, or `box:` table is read — next items.
- **You have an `agent:` table at the top of the file.** 1.7.2 and 1.8.0-rc2 never read it — the
  file's reader took `self:` alone (in 1.7.2 the file was `agents/<agent>/settings.yaml`) — so whatever it held reached no box, without a word. It is
  **read now**, the way the `agent:` table in the system or a working set's settings file is:

  ```yaml
  # agents/claude/agent.yaml
  self:
    model: opus
  agent:
    default:                      # every-agent defaults, above the system file's —
      env:                        # but only while claude runs: this file is read only then
        PAGER: less
    goose:                        # merges, but never used: goose's own file is read when goose runs
      model: x
  ```

  `agent: claude:` in claude's own file sets the same keys `self:` does, and the `agent` verbs
  treat the two spellings as one: `agent list`, `get`, `show`, and `info` display a value under
  either, and `agent set` / `agent reset` change it where it is written (a new value goes under
  `self:`). The `default:` node beats the system file's `agent: default:`, but not a system-file
  `agent: claude:` value: a named agent's key still beats a default. Check such a table before
  you upgrade: a value that did nothing until now takes effect. **One setting under both `self:`
  and `agent: claude:` refuses**, naming both spellings and the file (`agent: Claude:` counts as
  the same node) — keep one. Two different settings of one table merge (`self: env: A` beside
  `agent: claude: env: B`). A value where an agent's table goes (`agent: claude: 5`, or a bare
  `claude:`) refuses, and so does a key that is not a setting of the agent it sits under
  (`agent: goose: bogus: 1`) — the same check `self:` gets. So does a value where the whole
  `agent:` table goes — `agent: 5`, `agent: null`, or a bare `agent:` line, which 1.8.0-rc2
  ignored. Every `agent` verb that reads the file (`show`, `info`, `list`, `get`) refuses it as the launch does; `agent reset <agent> --all` does not refuse, and now
  clears this table as well.
- **You have a `workset:` or `box:` table at the top of the file.** 1.7.2 and 1.8.0-rc2 never read
  it; it is read now, as defaults for the working set and box while this agent runs — the working
  set's and box's own files still win. A value that did nothing until now takes effect (including
  `box: image:`). A value where the table goes (`box:` left empty, `box: null`, `workset: 5`)
  refuses, naming the file and key; a key that is not a setting refuses as in any settings file.
  `agent reset <agent> --all` removes both tables.
- **You have `self: null`, or a value at `self:`.** It was ignored; it now refuses, naming the file,
  as `agent: {claude: null}` does in the system file. Give `self:` a table or delete the line. A
  null CATEGORY under it (`self: {caches: null}`) is not this case: it resets that category for the
  agent, as the same null does in any settings file.
- **You have a value where `env`'s or `secret_path`'s table goes, or a bad entry inside a
  category.** 1.8.0-rc2 dropped `self: {env: 5}` (or a bare `env:` line) without a word, in the
  launch and in the `agent` verbs alike, and its `agent` verbs listed a file whose category
  contents a launch refused (`self: {env: {1BAD: x}}`, a name that is not an environment
  variable). Both **refuse now, naming the entry and the file**, in every `agent` verb that reads
  the file as at a launch, and under `self:` as under `agent: claude:`: write `env` as a table
  of variables (`env: {PAGER: less}`) or delete the line; correct or delete the entry. An arm
  `bindings` does not have (`bindings: {zz: …}`; the arms are `ro` and `rw`) is the same case. One
  refusal names every such entry, so one edit cures them all. One agent spelled twice in the
  `agent:` table (`agent: {Claude: …, claude: …}`) refuses too, naming both spellings, in a refusal
  of its own that comes first. `agent reset <agent> --all` still opens the file.
- **You have `self` as an agent name in a key** — an `agent: self:` table, or
  `agent.self.<key>`. `self` names this file's own top-level table and nothing else. In 1.8.0-rc2
  `system set agent.self.model=x` answered `Set` and created an agent store folder named `self`, and an
  `agent: self:` table in the system settings file started a box without a word. Both **refuse
  now**, naming the key; so does `agent: self:` in an agent's own settings file. Move the settings under
  the agent's real name (`agent: claude:`), or under `self:` in that agent's own file. A leftover
  `agents/self/` folder is not an agent, and `agent list`, `info`, `show`, and `get` now refuse it
  by path: delete it (or empty it with `agent reset self --all`).

If `kanibako agent show`, `info`, `list`, or `get` now refuses your agent's settings file over a
bind entry, in any of its `self:`, `agent:`, `workset:`, or `box:` tables, that entry was already
refusing the launch: re-key a sub-table to its destination, drop the third element, or spell the
source out in full.

**Why refuse a nested level rather than keep accepting it?** Because it was never one spelling —
it was two, and the flat one won without saying so. A file carrying both a nested and a flat table
of one category lost the nested one *wholesale*: entries spelled only under `<agent>:` were not
overridden, they were absent, with no message. A refusal that names the table is the smallest
change that makes that impossible. A key *beside* `self:` is refused for the plainer reason every
other settings file's top level is (*"An undeclared key in a settings file now stops the command,
and the cure is a hand-edit"*): ignored without a word, it looks exactly like a setting that works.

Each refusal prints the fix for what it found, so you do not have to work it out from here.
`kanibako box show --effective` resolves the same settings a launch does, so you can check a file —
and see the refusal, if any — without starting anything.

### 2.38 The `agent` verbs joined the closed keyspace: `set`, `get`, and `reset` refuse what is not a key

**Read this if a script drives `kanibako agent set`/`get`/`reset`, or if you have ever stored a
custom key in an agent's file through the CLI.**

**What changed.** `agent set` used to accept nearly anything — `agent set claude shell=zsh`,
`self.model=opus`, `anything.at.all=x` all returned 0 and stored the text. None of it was a key:
most of it nothing read, some rode into the box's launch snapshot delivered-but-unread, and two
accepted spellings actively broke the file — a `bindings.*` write stored a shape the next launch
refuses, and a scalar `transform_settings` crashed every later `agent` command. The verbs now
answer with the same vocabulary the settings engine uses everywhere else:

- **`agent set <agent> <key>=<value>` refuses an undeclared `<key>` by name**, rc 1, file
  unchanged. The live keys still write: the state keys (`model`, `access`, `endpoint`, …),
  `label`, `run_args`, `env.<VAR>`, `secret_path.<VAR>`, and every plugin-declared key
  (`agent set goose provider=…`). ⚑ `name` was on that list and is not a key at all any more —
  see *An agent's description is a settings key, and the agent file's `name:` is gone*.
- **The bind-shaped categories (`bindings`, `caches`, `seeded`, `common`, `synced`) refuse with
  the retirement message.** Those tables are hand-edited in the file; the message shows the shape
  to write.
- **A table-valued key given a scalar (`transform_settings=oops`) refuses naming the expected
  shape.** Previously it stored, and every later `agent` command — and every launch — crashed on
  the file.
- **`agent get` and `agent reset` speak the same vocabulary as `set`.** Reading an undeclared key
  is an error too, not "(not set)". One deliberate read carve-out: `agent get <agent>
  bindings.ro.<dest>` still answers, because `kanibako system get agent.<agent>.bindings.ro.<dest>`
  serves that same read, and two verbs must not disagree about one file.
- **`agent reset <agent> <table>`** (a whole category, or `transform_settings`) **refuses** —
  `set` cannot create those, so any such table is hand-authored and the hand-edit is the honest
  cure. `agent reset --all <agent>` still clears every setting under `self:` (and, since the
  file's `agent:` table is read, that table too), and remains the recovery for a file the gates refuse over what is under `self:`. A key *beside* `self:` is not a
  setting, so the reset leaves it: move it under `self:` if it is one of this agent's settings,
  otherwise delete the line by hand (see *"An agent's settings file has ONE level: everything
  sits directly under `self:`"*).
- **The launch snapshot's "forward-compat" passthrough is closed.** An undeclared scalar already
  sitting in an agent file used to ride into the box unread; it now refuses the LAUNCH by name,
  and every other `agent` verb that reads the file refuses it too (see *"The `agent` verbs
  refuse an agent file with an undeclared key, as the launch does"*).

Also fixed in the same pass: **a dotted destination reads back whole** — `agent get claude
"bindings.ro.~/.cache/uv"` prints the same entry `kanibako system get
"agent.claude.bindings.ro.~/.cache/uv"` prints, where it used to answer "(not set)"; and the write
route that fractured such a dest across YAML levels is gone (it refuses with the retirement
message instead).

### 2.39 `-e` overrides the key, not the environment

**Read this if you use `kanibako start -e VAR=value`.** For a well-formed flag, what reaches the
box is unchanged. What changed is *how* — and a `-e` item kanibako used to drop in silence now
stops the launch.

**What changed.** `-e VAR=value` used to be written onto the container's environment after your
settings had been resolved — a last layer pasted on top of the finished result. **It is a level of
the settings cascade now**: the value overrides *the key that owns that variable*, for that launch
only, and it is applied while kanibako is deciding the box's variables rather than after.

That is the same move *An agent's own environment variables are settings now, and you can override
them* and *The four `KANIBAKO_*` variables kanibako sets for itself are settings now* made for the
variables plugins and kanibako itself set. Every mechanism that puts a variable in a box now goes
through one channel, and `-e` is the CLI level of it — which is what lets kanibako tell you *which
key* a `-e` is overriding, and refuse a `-e` it cannot honor instead of appearing to accept it.

**Nothing to do in the ordinary case.** `-e EDITOR=vim` on a box with no `env.EDITOR` key anywhere
behaves exactly as before: the variable is injected for that launch as an ephemeral CLI entry,
belonging to no settings file and stored nowhere. `-e` naming a variable a key *does* own — at any
scope, including the `system.env.KANIBAKO_*` stamps of *The four `KANIBAKO_*` variables kanibako
sets for itself are settings now* — replaces that key's value for the launch and leaves the file
alone.

**The break: a malformed `-e` item now stops the launch instead of being ignored.**

| you type | before | now |
|---|---|---|
| `-e JUST_A_NAME` | silently ignored | refused, naming the item, before the box is touched |
| `-e =value` | set a variable whose name was the empty string | refused, naming the item |
| `-e 2FA=x`, `-e A-B=x`, `-e A.B=x` | passed straight to the container runtime | refused, naming the item |

**What you must do:** if a script or shell alias carries a `-e` item kanibako was quietly dropping,
it will now fail the launch until the item is fixed. Each message names the offending item and the
cure. A variable name is a letter or underscore followed by letters, digits, or underscores —
the same shape an `<scope>.env.<VAR>` key is held to; `-e` takes a *variable*, never a dotted key.
An empty value is still legal and still means "set it to nothing": `-e QUIET=`.

⚑ **`-e` is per-launch and writes nothing.** It never touches a settings file, and `kanibako box
show --effective` — which reports stored configuration — does not show it. To make a value stick,
write the key.

---

### 2.40 Realized variables are settings entries, and setting one by hand now refuses

**Read this if any settings file of yours sets `GOOSE_MODE`, `GOOSE_MODEL`, `GOOSE_PROVIDER`,
`OPENAI_HOST`, or `ANTHROPIC_BASE_URL` as an `env` key.** Nothing kanibako ships sets any of them
that way, so a default install is unaffected — but if you set one by hand, your box will now refuse
to launch until you move the value.

**What a *realized* variable is.** Some environment variables are not values you store — they are
values kanibako **computes** from settings you already have. goose does not take a model on the
command line, so `agent.<agent>.model` is delivered to it *as* `GOOSE_MODEL`; goose's permission
mode is `GOOSE_MODE`, computed from the `access` key with `-S` / `-A` folded in; claude's
`endpoint` is delivered as `ANTHROPIC_BASE_URL`. The variable is a *rendering* of the key, the way
`--model opus` on claude's command line is.

| variable | agent | derived from | set when |
|---|---|---|---|
| `GOOSE_MODE` | goose | `access` (+ `-S` / `-A`) | **always** — every goose launch |
| `GOOSE_MODEL` | goose | `model` | when `model` resolves to a value, `""` included |
| `GOOSE_PROVIDER` | goose | `provider` | when `provider` resolves to a value |
| `OPENAI_HOST` | goose | `endpoint` | when `endpoint` resolves to a value |
| `ANTHROPIC_BASE_URL` | claude | `endpoint` | when `endpoint` resolves to a value |

codex realizes none, and neither does a plain-shell (`kanibako shell`) box.

**What changed.** These five used to be written onto the container's environment *after* your
settings had been resolved — the last layer, above every file. They are **ordinary agent-scope
settings entries now**, decided in the same pass as every other variable. Three consequences, and
all three are the point:

- `kanibako box show --effective` and the launch read the same channel, so a variable can no longer
  reach a box without having gone through it.
- `-e VAR=value` overrides a realized variable for one launch exactly as it overrides any key —
  which it could only do by careful ordering before, and now does by construction.
- **A key naming a realized variable refuses the launch** instead of being silently overwritten a
  moment later, which is the break below.

**The break: `<scope>.env.<VAR>` naming one of the five now stops the launch.**

Before, such a key was accepted, then discarded — the realization was written over it on the way
out, and nothing said so. Now the launch stops with a message naming **both** the key you wrote and
the key that drives the variable.

| what you have | what happens now | the cure |
|---|---|---|
| `agent.goose.env.GOOSE_MODE: auto` (or at any other scope) | refuses on **every** goose launch | remove the `env` entry, then set `access` (`kanibako agent set goose access=full`) or pass `-S` / `-A` per launch |
| `agent.goose.env.GOOSE_MODEL: …` | refuses **whenever `model` resolves to a value**, `""` included | remove the `env` entry, then set `model` — `kanibako agent set goose model=…`, or `-M` per launch |
| `agent.goose.env.GOOSE_PROVIDER: …` | refuses whenever `provider` resolves | remove the `env` entry, then set `provider` |
| `agent.goose.env.OPENAI_HOST: …` / `agent.claude.env.ANTHROPIC_BASE_URL: …` | refuses whenever `endpoint` resolves | remove the `env` entry, then set `endpoint` (or use a persona, which supplies it) |

⚑ **`GOOSE_MODE` is the total one.** The other four are conditional on an *unrelated* key, which is
worth knowing before it surprises you: the same settings file launches or refuses depending on
whether `model` / `provider` / `endpoint` resolves to a value. If you set both `model` and
`env.GOOSE_MODEL`, the file that worked yesterday refuses today — that is the point, because
yesterday one of the two was being thrown away.

⚑ **There is no `env` or `secret_path` spelling for a realized variable at any scope.**
`box.env.GOOSE_MODE`, `system.env.GOOSE_MODEL`, and `box.secret_path.GOOSE_MODEL` each get the
message above, naming the key you wrote and the key that drives the variable, whenever the driving
key resolves to a value, `""` included. Drive the variable through its key.

⚑ **For one launch and no file change, `-e` still works** — `kanibako start -e GOOSE_MODE=chat`
overrides the realized value for that run, writing nothing. It is not a way around the refusal
above, though: a *declared* twin is refused before the flag is applied.

⚑ **`kanibako box show --effective` does not list realized variables.** It reports stored
configuration, and a realization depends on the flags of a launch that has not happened —
displaying one would report a permission tier your next `-S` may not use. Read the driving keys
(`access`, `model`, `provider`, `endpoint`) there instead.

### 2.41 `create --standalone` no longer registers the box; `--register` opts in

**Read this if a script of yours creates a standalone box and then addresses it by NAME.**
`kanibako create --standalone` used to write a `registry.standalone` entry as part of the
create. It no longer does. The new **`--register`** flag asks for the entry, keyed by the
box's own `<kuid>_<directory>` name; `--name` cannot set that name (see *A standalone box is
named by its directory; `--name` is refused*).

**Why.** A standalone box keeps its whole identity inside its own directory — that is what
makes it drop-in portable. The registry entry buys exactly one thing: addressing the box by
name *from some other directory*. Registering by default assigned a global name to a box
whose whole point is to move freely, so the entry is now something you ask for.

| what you ran on v1.7.2 | what you get on v1.8.0 | the cure |
|---|---|---|
| `kanibako create --standalone ~/proj` | box created, **no registry entry** | add `--register`, or `kanibako box register ~/proj` afterwards |
| `kanibako create --standalone --name sabox ~/proj` | **refused**: the box is named `<kuid>_proj` after its directory | drop `--name`; rename the directory to rename the box |
| `kanibako create --standalone --register ~/proj` | box created **and** registered as `<kuid>_proj` | address it by that name |

```bash
# Register at create (the v1.7.2 behavior, now explicit):
kanibako create --standalone --register ~/myproj

# Or create independent and opt in later — index-only, nothing is re-seeded:
kanibako create --standalone ~/myproj
kanibako box register ~/myproj
```

**Nothing about the box itself changed** — same directory layout, same identity, same
`workset.kuid`. Only the global index entry is withheld. Working *inside* the box needs no
entry at any time: `kanibako start` from the box's own directory (or any subdirectory)
resolves it from its in-tree marker, exactly as before.

⚑ **What actually breaks is a bare NAME used from elsewhere.** `kanibako start <name>`,
`kanibako box info <name>`, and `--box <name>` are the registry's only readers, and with no
entry they report the token as unresolvable rather than finding the box.

⚑ **A command that finds the box no longer registers it.** Drop-in detection ("Drop-in detection &
import (NEW behavior)" in the 1.6.0 runbook below) used to index a standalone box the first time
kanibako resolved one from its own tree. It no longer does: the box stays unregistered, reached by
its path or from inside its tree, until you run `kanibako box register <path>` (or created it with
`--register`). Moving it keeps it unregistered, and `box rm <path>` has nothing to remove —
`box rm <path> --purge` deletes it. A standalone copy made by `box duplicate` is a new box:
unregistered, even when the source is registered, unless you pass `--register`. A standalone
box absorbed by `workset connect --force` stops being standalone — see *`workset connect
--force` removes a standalone box's marker*. Named worksets are still imported when found.

⚑ **`--register` is standalone-only.** A default-mode box's registration is its workset
membership, which is not optional; the flag is accepted and does nothing there.

---

### 2.42 `COLORTERM` passes your host's value through, and is absent when your host sets none

**Read this if a box lost 24-bit color, if you turned truecolor OFF, or if you set `COLORTERM`
yourself.**

**What changed.** Two things, and the second is the one that can surprise you.

v1.7.2 wrote `COLORTERM=truecolor` into `<data>/env` the first time it ran, and that file was the
value's only delivery path — the file *The `env` family: the `env` FILES are gone and `env.<VAR>` is
refused* says is no longer read. v1.8.0 writes the value nowhere at all: **`COLORTERM` is declared
as a default at `box` scope**, in kanibako's own defaults file, and it simply resolves. No settings
file mentions it, and no first run creates it.

**And the declared value is `{$COLORTERM}` — your host's — not the literal `truecolor`.** A box gets
whatever your terminal advertises, and **if your host sets no `COLORTERM`, the box gets none
either.** Not an empty one: the variable is absent, because programs disagree about what an empty
`COLORTERM` means and some read the bare presence of the name as the claim.

**Why.** `COLORTERM` is not a standard variable. It is a convention whose modern meaning is *this
display does 24-bit color* — a claim only your terminal can make, and kanibako was making it on
your host's behalf while inheriting `TERM` faithfully right beside it. **This is the box matching
the host, not losing a feature:** the same program, run outside a box on the same terminal, gets no
`COLORTERM` either.

**If a box lost truecolor, your host is not advertising it.** Two cures, answering different
questions:

| what you run | what it does |
|---|---|
| `COLORTERM=truecolor kanibako start <box>` | one launch, set in your host's shell — the value passes straight through |
| `kanibako box set <box> box.env.COLORTERM=truecolor` | permanent, for that box, whatever the host says |

**A value you already stored still wins**, and it is the same mechanism as the second row.
`box.env.COLORTERM` written in any settings file is the *same key* kanibako declares, so it is the
ordinary cascade and the nearer file wins — no refusal, nothing to change:

```yaml
# this box's settings file — wins over the declared default
box:
  env:
    COLORTERM: 256color
```

**⚑ This closes a gap *The `env` family: the `env` FILES are gone and `env.<VAR>` is refused* leaves
open.** The old write only ever fired on a genuinely fresh host, so upgrading from v1.7.2 never
produced the replacement key — you would have lost the variable entirely unless you migrated that
`env`-file line by hand. A declared default applies to every box on every install, new or upgraded,
so **the `COLORTERM` line is now the one entry in a legacy `env` file that needs no cure at all.**
Delete the file (see *The `env` family: the `env` FILES are gone and `env.<VAR>` is refused*); the
value comes from your host now.

**⚑ A `COLORTERM` key at any OTHER scope now refuses the launch.** Because kanibako's declaration
sits at box scope, `system.env.COLORTERM`, `workset.env.COLORTERM`, and
`agent.<node>.env.COLORTERM` are each a *second* scope naming one variable, which is the contested
slot *An environment variable may be declared at ONE scope only* refuses — and the message names
kanibako's key alongside yours. **The cure is to re-spell it at box scope:**

```bash
kanibako system reset system.env.COLORTERM
kanibako box set <box> box.env.COLORTERM=<your value>
```

**⚑ To keep `COLORTERM` out of a box whatever the host says, there is no line to delete.** Under
v1.7.2 you removed the `COLORTERM` line from `<data>/env`; a declared default has no line, so it
takes an explicit override. Three spellings, and they do different things:

| what you run | what the box gets |
|---|---|
| `kanibako box set <box> --null box.env.COLORTERM` | **`COLORTERM` is not set at all** — the variable is absent from the box's environment, even on a host that sets it |
| `kanibako box set <box> box.env.COLORTERM=` | **`COLORTERM` is set and EMPTY** (`COLORTERM=`) — present, so a program that only tests whether the variable exists still sees it |
| `kanibako box set <box> box.env.COLORTERM=256color` | that value, verbatim |

The `--null` row is the one you want, and it is the exact equivalent of deleting the old file line.
The empty row is listed because it is spellable, not because it is useful: it is the third state the
declared default itself now avoids, and most — not all — terminal-capability checks read the
*value*.

**Where it lives.** The declaration is one line in kanibako's packaged `core-defaults.yaml`, under
its `env:` section. That file ships inside the package and an upgrade replaces it, so it is not a
configuration surface: the settings keys above are how you override the value, which is the point of
a default rather than a written one.

---

### 2.43 A workset root no longer carries an identity table; an un-migrated root refuses

**Read this if you have a NAMED workset** — one you made with `kanibako workset create`. Every
workset root written by v1.6.0 or v1.7.x needs a one-time hand edit before it will resolve on
v1.8.0. Primary-mode and standalone boxes are unaffected: neither has this table.

**What changed.** A workset has always been *identified* by the global registry: `workset create`
writes a `name → root` entry into the `worksets:` section of `~/.local/share/kanibako/global/registry.yaml`,
and that entry is what `kanibako workset list` reads and what resolves a bare workset name. v1.6.0
and v1.7.x *also* wrote a copy of the name — plus a `created` stamp and a `projects` list — into the
workset root's own `settings.yaml`, nested as `workset.meta`. v1.8.0 keeps the registry entry and
drops the copy. A workset root now holds exactly two kinds of file: `registry.yaml` with its box
MEMBERSHIP, as flat `name: path` rows under `boxes:`, and `workset.yaml` with SETTINGS ONLY —
sparse, optional, and absent entirely on a workset created from scratch.

`created` is **gone**, not relocated. Nothing records when a workset was made.

**What you must do.** In each workset root, fold the old `projects` list into `registry.yaml`'s
`boxes:` section and delete the identity table from `workset.yaml` — the file v1.7.x called
`settings.yaml`, so do the rename in *Each settings file is now named for its tier: `box.yaml`,
`workset.yaml`, `agent.yaml`* first or this refusal never fires. Most rows are already in `boxes:` —
kanibako has written one there for every box it created since v1.6.0 — so in practice this is
usually a delete and a check.

```yaml
# v1.7.x — <workset root>/settings.yaml
workset:
  meta:
    name: research
    created: 2026-03-11T09:22:41+00:00
    projects:
      - name: notes
        source_path: /home/you/worksets/research/workspaces/notes
  bindings:
    rw:
      ~/data: /host/data
```

```yaml
# v1.8.0 — <workset root>/registry.yaml: MEMBERSHIP, flat, one row per box
boxes:
  notes: /home/you/worksets/research/workspaces/notes
```

```yaml
# v1.8.0 — <workset root>/workset.yaml, with the identity gone
workset:
  bindings:
    rw:
      ~/data: /host/data
```

The workset is still called `research`, because the global registry still says so. You do not write
its name anywhere, and there is nowhere left to write it.

⚑ **Nothing else moves.** The top-level `workset:` table in `workset.yaml` stays exactly where it
is — it is still where this workset's own settings live (`workset.bindings`, `workset.workspaces`,
`workset.channelroot`, `workset.auth`, …). Delete only the `meta:` table from inside it. **If that
leaves the file empty, you may delete the file.** Any `boxes:` row already in `registry.yaml` is
already correct: leave it. Where a name appears in both the old list and `boxes:`, the `boxes:`
value is the path the box actually ran on — keep that one. Nothing else on disk changes: no
directory moves, no global registry entry changes, no box is re-seeded.

**What you see if you don't.** kanibako refuses by name on any command that has to resolve the
workset — `start`, `box info`, `workset` verbs, and any command run from inside the workset tree
(verbatim; `<path>` is the workset root's `workset.yaml`, `<registry>` its `registry.yaml`):

```
'workset.meta' is a RETIRED location for a named workset's identity table and is still the shape of <path>.
THE RULE: a workset has NO identity table on disk under its root. Its name lives in ONE place — the `worksets:` section of the global registry, which maps that name to this directory and is what `kanibako workset list` reads. This file carries SETTINGS ONLY, is sparse, and may be absent entirely; MEMBERSHIP lives in <registry> as flat `boxes:` entries, `name: path`. kanibako 1.6.0 and 1.7.x kept the name, a `created` stamp and a `projects` list here, so every workset root those releases created carries them. Refusing rather than running: 1.8.0 reads this file as ordinary settings, so it would drop the table as an unsettable `meta` namespace and ignore the `projects` list — your connected boxes would stop resolving with nothing printed to say why.
  Fix, BY HAND:

    1. Each entry of the `projects` LIST becomes one flat entry of the `boxes:` section in <registry>, keyed by its `name`, with its `source_path` as the value. An entry already there is already correct — leave it:

         boxes:
           <project name>: <its source_path>

    2. Delete the `workset.meta` table from <path> — name, created stamp and projects together. NOTHING replaces it: `workset create` already registered this workset under its name in the global registry, and `created` is not recorded anywhere in 1.8.0.

  Everything else in <path> stays put: the top-level `workset:` table is still where this workset's own SETTINGS live (`workset.bindings`, `workset.workspaces`, `workset.auth`, …), so delete only the `meta:` table from inside it. If nothing is left, delete the file outright — a workset root no longer needs one. kanibako 1.8.0 ships no automatic migration for this — see MIGRATION.md § "A workset root no longer carries an identity table; an un-migrated root refuses".
```

A root that spelled the table `meta.workset` instead gets the same refusal naming that spelling; the
cure is identical.

⚑ **A root with no identity table anywhere is not an error.** A settings file with no such table —
an ordinary box's `box.yaml`, or a cascade-only file at some directory in the walk — is simply
not carrying one, exactly as a freshly created v1.8.0 workset root is not, and neither is a plain
directory. Only a table still sitting in a `workset.yaml` refuses.

**If you ran a v1.8.0 development build.** One unreleased dev build put the identity table into the
workset root's `registry.yaml` instead, beside a `projects:` map that repeated every member path a
second time. Neither belongs there, and both refuse — the two path copies drift apart, and a
disconnect that dropped one while orphaning the other locked that workspace out of its own workset
under any name. No released version ever wrote this shape, so skip this unless you built from a
`main` checkout between 2026-08-21 and 2026-08-22:

```
'workset:' and 'projects:' sections are RETIRED from a workset registry and still the shape of <registry>.
THE RULE: this file records MEMBERSHIP and nothing else — one flat `boxes:` entry per member, `name: path`, the path written EXACTLY ONCE. A workset's IDENTITY is not on disk under its root at all: it is the entry in the GLOBAL registry's `worksets:` section mapping the workset's name to this directory, which is what `kanibako workset list` reads. An unreleased 1.8.0 development build wrote an identity table into this file, and every member path a second time under `projects:`. Refusing rather than running: the two path copies drift — a disconnect dropped the `projects:` row and orphaned the `boxes:` one, which then refused to let that workspace be registered again under any name.
  Fix, BY HAND:

    1. Each `projects:` entry becomes a flat `boxes:` entry under the SAME name, with its `source_path` as the value. Where a name is in BOTH, keep the `boxes:` value — that is the path the box actually ran with. Then delete `projects:` outright:

         boxes:
           <box name>: <the path>

    2. Delete the `workset:` table. NOTHING replaces it — this workset is already named by the global registry, and no file under its root records a name, a created stamp or anything else about the workset itself.

  Leave the rest of this file as it is. kanibako 1.8.0 ships no automatic migration for this — see MIGRATION.md § "A workset root no longer carries an identity table; an un-migrated root refuses".
```

---

### 2.44 Helper boxes: the entrypoint script moved out of `playbook/`

A spawned helper's directory layout used to carry a `playbook/scripts/` directory holding
`helper-init.sh`, the entrypoint wrapper. `playbook` was the pre-canon name for what is now the
canon **handbook**, and the wrapper level carried nothing else, so both halves are gone:

| before | now |
|---|---|
| `~/helpers/<n>/playbook/scripts/helper-init.sh` (inside a helper) | `~/helpers/<n>/scripts/helper-init.sh` |
| `~/playbook/scripts/helper-init.sh` (a PARENT's own override copy) | `~/canon/notebook/scripts/helper-init.sh` |

**If you never customized `helper-init.sh`, there is nothing to do** — kanibako copies its bundled
default into the new location at spawn.

**If you did**, move your copy to `~/canon/notebook/scripts/helper-init.sh`. That is the canon's
own address for a reusable script, and it is agent-writable, so a box can put one there itself.
A copy left at the old path is read by nothing and reported by nothing — helpers will silently
spawn with the stock wrapper instead of yours.

⚑ **A helper root gets a flat `scripts/`, not `canon/notebook/scripts/`.** A helper home is not a
box: it has no canon binds and no canon skeleton, and giving it a `canon/` directory would make
the launch materialize one. The parent is a real box, which is why only the parent side is
canon-addressed.

---

### 2.45 Each settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`

**Read this if you have ever written a settings file**, which is very nearly everyone. This is the
largest hand-migration in v1.8.0 by file count — it touches every box, every workset, and every
agent you have, on every machine.

**What changed.** All four levels of the settings cascade used to be stored in a file called
`settings.yaml`; which tier a given file belonged to was something you worked out from where it
sat. Each per-tier file is now named for its own tier:

| tier | v1.7.2 | v1.8.0 |
|---|---|---|
| box, primary mode | `<data>/primary_workset/boxes/<box>/settings.yaml` | `box.yaml` |
| box, in a named workset | `<workset root>/boxes/<box>/settings.yaml` | `box.yaml` |
| box, standalone project | `<project root>/box_data/settings.yaml` | `box.yaml` |
| workset, primary mode | `<data>/primary_workset/settings.yaml` | `workset.yaml` |
| workset, named | `<workset root>/settings.yaml` | `workset.yaml` |
| **standalone project root** | `<project root>/settings.yaml` | `workset.yaml` |
| agent | `<data>/agents/<agent>/settings.yaml` | `agent.yaml` |
| **system** | `<data>/global/settings.yaml` | **unchanged** |

🛑 **The system tier keeps `settings.yaml`, and renaming it breaks your install.** It is the only
file of its kind, so nothing about it was ambiguous and nothing about it changed. Four filenames
are now in play, not three.

⚑ **The standalone row is the one people misread.** A standalone project's *root* file is the
**workset** tier, not the box tier — its box file is the one under `box_data/`. The two were
indistinguishable while both were called `settings.yaml`, and telling them apart is most of the
reason for this change.

**What you must do.** Rename each file. Nothing inside them changes — same keys, same shape, same
values — so this is `mv` and nothing else:

```bash
# Boxes and worksets under the default primary-mode layout.
data=~/.local/share/kanibako          # or wherever config.data points
for f in "$data"/primary_workset/boxes/*/settings.yaml; do mv "$f" "${f%/*}/box.yaml"; done
mv "$data"/primary_workset/settings.yaml "$data"/primary_workset/workset.yaml

# Agents.
for f in "$data"/agents/*/settings.yaml; do mv "$f" "${f%/*}/agent.yaml"; done

# Each NAMED workset root (repeat per root; `kanibako workset list` prints them).
mv <workset root>/settings.yaml           <workset root>/workset.yaml
for f in <workset root>/boxes/*/settings.yaml; do mv "$f" "${f%/*}/box.yaml"; done

# Each STANDALONE project (repeat per project).
mv <project root>/settings.yaml           <project root>/workset.yaml
mv <project root>/box_data/settings.yaml  <project root>/box_data/box.yaml
```

Not every file exists — a settings file is written only once something is stored at that scope, so
plenty of boxes and worksets have none. Any `mv` that reports a missing source is a scope you never
configured, and there is nothing to carry.

⚑ **If you repointed `workset.boxes` or moved a workset root**, the paths above are not where your
files are. This lists every candidate under a store, and deliberately skips `global/`, which must
keep its name:

```bash
find "$data" <workset root> <project root> -name settings.yaml -not -path '*/global/*'
```

**What you see if you don't.** Nothing. v1.8.0 is a clean break with no compatibility read: a file
left under the old name is not read, not reported, and not mentioned at launch. The box starts on
defaults, exactly as though you had never configured it. **The failure looks like kanibako losing
your configuration**, so if a box comes up without its binds, its `env`, or its agent, check for a
file still called `settings.yaml` before anything else.

⚑ **A named workset root needs the edit in *A workset root no longer carries an identity table; an
un-migrated root refuses* as well, and the order matters.** That refusal — the retired
`workset.meta` identity table — is raised by the code that *reads* the workset file, which is now
`workset.yaml`. A root still holding both the old table and the old filename is silently ignored
rather than refused, so **rename first**: the rename is what surfaces the refusal that tells you the
rest.

⚑ **Why this was worth a break.** The filenames now carry what prose used to. Both the spec and the
code had passages whose only job was to say which `settings.yaml` was meant; those are shorter or
gone. It also flushed out a class of our own tests that passed only because two tiers happened to
spell their filename the same way.

### 2.46 Five more bare agent keys are recognized, so five more names stop reading as a box

**Read this if you have a box named `template`, `canon`, `run_args`, `transform`, or
`transform_settings`.**

The any-agent defaults are set by their bare names: `kanibako system set model=opus` sets
`agent.default.model`. Six of them worked — `model`, `access`, `endpoint`, `bootstrap`,
`allow_helpers`, `continue_mode` — and the rest of the declared set did not, though the settings
spec declares them all alike. `agent.default.template` answered a refusal telling you to *"set the
any-agent default with the bare key"*, and `template` then answered `unknown config key`; `run_args`
and `transform` had no working spelling at all. All of them are recognized now.

**What that costs you.** `kanibako box get <token>` reads a lone token as a *key* when it is one
and as a *box name* otherwise, so five names moved from the second reading to the first — exactly as
`model` and `access` already had. If you have a box called `template`, `kanibako box get
template` now reports the agent key instead of that box's settings.

**The cure is the two-word form, which has always worked and is never ambiguous:**

```
kanibako box get template <key>             # the box named "template"
kanibako box set template box.image=…       # …and setting one of its keys
```

`kanibako box show`, `kanibako start template`, and every other verb that takes a box name are
unaffected — the collision exists only where a single positional could be either thing.

**`transform_settings` is recognized but still not settable**, because its value is a table rather
than a scalar. It is refused by name now, saying so and pointing at the settings file, instead of
being denied as a key that does not exist. Edit it in `<data>/global/settings.yaml` under
`agent: default: transform_settings:`, or in an agent's own `agent.yaml` under `self:`.

### 2.47 An undeclared key in a settings file now stops the command, and the cure is a hand-edit

**Read this if you have ever hand-edited a settings file, or are carrying one forward from an
earlier kanibako.**

**What changed.** A key kanibako does not declare used to resolve. A `box.yaml` carrying

```yaml
box:
  zippity: wibble
```

parsed, merged, and came out of the cascade as `wibble` — and then nothing read it. No error, no
warning, and nothing in `box show` that marked the line as dead. The settings keyspace is closed:
*setting* an undeclared key was already an error that named the key, and so was *reading* one at
`system get`. *Resolving* one was the third case, and it is one now too. (`box get` and `workset
get` were the hole left in the reading case; *`box get` and `workset
get` refuse a name that is not a key, and `show` marks the entry* closes it, and gives `box
show` the marked line this paragraph says it lacked.)

**The top level of the file counts too** — in a box's settings file, a workset's, the system
settings file, and the site base file. An entry at the top level that names none of the keyspace's
namespaces (`config`, `system`, `agent`, `workset`, `box`, `meta`, `pref`) is an undeclared key
like `box.zippity`, and it gets the same refusal:

```yaml
template: my-template   # refused: 'template' is not a declared namespace
box.env.X: "1"          # refused: a dotted name is never split into tables
box:
  env.X: "1"            # refused for the same reason, inside a table too
  env:
    X: "1"              # this is how to write it
```

`meta:` and `binding_derivations:` are still dropped with a warning, not refused. v1.8.0-rc2 let
the other top-level entries through unchecked, and a dotted name like `env.X` or `zzz.q` inside
`box:`, `workset:`, `system:`, `agent: claude:`, or `box: auth:` too: the box started and the entry
was ignored.

**A `null` at a bare `bindings:` is refused too.** A bindings reset sits at the arm, and `bindings`
alone names no key. v1.8.0-rc2 took `bindings: null` under `box:`, `workset:`, `system:`, or
`agent: <agent>:` as a silent reset of both arms; it is now refused, naming `box.bindings` (or `workset.bindings`, `system.bindings`, `agent.<agent>.bindings`). To
clear both arms, reset each one:

```yaml
box:
  bindings:
    ro: null
    rw: null
```

**A table where a single value belongs is refused under an agent node too.** In the system settings
file, the site base file, a workset's or box's `pref.agent:` table, and an agent's own
`agents/<agent>/agent.yaml`, `agent: {claude: {model: {x: 1}}}` was silently dropped while the same
shape under an agent file's `self:` was refused. It is now refused, naming each key
(`agent.claude.model`) and the file; this covers every node, `default` included. Category tables (`env:`, `bindings:`, and the rest) and `transform_settings` are tables by
design and still resolve.

**A `config:` table is refused too, with a message of its own.** The `config.*` keys are the
bootstrap paths and live only in the config file — `~/.config/kanibako.cfg` by default (site-wide,
`/etc/kanibako/base.cfg`); a settings file cannot move the store. The message names the file, each
entry, and that entry's cure:

- a declared key — `config.data`, `config.registry`, `config.journal`, and the rest of spec §1's
  set — moves under `config:` in that config file, at the path the message prints. There it
  relocates that path for every box, not only the one whose file carried it, so move it only if
  that is what you meant;
- anything else — `config.zzz`, a nested `config: {box: {image: …}}`, a `config:` holding a value
  that is not a table — is not a key anywhere, and the config file would refuse it too: delete it.
  An empty `config:` means nothing in either file: delete it.

`box show`, `workset show`, and `system show` list such lines under a `(config.* — …)` heading of
their own, with the same cures.

**Which commands.** The ones that build the resolved snapshot. They all build the same one, so they
all stop at the same place. Measured on the shipped code: `kanibako` / `start`, `shell`, `box info`,
`box show --effective`, `system show --effective`, `rig list`. `workset share list --effective` and
`workset show --effective` stop too. They resolve every settings file a box in the working set reads
except the box's own and the agent file, and run the `config:` check above as well. For an entry in
the working set's own file, their message names that file, says *this working set*, and points at
`workset reset` and the two `workset` listings instead of the `box` verbs. For an entry in the base
or system settings file, only `workset share list --effective` gives that message; `workset show
--effective` stops earlier, with the message a box gives (*this box*, `box reset`).

⚑ **A key kanibako RETIRED stops you here too, but with its own message.** Before printing the
generic text below, the refusal asks whether the file carries a spelling it has a cure for;
*Settings keys renamed or retired* lists the ones it does, and each carries its own reason and a
command you can paste. The generic message is the answer for a key nothing more specific is known
about.

**And which do not, which is worth knowing when a command stays quiet.** `box show` WITHOUT
`--effective` prints the stored file and never resolves, so it never carries THIS message — it
marks the line instead (see *`box get` and `workset get` refuse a name that is not a key, and `show`
marks the entry*); `box diagnose` does not resolve settings. `setup`, `system diagnose`, and
`rig diagnose` DO resolve, and each prints this message in full: `setup` stops at Step 3 and exits
1, the two diagnostics report it on one check row and carry on (see *`kanibako setup` stops at a
settings error instead of finishing, and the diagnostics name it*). Here is the message, as
`kanibako box show --effective` prints it:

```
Error: the settings resolved for this box carry 2 entries that are not settings keys (spec §0 — the keyspace is CLOSED):
  - box.zippity: 'zippity' is not a declared box key (declared: canon, enable_vault, image, images_store, share_images, shell, plus the §2a categories)
  - workset.frob: 'frob' is not a declared workset key (declared: boxes, canon, channelroot, kuid, logs, registry, skip_kuid_check, template, vault_ro, vault_rw, workspaces, plus the §2a categories)
kanibako will not resolve settings that carry them: an undeclared key has no meaning to give the box, and passing it through would be the very 'anything goes' behavior the closed keyspace replaces.
  Fix: remove them BY HAND, each from the file listed with it:
    - /home/you/.local/share/kanibako/worksets/demo/boxes/scratch/box.yaml: box.zippity
    - /home/you/.local/share/kanibako/worksets/demo/workset.yaml: workset.frob
  'kanibako box reset <key>' cannot remove what is not a key, and 'kanibako box show --effective' resolves through this same seam, so it refuses too.
```

It names **every** offending entry, not the first one — the cure is an edit, and a message that
revealed one line per attempt would turn one edit into several launches.

**What you need to do.** Open the file and delete the line. There is no one-key CLI cure, and the
message says so rather than letting you find out: `box reset <key>` cannot remove what is not a
key, and `box show --effective` resolves through the same seam, so it refuses as well.
`box reset --all --force` does remove an entry in the `box:` table of the box's own settings file,
and `workset reset <workset> --all --force` one in the `workset:` table of the working set's — but
each removes every other setting in that table with it, and every `pref.*` request in the same file,
the agent choice `pref.system.agent` included. `--all` removes an undeclared entry under that
file's `pref:` table the same way. The message names, beside each entry, the settings file that
carries it — a box's settings file, a workset's, an agent's, the system's
`<data>/global/settings.yaml` (see *Each settings file is now named for its tier: `box.yaml`,
`workset.yaml`, `agent.yaml`*), or the machine-wide `/etc/kanibako/settings_base.yaml` — so every
path it prints is a file you can open and a line you will find there. An entry no settings file
carries came from elsewhere (the command line, the persona store, or an agent plugin's or kanibako's
own defaults), and the message says so instead of naming a file. An entry that a more specific
file's table hides from the merge — `system: {bindings: 5}` in the base file below a system file
that sets `bindings: {ro: …}` — is refused too, and its message names that one file.

**Two things this deliberately does not refuse.**

- **An agent whose plugin is not installed on this machine — the table AND the keys under it.**
  `agent: goose: …` in a file on a claude-only install still resolves, and so does `agent: goose:
  provider: …` — and so does the request spelling of either, `pref: agent: goose: …`, which is
  judged by exactly the same rule as its target. The two go together: an agent's keys are declared by its own plugin, so where the
  plugin is absent there is no list to check a key against — and checking it anyway rejected
  `provider`, a real goose key, for being missing from a list that could not contain it. A config
  you share between machines would refuse on the machine that lacks the plugin, naming a cause that
  was not the reason.
  What is conceded is bounded by what could *be* an agent, not by what you have installed. A §2a
  category token can never name one — kanibako declares that list itself — so `agent: common: …`,
  `agent: env: …`, `agent: seeded: …`, and the rest of the undiscriminated relics in *Housekeeping:
  renames you almost certainly don't carry* refuse on every machine — wherever the `agent:` table
  holding one is read at all, which is not every settings file; *Housekeeping: renames you almost
  certainly don't carry* says which. So does `agent: default: …`: the all-agents tier is kanibako's
  own, not a plugin's. The cost that remains is stated rather than hidden, and it is irreducible:
  **there is no list of every agent that will ever exist**, so a name kanibako has never heard of is
  indistinguishable from a harness you have not installed. `agent: goose: zippity: …` resolves on a
  claude-only install, and so does a typo'd `agent: clade: zippity: …`. Install goose and `zippity`
  refuses like any other undeclared key.
- **Data that lives inside a declared key** — a bind destination, a `caches`/`seeded`/`synced`
  destination, a `masks` entry. Those are values addressed inside a key you already declared, not
  key paths of their own, and they are not judged as key paths. Your own paths and filenames stay
  yours.

**Scope.** *The `agent` verbs joined the closed keyspace: `set`, `get`, and `reset` refuse what is
not a key* closed this same passthrough for the per-agent `agent.yaml` file. This is the same rule
applied to every settings file and to the whole resolved snapshot.

This now also covers a key the merge hides. An undeclared entry in a workset or box settings file is
refused even when another file's table covers it, and the message names the file to edit by hand.
Plain `workset share list` refuses such a file too.

A reference counts too. A reference to a name that is not a key now stops the command, naming the
reference and the entry that holds it, such as `{meta.agent.home}/x` as a bind destination or a typo
such as `{box.nope}`. Before, it resolved as empty, so the entry was dropped or the path lost that
piece. A reference to a declared key that has no value is unchanged. The cure is a hand-edit: point
the reference at a declared key. An old `@` spelling is covered in *References are braced:
`{a.b.c}` names a key and `{$NAME}` a variable*.

### 2.48 `box get` and `workset get` refuse a name that is not a key, and `show` marks the entry

**Read this if a script calls `kanibako box get` or `kanibako workset get`, or if you have a
settings file you hand-edited and never checked.**

**What changed — the break.** Both verbs used to answer `(not set)` at **rc 0** for any name at
all. `kanibako box get scratch zippity` said the same thing about a typo, a key retired in 1.8.0
and a real key you had simply not set. They now **refuse an undeclared name, rc 1**, printing the
key and the reason:

```
$ kanibako box get scratch box.zippity
Error: 'box.zippity' cannot be read: 'zippity' is not a declared box key (declared: canon,
enable_vault, image, images_store, share_images, shell, plus the §2a categories). If your settings
file carries this entry, 'kanibako box show <box>' lists it as undeclared; removing it means
editing that file by hand.
```

This is the reading third of the closed keyspace, which `system get` (and, since *The `agent` verbs
joined the closed keyspace: `set`, `get`, and `reset` refuse what is not a key*, `agent get`)
already enforced. `(not set)` is now what it says: **a declared key with no value stored at this
noun**, still rc 0.

**And it narrowed a second time: `(not set)` means ABSENT, never "empty".** A settings file can
hold three different empty things — the keyspec's §2h names them: a present `null` (the tri-state
*omit*), a terminal `""`, which is **not** the same as unset, and the copy-disable sentinel. The
read verbs used to get two of those wrong. A present `null` — `TOKEN:` with nothing after it,
hand-written in a 1.7.2 settings file and what `set --null` writes in 1.8.0 — read back as Python's
`None`, a spelling the CLI does not accept back. And a `""` you had deliberately written read back
as `(not set)`, which is the answer for a key you never wrote at all. Both now read back what the
file holds:

```
$ kanibako system get system.secret_path.TOKEN   # the file says `TOKEN:`
system.secret_path.TOKEN=null                    # 1.7.2: system.secret_path.TOKEN=None
$ kanibako system get system.secret_path.EMPTY   # the file says `EMPTY: ""`
system.secret_path.EMPTY=""                      # 1.7.2: system.secret_path.EMPTY: (not set)
$ kanibako system get system.secret_path.NOSUCH  # the file does not mention it
system.secret_path.NOSUCH: (not set)             # unchanged, and now the only line saying this
```

The same three spellings now reach the `show` blocks that list what a file **stores** — a noun's
own overrides, its nested settings-tier entries, its `pref:` requests, and the agent noun's `info`
and `show`. They did not before: those places each spelled the rule out by hand and only some had
been corrected, so one `pref:` line holding a `null` printed `null` from a box's own file and
`None` from the system settings file. ⚑ One block is deliberately left alone: the merged-config
listing at the top of `show --effective` prints kanibako's internal field names (`box_share_images
= False`), not keys, and it keeps Python's spelling — the dotted `box.share_images = false` three
lines below it is the line that names a key.

**Nothing is required of you for this half.** No file changes, nothing stored changes, no key
changes meaning, and the exit code is unchanged on all three lines above. The one thing worth
checking is a script that reads `(not set)` as "empty or unset": a key you deliberately set to
`""` now reads back `""`, and only a key absent from this noun's file still reports `(not set)`.

**What you must do.** A script that reads a key and branches on rc will now see 1 where it saw 0 —
but only for a name that was never a key, where the `(not set)` it used to get was meaningless. If
you were using `box get` as a spell-checker for your own key names, it is a much better one now.

**Three things still read, and they are the ones people ask about.**

- **Hand-authored bind and category entries.** `box get <box> box.bindings.ro.<dest>` and
  `box get <box> box.{caches,seeded,common,synced}.<dest>` still print the stored value at both
  scopes. Those are not declared keys — the CLI write route for them retired in 1.8.0 — but the
  read is kept on purpose: the retirement message tells you to hand-edit the table, and you can
  only check a hand edit if the read-back works. (`box.masks.<dest>` is not in this group and
  never was: `masks` never had entry names, so it takes the ordinary refusal.)
- **`pref.*` requests.** `box get <box> pref.system.agent` answers exactly as before.
- **`config.*` keys.** Unchanged.

**And `show` now tells you what is in your file.** Because the only cure for an undeclared entry
is a hand edit (see *An undeclared key in a settings file now stops the command, and the cure is a
hand-edit*), the stored view — `box show`, `workset show`, `system show`, all three, without
`--effective` — lists such entries under their own heading, naming the file to open:

```
$ kanibako box show scratch
  box_image = myimage
  pref.system.agent = claude
  (undeclared — stored in /home/you/.local/share/kanibako/worksets/demo/boxes/scratch/box.yaml, not keys (spec §0); remove one by editing that file)
    box.auth.nope = 2
    box.zippity = wibble
```

That block is a **display of file content**, not a read of a key: nothing is resolved, no default
is invented, and the value is echoed exactly as your file spells it. It is what makes the
"open the file and delete the line" in *An undeclared key in a settings file now stops the command,
and the cure is a hand-edit* a cure you can actually follow — before this you had to open the YAML
to discover the line existed.

It marks only what the keyspace does not declare. Data inside a declared key — a bind destination,
a `masks` entry, an `env.<VAR>` name — is not marked, and neither is a table that IS declared but
that this file's tier is not allowed to set (an `agent:` table in a `box.yaml`, *Housekeeping:
renames you almost certainly don't carry*): that is a different fact, and calling it "undeclared"
would be false.

### 2.49 `kanibako setup` stops at a settings error instead of finishing, and the diagnostics name it

**Read this if a script runs `kanibako setup`, or if `system diagnose` or `rig diagnose` ever told
you your rig was "not configured".**

**What changed.** Five places resolved settings inside a catch-all that reported every failure as
something else. *An undeclared key in a settings file now stops the command, and the cure is a
hand-edit* named three of them as a defect; this is the repair. All of them now print the refusal
itself — and `kanibako setup` **stops** rather than reporting and running on.

**The break: `kanibako setup` exits 1 at Step 3 where it used to exit 0.** The old run said the
configuration was *not initialized yet* — the inverse of the truth, since the configuration is
initialized and is the broken thing — promised a rig pull that would not happen, then went on
through Step 4 and Step 5 and closed with `Setup Complete` / `You're ready to go!` at **rc 0** over
a store no command could resolve. It now looks like this:

```
$ kanibako setup --agent claude --refresh-templates

Kanibako Setup
========================================

Step 1: Container Runtime
  [ok] /usr/bin/podman (podman version 5.4.2)

Step 2: Agent Detection
  [ok] Shell (image default; no host binary needed)
  [ok] Claude Code detected

Step 3: Container Rig
  [!!] Settings error -- setup cannot continue (reported below).
       Nothing has been written. Fix the file the error names,
       then re-run `kanibako setup`.

Error: the settings resolved for this box carry 1 entry that is not a settings key (spec §0 — the keyspace is CLOSED):
  - box.zippity: 'zippity' is not a declared box key (declared: canon, enable_vault, image, images_store, share_images, shell, plus the §2a categories)
kanibako will not resolve settings that carry it: an undeclared key has no meaning to give the box, and passing it through would be the very 'anything goes' behavior the closed keyspace replaces.
  Fix: remove it BY HAND, each from the file listed with it:
    - /home/you/.local/share/kanibako/global/settings.yaml: box.zippity
  'kanibako box reset <key>' cannot remove what is not a key, and 'kanibako box show --effective' resolves through this same seam, so it refuses too.
```

**Nothing is written when it stops.** The abort precedes Step 4's system-agent write, Step 5's
template refresh, and — the one that matters most — the `setup_completed` marker. That marker is
what lifts the upgrade gate of *The upgrade gate: nothing new appears until `kanibako setup` runs*,
so a run that wrote it over an unresolvable store would tell every later command that setup had
succeeded.

**What you must do.** Open the file the error names, delete the line, re-run `kanibako setup`. A
script written as `kanibako setup && kanibako start` used to walk straight past this into a launch
that then failed for a cause the setup output had denied; it now stops where it should. A script
written as `kanibako setup || exit 1` used to see rc 0 and carry on.

**`system diagnose` and `rig diagnose` report and keep going, rc 0 unchanged.** The `[--] Image:
cannot check (not configured)` line becomes a `[!!]` row alongside every other check, and the
refusal itself is quoted once, in a `Settings errors:` section at the end of the run:

```
$ kanibako system diagnose
Kanibako System Diagnostics
========================================

[ok] Container runtime: /usr/bin/podman (podman version 5.4.2)
[!!] Image: settings error -- see 'Settings errors' below
[ok] Agent: Claude Code: (/home/you/.local/bin/claude)
[ok] Storage: 47.2 GB free of 234 GB in /home/you/.local/share/kanibako
[ok] Journal: no in-flight operations

Settings errors:
    affects: Image
        the settings resolved for this box carry 1 entry that is not a settings key (spec §0 — the keyspace is CLOSED):
          - box.zippity: 'zippity' is not a declared box key (declared: canon, enable_vault, image, images_store, share_images, shell, plus the §2a categories)
        kanibako will not resolve settings that carry it: an undeclared key has no meaning to give the box, and passing it through would be the very 'anything goes' behavior the closed keyspace replaces.
          Fix: remove it BY HAND, each from the file listed with it:
            - /home/you/.local/share/kanibako/global/settings.yaml: box.zippity
          'kanibako box reset <key>' cannot remove what is not a key, and 'kanibako box show --effective' resolves through this same seam, so it refuses too.
```

The `rig diagnose` row is `Configured image` and the baseline probe's row is `Baseline`; both read
the same way. Those two resolve settings separately, so both rows appear — and since they fail on
the same refusal, one entry carries them both, headed `affects: Configured image, Baseline`.
`rig diagnose`'s baseline probe stops after the refusal, because there is no resolved image left to
probe.

The `Storage` and `Journal` rows of `system diagnose` behave the same way, and they answer to a
wider trigger than a settings refusal: a config file that is not valid YAML. Both used to print
`cannot check` over an error that already named the file and the fix, so one malformed
`kanibako.cfg` could yield one honest line and two bland ones in the same run. That file
breaks the `Image` row too, so you now get three `[!!]` rows over a single quoted parse error,
headed `affects: Image, Storage, Journal`. rc is unchanged at 0.

**`kanibako code` warns and still attaches, rc 0 unchanged.** When a settings error stops it
resolving the box's image, VS Code opens without the box's workspace folder and without the agent
extension. That was already true; you now hear about it at the default log level —
`VS Code will attach without the box's workspace folder or agent extension: the box image could not
be resolved.`, followed by the refusal.

**Unchanged, and deliberately: a failure kanibako did not foresee still reads the old way.** Only
errors kanibako raises on purpose — the ones whose text is already written for you — are reported
like this. Anything else still produces `cannot check (not configured)`, and `setup` still runs on
past it to its summary, which is what that line was written for.

### 2.50 A bare-relative host source is refused, and a bare leaf is rooted where it is declared

**Read this if you hand-wrote a source in a `bindings.ro`, `bindings.rw`, or `synced` entry, or a
bare leaf in a `common`, `caches`, or `seeded` entry, in any settings file.**

**What changed.** v1.8.0 said category sources are rooted at their declaration rather than at
assembly (see *Workset shares: relative host paths*). Exactly one loader did it — the one that reads
an agent plugin's own bundled file. Every other path stored the string you typed and passed it to
podman unchanged. Both halves of the rule now hold at all four scopes and in your own files: an
abstract category's bare leaf is rooted where it is declared, and a source that cannot resolve on
its own is refused where it is declared.

**Why a refusal and not a warning: a bare-relative source never bound your directory.** podman reads
a source beginning with neither `.` nor `/` as the name of a **named volume**, and creates it —
`--rm` never removes it. So

```yaml
box:
  bindings:
    rw:
      "~/notes": ["mynotes"]
```

did not mount your `mynotes` directory. It made a volume called `mynotes` in your rootless container
store, mounted that empty volume at `~/notes` inside the box, and left the volume behind after the
box was gone. The `rw` arm also created a directory named `mynotes` in whatever directory you
happened to run `kanibako` from. A `./mynotes` spelling is refused too, and is no better: it
resolves against a working directory rather than naming a place.

**The three concrete categories refuse it by name, at every scope** — `bindings.ro`, `bindings.rw`,
and `synced` have no declaration root at any scope, so no later layer can supply the one a relative
source needs:

```
$ kanibako system show --effective
Error: bindings.ro entry at '/home/you/notes' declares a bare-relative host source 'mynotes'; a source must fully resolve on its own — absolute, ~, {$VAR} or a {key} reference. bindings.ro takes NO root at any scope (spec §2a), so no later layer may supply the missing one: a relative source resolves against whatever directory kanibako happens to be run from, and for a MOUNT podman reads a source beginning with neither '.' nor '/' as the name of a NAMED VOLUME rather than as a host path at all. Spell the source out.
```

⚑ `synced` is a copy rather than a mount, so podman never saw its source: a bare-relative one was
read as a path under whatever directory `kanibako` was run from. Wrong in a quieter way, and refused
by the same rule.

**The cure is to spell the source out** — an absolute path, `~/…`, `{$VAR}/…`, or a `{key}` reference:

```yaml
box:
  bindings:
    rw:
      "~/notes": ["/home/you/notes"]     # or ~/notes, {$XDG_DATA_HOME}/notes, or a {key} ref
```

⚑ **`masks` and `secret_path` are untouched.** A mask declares no source, and a `secret_path` is a
scalar rather than a bind map; neither goes through this rule.

**The three abstract categories go the other way: a bare leaf is now rooted for you.** `common`,
`caches`, and `seeded` do have a declaration root — the store of the scope that declares the entry —
so a bare leaf is joined under it when the file is read, and what is stored resolves on its own:

| Declared at | A bare leaf `L` in category `C` becomes |
|---|---|
| `system:` | `{config.data}/C/L` |
| `self:` (an agent's `agent.yaml`) | `{meta.agent.<agent>.path}/C/L` |
| `agent: default:`, or `pref.agent.default.C` | `{meta.agent.<agent>.path}/C/L`, for the running `<agent>` |
| `workset:` | `{meta.workset.path}/C/L` |
| `box:` | `{meta.box.path}/C/L` |

A source that already resolves on its own is stored exactly as you wrote it — the root is a default
for a relative source, not a prefix applied to everything. A `pref.agent.<name>.<category>` request
is rooted the way the key it targets would be, so a request and a direct declaration store the same
string.

**What you must do.** Look through every settings file for a source that starts with none of
`/`, `~`, `{`. There will usually be none — nothing kanibako ships teaches this spelling, so it
only appears in a file you wrote.

- **In `bindings.ro`, `bindings.rw`, or `synced`:** the next command that resolves settings refuses
  until you rewrite it. *Workset shares: relative host paths* told you to rewrite already-stored
  relative workset sources by hand and warned they would otherwise pass through silently; they no
  longer pass through, but the rewrite is the same one.
- **In `common`, `caches`, or `seeded`:** nothing refuses, and the entry starts working — which is
  the change. It now reads `<scope root>/<category>/<leaf>` on disk. `common` and `caches` are
  mounts, so before this the leaf was a volume name: whatever the box wrote through such an entry is
  in that volume, not in the directory it now reads. `podman volume ls` lists the leftovers under
  the exact source string you typed, and `podman volume rm <name>` removes one once you have taken
  out anything worth keeping. `seeded` is a copy, so it had no volume — its source was read under
  whatever directory `kanibako` was run from, and usually was not there at all.

### 2.51 The six `workset.channels.*` keys are read, and three of them did nothing before

**Read this if you ever ran `kanibako workset set` on a `workset.channels.*` key. If you never
repointed one, nothing here applies to you and nothing is required.**

**What changed.** The workset channel family declares `common`, `chat`, `share`, `broadcast`,
`mailboxes`, and `share_global`. kanibako read none of them: it resolved `workset.channelroot` and
joined the directory names on by hand. Those joins are each key's documented default, so a default
setup behaved correctly and still does — the keys only ever mattered if you changed one. Each leaf
is now resolved through its own key.

| If you set | What happened before | What happens now |
|---|---|---|
| `workset.channels.broadcast`, `.mailboxes`, `.share_global` | Nothing. The value was accepted, written to `workset.yaml`, and read back by `kanibako workset get`, and no path moved | The value is used |
| `workset.channels.chat`, `.share` | The mount followed your override; the rest of kanibako did not | Mount, seeded files, and the `meta.box.*` addresses agree |
| `workset.channels.common` | Honored | Unchanged |
| `workset.channelroot` | Honored, but a settings file referencing `@workset.channelroot` got nothing back | The launch resolves it, so `{workset.channelroot}` works |

**What to do.**

1. **If you repointed `chat`, move your existing logs.** This is the one case that leaves data
   behind. `general.md` and `broadcast.md` were being written and rotated under
   `<channelroot>/chat` — a directory that was mounted nowhere — while `~/channels/workset/chat`
   in every box followed your override and stayed empty. Those logs are still on the host at
   `<channelroot>/chat`. Move them into the directory your `chat` key names; nothing moves them
   for you.
2. **If you repointed `mailboxes`, check where your mail actually is.** Repointing it looked like
   it had relocated your box's inbox and had not, so your mail is under the *default* mailboxes
   directory. It will be read from your repointed path now.
3. **If you repointed `broadcast` or `share_global`, expect the path to take effect** on the next
   launch. Anything written under the old default stays there.

The repointed directory must exist: if it is missing, the launch refuses and names it. Create it,
or `kanibako workset reset <workset> <key>`.

**One new refusal.** A repoint that cannot be resolved before the launch snapshot is built now
fails by name instead of quietly falling back to the default. This is the same closed-keyspace
behavior `workset.channelroot` already had; it now covers the five leaves as well. A setting that
resolves is unaffected. A repointed channel directory that does not exist also refuses, naming it.

---

### 2.52 An agent or persona name may no longer contain a dot

**Read this if any agent node of yours is spelled with a `.`** — in practice that means a persona,
because a harness name comes from the plugin (`claude`, `codex`, `goose`) and none of those has
one. A ref like `kimi.k3+claude` was legal in v1.7.2 and is refused now.

**What changed.** The characters an agent-ref segment may contain went from `-`, `.`, and `_` to
`-` and `_`. A node name is a **keyspace segment**, and `.` is the settings key-path separator, so
`agent.kimi.k3+claude.model` could not be told apart from a genuine nested key — and the same
charset admitted `..`, a segment that resolved as a path component pointing above the agents
directory. (Unicode letters were admitted in the same change, so a persona named in any script
works.)

**What you see.** Every command that parses an agent ref stops, whether the ref comes from a flag,
from `pref.system.agent` in a settings file, or from `system.agent`:

```
Error: invalid agent ref 'kimi.k3+claude': persona segment 'kimi.k3' must be non-empty & contain
only letters & digits (any language), '-', & '_' (no separator); '.' is reserved as settings
key-path separator and cannot appear in an agent name
```

A bare (non-composite) name gets the sibling message, `invalid agent name '…'`, with the same
trailing note about the dot. **The node is stuck:** the refusal happens while the ref is being
parsed, before anything can act on it, so there is no command that will operate on the old name —
including one that might have renamed it.

**What you must do — a hand rename, in this order.** There is no `kanibako agent rename`; the node
name appears in a directory name and in settings values, and you move both yourself.

1. **Stop any box running that agent.** A running box carries the old name in `KANIBAKO_AGENT`.
2. **Choose a name with no dot** — `kimi-k3` for `kimi.k3`; the hyphen is still legal.
3. **Rename the node's store directory.** List `<data>/agents/` first and rename whichever entry
   carries the old persona name, **keeping the separator character that entry already uses**:

   ```bash
   ls <data>/agents/
   mv '<data>/agents/<the old entry>'  '<data>/agents/<same name, dot replaced>'
   ```

   A persona node's directory joins persona and harness with `+`, the same character you type in a
   ref. Some stores carry an internal separator there instead, so read the name rather than assuming
   it; the rename only replaces the dot in the persona part and leaves the join alone. Everything
   inside — `agent.yaml`, `common/`, `caches/` — moves with it and needs no edit.
4. **Rewrite the selection key wherever it names the old ref** — **by hand, in the file.** In each
   box's `box.yaml` (`pref: {system: {agent: kimi.k3+claude}}`) and, if it names it, `system.agent`
   in `<data>/global/settings.yaml`. Edit the YAML directly rather than reaching for
   `kanibako box set`: the value sitting in the file is the ref that no longer parses, so the file
   is the surface you can be sure of.
5. **Rewrite any `agent.<node>.*` tables** keyed by the old node in any settings file, to the new
   node spelling.
6. **Change it everywhere else you have typed it** — `--agent` in scripts, and the persona's own
   entry in your persona store if you use one. The ref you type must match the store entry.

⚑ **Step 3 before step 4, and neither alone.** A renamed directory with an un-rewritten
`pref.system.agent` selects an agent whose store is gone; a rewritten key with an un-renamed
directory launches a box on an empty store, which looks like the agent losing its configuration.

---

### 2.53 A `box:` table in the SYSTEM settings file now takes effect

**Read this if you ever ran `kanibako system set box.image=…` (or `box.share_images=…`, or
`box.shell=…`), or hand-wrote a `box:` table into `<data>/global/settings.yaml`.** If you never
did, this section cannot fire.

**What changed.** Those writes were accepted and stored — but the three box scalars were resolved
by a separate flat path that started at `~/.config/kanibako_config.yaml` and overlaid only the
workset and box files. **The system settings file was not in that chain**, so the value you stored
sat in the file and steered nothing. v1.8.0 resolves all three through the keyspace cascade, in
which the system settings file is a real level between `base` and `agent.default`. The three keys:

| key | what a stale value now does |
|---|---|
| `box.image` | selects the rig for every box that does not set its own |
| `box.share_images` | turns the host image store's read-only share on or off for those boxes |
| `box.shell` | selects the in-box shell for those boxes |

**How a user notices.** A `system set box.image=…` you ran months ago, experimenting, starts
choosing the rig for your whole install on the first launch after upgrading. Nothing announces it,
because from v1.8.0's point of view the value was always meant to be read.

**What you must do.** Open `<data>/global/settings.yaml` and look for a top-level `box:` table.
Anything under it is now live. **Read the file** — it is the authority on what the system tier
holds, and `kanibako system show` prints that tier's stored overrides as a CLI view of the same
thing. Then remove what you did not mean to keep, with `kanibako system reset box.<key>` or by
deleting the lines. To confirm what a box ends up with afterwards, `kanibako box info <box>` prints
the resolved `Image:` row.

⚑ **This is a value taking effect, not a refusal.** A `box:` table in the system file is legal and
always was — v1.8.0 is the release that started honoring it.

---

### 2.54 `create` no longer stores the image it picked, and `--share-images` now does

**Read this if you have boxes made before v1.8.0 and expect a change to the default rig to reach
them.** It will not reach the old ones, and it will reach the new ones.

**What changed.** v1.7.2's `box create` wrote an image into the new box's own settings file
**whether or not you passed one** — it stored `--image` if you gave it, and the resolved default if
you did not. v1.8.0 persists only what you passed *explicitly*: `-i` / `--image` / `--rig`, and —
this is new — `--share-images`.

**The consequence is a fleet that splits in two, with nothing in the CLI to label the halves:**

- a box created on **v1.7.2** carries a **pinned** `box.image` in its own settings file and will
  keep using that image no matter what you change the default to;
- a box created on **v1.8.0** with no `--image` is **floating**: it has no `box.image` of its own
  and follows the cascade, so a changed default reaches it on the next launch.

`kanibako box info <box>` prints the resolved `Image:` row for both, identically. **The way to tell
them apart is the box's own file:** open its `box.yaml` and look for an `image:` entry under `box:`.
Present means pinned; absent means floating.

**What you must do — decide which you want, per box.**

- **To unpin an old box** so it follows the default: delete the `image:` line from the `box:` table
  in that box's `box.yaml`.
- **To pin a new box** so it never moves: `kanibako box set <box> box.image=<rig>`.
- **To set the default for everything floating:** `kanibako system set box.image=<rig>` — which,
  since *A `box:` table in the SYSTEM settings file now takes effect*, now actually works.

**⚑ `--share-images` at create now persists, where it used to last one launch.** If you have a
create script that passes `--share-images` habitually, it is writing `box.share_images: true` into
each new box's settings file from now on rather than applying for that launch only.

**⚑ Passing either flag to an EXISTING box now says so out loud.** It never persisted for an
existing box and still does not, but the silence is gone — the launch prints a notice naming the
flag and the cure:

```
Notice: --image X applies to THIS launch only — box 'myproj' already exists, so its stored
image is unchanged.
  To persist it: kanibako box set /path/to/myproj box.image=X
```

Scripts that start existing boxes with `--image` or `--share-images` will see this on **every**
launch. It goes to stderr, and the behavior it describes is unchanged from v1.7.2 — only the
announcement is new. (Flags refused outright against a *running* box are a different change; see
*Reattaching to a running box: flags are now refused instead of ignored*.)

---

### 2.56 A `synced` destination must be covered by a mount

**Read this ONLY if you declare `synced` entries.** Nothing kanibako ships declares one, and a
destination under `~` is always covered, so most configurations are a no-op here.

**What changed.** A `synced` entry is applied last, after the mount set is final, and each
destination resolves *through* the mount containing it — that is what decides where on the host the
file actually lands. If nothing is bound at or above the destination there is no such mount, and the
copy went into the container's own ephemeral storage, which is discarded when the box stops.
Kanibako logged `no binding covers this destination; skipping` and continued. It now refuses the
launch instead.

The reason for the change is what a `synced` entry usually holds. It is a credential far more often
than not, so skipping one produced a box that started cleanly and then failed to authenticate inside
the agent, pointing at nothing. A refusal at assembly is the cheaper failure by a wide margin.

```yaml
# box.yaml — REFUSED: nothing is bound at or above /data
box:
  synced:
    "/data/z": ["/host/creds/z"]

# box.yaml — accepted: the destination is inside a mount you declared
box:
  bindings:
    rw:
      "/data": ["/host/data"]
  synced:
    "/data/z": ["/host/creds/z"]

# box.yaml — accepted: ~ is always covered, because home is the foundation
box:
  synced:
    "~/.aws/credentials": ["/host/creds/aws"]
```

**How a user notices.** The launch stops with a message naming the source, the destination, and the
cure:

```
the synced copy of '/host/creds/z' targets '/data/z', which NO mount covers. A 'synced'
copy is applied LAST, after the bind map is final, and it resolves THROUGH the mount
containing its destination - so with nothing bound at or above '/data/z' the copy would
be written into the container's own ephemeral storage and lost the moment the box stops,
silently. ...
```

**What you must do.** One of two things, whichever fits:

- **Bind the area.** Add a `bindings.rw` entry at or above the destination. The copy then lands in
  that binding's host source and persists.
- **Move the destination under `~`.** The home binding always exists, so anything inside it is
  covered.

**What is unchanged**, so that you do not "fix" something that was never broken:

| case | still |
|---|---|
| a `synced` destination **at a binding's exact path** | accepted — the copy writes through into that binding's source, and the binding remains |
| a `synced` destination **inside** a binding | accepted, and always was |
| a destination covered by a **`masks`** entry | judged by the mask rules, which already refused a mask as a parent; this rule does not touch it |
| **`seeded`** | unchanged. A seed is copied at *creation*, when the only mount that exists is home — so its rule was, and remains, that its destination lies inside home. That is the same requirement at a different moment, not a second one. |

⚑ If you were spelling a destination with `$XDG_DATA_HOME` or another XDG variable, note that those
are expanded on the **host**, so `{$XDG_DATA_HOME}/z` becomes a path like `/data/z` — a directory on
your own machine, which nothing in the box binds by default. Such an entry is refused by the rule
above unless you bind that path yourself. Deliberately mirroring your host layout into the box that
way is fine; what is refused is a destination that resolves nowhere.

### 2.57 A plugin-declared agent setting is a key at every door, not just at `agent`

**Read this if you use a setting an agent plugin declares rather than kanibako itself — goose's
`provider` is the shipped example — or if a script of yours works around one of the commands below.
Nothing to change on disk; two commands that used to fail now work.**

**What changed.** *The agent verbs joined the closed keyspace* (see that section above) already
told you that `kanibako agent set goose provider=openrouter` works and that plugin-declared keys
are real keys. They are — at the `agent` verbs. Spelled out in full at the config verbs they were
not:

| command | before | now |
|---|---|---|
| `kanibako system set agent.goose.provider=openrouter` | `Error: unknown config key: agent.goose.provider`, rc 1 | `Set agent.goose.provider=openrouter`, rc 0 |
| `kanibako system get agent.goose.provider` | `agent.goose.provider: (not set)`, **rc 0, with the value on disk** | the stored value, rc 0 |
| `kanibako system reset agent.goose.provider` | `Error: unknown config key: agent.goose.provider`, rc 1 | `Cleared …`, rc 0 |

The `get` row is the one worth pausing on: the answer was not an error, it was a wrong answer. A
value you had set with `kanibako agent set` — and which every launch read — was reported as unset.

**Why.** Kanibako kept two lists of what an agent setting may be called. The one that decides
whether a key is a key had the installed plugins' declarations folded into it; the one that
recognizes the `agent.<agent>.<setting>` spelling before a command dispatches on it did not. So the
same name was a key on one path and not a name at all on another. There is one list now.

**What is unchanged.** A setting no agent declares is still refused, still by name, still rc 1 —
this widens the vocabulary to what the plugins actually declare, and no further **— and, since
*A plugin's setting is a key on its own agent, and on no other*, only under the agent that declares
it, not under every agent.** Nothing stored changes; nothing that worked stops working. If you
scripted around the failures above by calling `kanibako agent set <agent> <setting>=<value>`
instead, that command was correct before and is correct now — keep it if you prefer it.

⚑ **The BARE spelling of a plugin-declared setting is not settable, and that is now a decision
rather than an open question.** `kanibako system set provider=x` is refused because `provider`
is not a declared namespace, and `kanibako system set agent.default.provider=x` is refused as an
undeclared key, listing the leaves core itself declares. The bare form addresses the all-agents
tier, which is the *universal* vocabulary — a leaf there is a key on every agent — and a plugin's
setting belongs to the agent whose plugin declared it. Set it on the agent: `kanibako agent set goose provider=…`, or the full
`kanibako system set agent.goose.provider=…`, which is where it takes effect either way.
**If a settings file of yours already carries the `agent.default` spelling, read
*`agent.default.<plugin-leaf>` is no longer a key* below — that value needs moving.**

---

### 2.58 A repointed `workset.boxes` or `workset.logs` now takes effect

**Read this ONLY if you have set `workset.boxes` or `workset.logs` in a `workset.yaml`.** Neither
is set by default, and nothing kanibako ships sets them, so on an ordinary install this section is
a no-op.

**What changed.** Both keys were only half-honored. The directory walk that identifies a workset
root read them correctly, so a workset whose store you had moved was still *found* — but the code
that composed the actual paths spelled `boxes` and `logs` by hand instead of reading the setting.
So the box trees were created, moved, duplicated, converted, purged, and deleted under the default
`<workset root>/boxes/`, and each box's helper log was written under the default
`<workset root>/logs/`, whatever you had written in the settings file. Both are now resolved
everywhere: the box store used by `create`, `box move`, `box duplicate`, `box convert`,
`workset connect`, `workset disconnect`, `box purge`, and `workset rm --purge`; the primary
workset's own box and log roots; and the host-side writer for every box's helper log, in all three
modes — primary, named, and standalone.

There is a second half to the helper-log case worth stating plainly. The *mount* into the box has
always been built from the setting, so with a repoint in place the box read
`~/.kanibako/state/helpers.jsonl` from the directory you named while kanibako wrote the file to the
default one. The log inside the box was therefore permanently empty. Those two now name one file.

**How a user notices.** Nothing errors, before or after — which is the difficulty. Before the
change your boxes lived at the default location and the setting was decoration; after it, kanibako
looks where the setting says.

**What you must do.** For each workset with one of these keys set:

1. Look under the workset root for a `boxes/` (or `logs/`) directory that the setting says should
   not exist. If it holds your box trees, that is the data kanibako has been using.
2. Stop every box in that workset.
3. Move the contents into the directory the setting names, creating it if needed. For `boxes`,
   move each `<box-name>/` tree whole — it holds the box's home directory. For `logs`, move the
   `<box-name>.jsonl` files, or simply delete them; a helper log is a message record, not state,
   and a new one is created on the next launch.
4. Start a box and confirm it comes up with its files intact.

If you would rather not move anything, the equivalent fix is to delete the key from the
`workset.yaml` — the default is the location your data is already in.

A standalone project is a workset too — a degenerate one rooted at the project directory, whose
`workset.yaml` sits at the root. Its `workset.logs` default is the box's own `box_data/`, so if you
have repointed the key there, your existing log is the `<box-name>.jsonl` file inside `box_data/`.

⚑ **One limit is stated rather than fixed, so you can plan around it:** a purge clears the tree
it owns and will not follow a directory you pointed outside it.

- **`kanibako workset rm --purge` does not delete box trees under a `workset.boxes`, or box logs
  under a `workset.logs`, you pointed OUTSIDE the workset root.** The purge deletes the workset
  root and nothing beyond it, by design — it will not remove a directory you nominated elsewhere.
  Those trees and logs survive the purge and are yours to delete by hand.

`kanibako box rm --purge` is the exception for a box's log files, because it deletes them by name
rather than with a tree:

- **`kanibako box rm --purge` deletes a standalone box's log files even when `workset.logs` points
  outside the box.** That purge removes the box's `box_data/` directory whole, and a log you sent
  elsewhere is not inside it, so it deletes the box's log files by name first — as
  `kanibako box purge` does. The directory you nominated is left standing.

---

### 2.59 A `run_args` stored as a string now takes effect

`agent.<agent>.run_args` is held in the agent's settings file as a list of words. Two commands
write it, and until now they wrote two different shapes: `kanibako agent set <agent>
run_args="--verbose --debug"` split the line into words, while `kanibako system set
agent.<agent>.run_args="--verbose --debug"` stored it verbatim as one string. The reader took a
list or nothing, so the string was dead text — the command reported success and no launch ever saw
those arguments.

Both commands write the list now, and the reader accepts either shape, so nothing on disk has to
be edited. **The consequence to check for is a string you set once, found had no effect, and
worked around or forgot.** Those arguments start reaching the agent's command line at the next
launch.

```yaml
# agents/<agent>/agent.yaml — what the full spelling used to write.  Ignored by every launch.
self:
  run_args: --verbose --debug

# The same file, unchanged on disk, is now read as the two arguments it spells — and is
# rewritten in the stored shape the next time kanibako writes that file.
self:
  run_args:
  - --verbose
  - --debug
```

**What to do:** run `kanibako agent show <agent>` for each agent you have. Its `run_args` line now
shows what a launch will actually pass, where a string showed no line at all; if what you see is
not what you want, `kanibako agent reset <agent> run_args` removes it. If you added the same flags
somewhere else to compensate — a shell alias, a per-box setting — remove one of the two, or the
agent gets them twice.

⚑ **Splitting is on whitespace, and there is no quoting.** `run_args="--flag 'two words'"` is four
arguments, not two; that is unchanged, and it is why an argument containing a space is written
into the list by hand. ⚑ An explicitly empty `run_args=` means *no arguments* and is still a
different thing from a key you never set: `kanibako agent get <agent> run_args` answers with an
empty line for the first and `(not set)` for the second.

🛑 **One sentence above needs a second reading now that `agent.default.run_args` reaches a launch**
(**"`agent.default.run_args` reaches a launch, and a per-agent value replaces it"** below).
`kanibako agent show <agent>` reads **that agent's own file** — so its `run_args` line still shows
exactly what this section says it does, *and it is not the whole of what a launch will pass*: an
any-agent default set at the system, workset, or box scope reaches an agent whose file is silent,
and no `agent show` line reports it. **`kanibako system show --effective` is where that default
appears.** The distinction the paragraph above draws is what carries the difference: a file that
never mentions `run_args` lets the default through, and an explicitly empty one refuses it.

---

### 2.60 `box convert --standalone` recognizes a repointed directory as kanibako's

**Read this if you have converted a box to standalone, or intend to.** A standalone box keeps its
live workspace in a subdirectory of the project root, so the convert sweeps everything else at the
root down into it. Everything it must *not* sweep — the box directory, the vault, the canon tree —
it used to recognize by literal directory name.

**What changed.** A name cannot describe a directory you have moved. Three consequences followed,
and only the first needed a repointed setting to appear:

- With `workset.vault_ro` set to `store/ro`, the root held a directory called `store`. That name
  was in no list, so the sweep treated it as your project content and moved it into the workspace.
  The box then opened a vault that was empty. `workset.workspaces` had the same gap.
- `workset.canon` was in no list at all, repointed or not. Converting a box out of standalone and
  back moved the canon tree into the workspace on a completely default layout.
- A setting pointed at an **absolute** path could not be described by a name list under any
  spelling. With `workset.workspaces` pointed outside the root, the convert filled a `workspace/`
  directory the box never opens, and left your files where nothing binds them.

The sweep now resolves `workset.workspaces`, `workset.vault_ro`, `workset.vault_rw`, and
`workset.canon` and compares directories, so a repointed one is recognized wherever you put it, and
the workspace is filled at the path the box actually reads.

**How a user notices.** Two new behaviors, both on `box convert --standalone`:

- A directory kept because one of those four settings resolves into it is reported on standard
  error, naming the setting: `Note: left /path/store at the standalone root — workset.vault_ro
  resolves inside it.` The default layout is silent, exactly as before.
- A `workset.yaml` at the root carrying a value kanibako cannot resolve now **stops the convert**
  and names the key, rather than guessing which of your directories to move. The refusal lands
  before anything is copied or moved, so the tree is untouched — fix the key and run the convert
  again.

**What you must do.** Nothing, unless a past convert already displaced a directory. Nothing was
deleted: look in the workspace subdirectory for the directory a `workset.*` setting names, and move
it back up to the project root. Then run `kanibako box show` and confirm the vault and canon paths
point at directories with your files in them.

---

### 2.61 `kanibako agent set` now validates the value you give it

**Read this if you have ever set an agent setting to a value containing `@` or `$`.** Kanibako
checks such a value before writing it: `{config.canon}` has to name a real key, `{$HOME}` has to be a
well-formed variable, and if either fails the command refuses and writes nothing. `kanibako agent
set` skipped that check — it reached the agent's settings file by a route of its own — so it
accepted values that the same setting's other spelling refused:

```
$ kanibako agent set claude canon={bogus.ref}
Set canon={bogus.ref}                         # exit 0, written to the file

$ kanibako system set agent.claude.canon={bogus.ref}
Error: 'agent.claude.canon': dangling reference '{bogus.ref}' ('bogus' is not a declared
namespace (declared: config, system, agent, workset, box, meta, pref) — the keyspace is
CLOSED (spec §0))                             # exit 1, nothing written
```

Both commands give the second answer now.

**What to do.** Nothing on disk changes, and a value with no reference in it is unaffected. What
is worth a look is a setting you wrote through `agent set` and never saw take effect: an
unresolvable reference is not an error at launch, it resolves to an empty string, so the box came
up with the setting pointed at nothing. Run `kanibako agent show <agent>` for each agent you have
and re-enter any value carrying a reference — a value that cannot resolve now says so instead
of being accepted.

⚑ **A script that calls `kanibako agent set` can now exit non-zero where it used to exit 0.** The
exit code is the only signal that changed; a value that was already valid behaves exactly as before.

⚑ **`name` is gone entirely**, and the check above never reaches it: it was not a setting, and
`kanibako agent set <agent> name=…` now refuses by name. See *An agent's description is a settings
key, and the agent file's `name:` is gone* — the key that replaced it, `label`, takes this check
like every other.

### 2.62 A bare relative path in a settings key is refused

**Read this if you set any path key to a value that does not start with `/`, `~`, or `{` —
`workset.channelroot: comms`, `system.cache: mycache`, `box.canon: canon`.**

**What changed.** A bare relative path had two different meanings depending on which key carried
it. The nine workset directory keys and the six `workset.channels.*` leaves anchored it under the
**workset root**. Every other path key — the six `config.*`, the `system.*` path keys, `box.canon`,
`box.images_store`, the four `agent.<node>.{canon,template}`, and `workset.auth.path` — passed it
through raw, so it resolved against **whatever directory you happened to be standing in when you
ran the command**. One key, one answer is the rule; this was one keyspace, two answers, and neither
was written down where you would see it.

It is now refused, at both ends: when you `set` it, and when kanibako resolves a box's settings. That
check covers every path key in every settings file. Its refusal names every offending key it finds,
each with the file that holds it. Some earlier checks run first and stop at the first fault they
find: the `config.*` and `system.*` path keys, the workset directory keys, and a bind source built
on a path key (`{box.canon}/handbook`). So a file with several faults can take more than one pass.

⚑ **`secret_path.<VAR>` is in the rule too, at both ends.** kanibako mounts the file a secret
pointer names and never reads the file itself, but the pointer is still a value in your settings
file, and it is checked like any other path key. `kanibako system set
system.secret_path.MY_TOKEN=token.txt` is refused with the same message, and so is a
`secret_path.MY_TOKEN: token.txt` already sitting in a settings file, at every scope and under
`agent.<node>`.

**Why refused rather than picked.** Both readings are defensible, which is precisely the problem.
The reason to set one of these keys at all is to move the directory *off* its default — and the
default is under the workset root — so "keep it with the workset" assumes the very intent you are
overriding. Roughly half the time the other reading is what you meant. And this is not a key where
a wrong guess produces a confusing message: the path gets created, and then it holds your data.

```
$ kanibako workset set workset.channelroot=comms
Error: workset.channelroot is set to 'comms' in /home/you/ws/workset.yaml, which is a BARE RELATIVE path. kanibako will not guess what it is relative to — both of these readings are plausible and they are DIFFERENT directories:
    /home/you/ws/comms   (this key's default root, spelled '{meta.workset.path}/comms')
    /home/you/projects/comms   (the directory kanibako was run from)
Set the one you mean, spelled so it resolves on its own: an absolute path, '~/...', '{$XDG_*}/...', or a '{key}' reference.
```

**The four legal spellings**, and one of them is the old root-relative reading said out loud:

| You want | Write |
|---|---|
| under the workset root | `{meta.workset.path}/comms` |
| under the kanibako data root | `{config.data}/comms` |
| an exact place | `/srv/comms` |
| under your home / an XDG base | `~/comms`, `{$XDG_DATA_HOME}/comms` |

⚑ **`{$XDG_*}` only.** `{$AGENT}` and `{$WORKSET}` expand to a bare *name*, so `{$AGENT}/logs` is as
relative as `logs` is; they are not accepted as a root.

**This also closes a mount hole.** A bind source such as `{box.canon}/handbook` resolves on its own
where it is declared, so the parse-time refusal of *A bare-relative host source is refused, and a
bare leaf is rooted where it is declared* never saw it — it only became relative once `box.canon`
was read. podman reads a mount source beginning with neither `.` nor `/` as the name of a **named
volume**, so a box with `box.canon: canon` received an empty volume where your handbook should have
been, and nothing said so. That case is now refused too, naming the expression rather than only the
result.

**What you must do.** In each config or settings file you have written — your
`kanibako.cfg`, the system `global/settings.yaml`, each workset root's `workset.yaml`, each box
dir's `box.yaml`, each agent store's `agent.yaml` — look at the value of every key in the list
above, and of every `secret_path.<VAR>` you have configured, and check how it starts. If it does
not start with `/`, `~`, or `{`, respell it from the table; `{$AGENT}/…` and `{$WORKSET}/…`
count as relative, because those variables expand to a bare name.
There is usually nothing to find: no default kanibako ships is written this way, so a bare relative
only appears where you typed one. If it was one of the workset directory keys or a
`workset.channels.*` leaf, `{meta.workset.path}/<value>` reproduces exactly what kanibako was doing
before, and nothing on disk moves. For every other key the old reading was cwd-relative, which
means the directory kanibako actually used depended on where you ran the command — decide where you
want it, write that, and move the contents if anything is there.

---

### 2.63 `box convert` out of standalone reads the box's root instead of counting up from the workspace

**Read this if you have set `workset.workspaces` on a standalone box.** A standalone box is the one
kind whose live workspace is a subdirectory of its root, so converting it to any other mode lifts
those files back up to the root. The directory they were lifted *into* was the workspace's own
parent — which is the root only when `workset.workspaces` is left at its default.

**What changed.** The root is now read off the box (it is where `box_data/` and the root
`workset.yaml` live), so the lift aims at it in every layout. Two things follow, and the second is
the reason this is here rather than only in the changelog:

- With `workset.workspaces` set **one level deeper** (`{meta.workset.path}/nested/deep`), the files
  used to land in `nested/` and the box was registered there, one level below the directory you
  converted. They now land at the root. The interposed directory is removed once emptied; if it
  holds anything else of yours, it stays.
- With `workset.workspaces` set to an **absolute path**, the lift emptied that directory, deleted
  it, and left your files loose in its parent — somewhere kanibako was never pointed at. It is now
  kept: a converted box's workspace is simply its project directory, and that directory may be
  anywhere, so nothing has to move. The convert reports the keep and names the setting — `Note:
  left the workspace at /path/work — workset.workspaces pointed it outside /path/root, so it is
  yours and the box keeps it as its project directory.` — and registers the box at that path.

**Also fixed, same command.** `kanibako box convert --standalone --name <new>` on a box that is
*already* standalone renamed it by building a second standalone tree inside the box's own workspace
and then removing the first box's `box_data/` and vault. If you ran that, your files are under a
doubled workspace directory and the box's home is gone; the box that remains is the nested one.
Move the workspace contents back up and re-register with `kanibako box register` if you want the
old root back. A rename now changes the identity and touches nothing else.

**What you must do.** Nothing, unless a past convert already scattered a workspace. Nothing was
deleted except empty directories: look in the parent of the path `workset.workspaces` names, move
the files back into it, and run `kanibako box show` to confirm the workspace path holds them.

---

### 2.64 `agent.default.<plugin-leaf>` is no longer a key

**Read this if a settings file of yours sets a plugin's own setting on the all-agents tier —
goose's `provider` is the shipped case. One value may need moving; everything else is unaffected.**

**What changed.** `agent.default.*` is the *universal* vocabulary: a leaf declared there is a key
on every agent. A leaf that only one plugin declares belongs to that plugin's agent, so it is a key
only under that agent's own name. `provider` is declared by goose alone, which makes
`agent.goose.provider` the spelling and `agent.default.provider` not a key at all.

**What you must do.** If a settings file carries

```yaml
agent:
  default:
    provider: openai
```

move it under the agent that declares it:

```yaml
agent:
  goose:
    provider: openai
```

Left where it is, it is not a key: the resolve refuses it by name rather than ignoring it quietly,
so you will be told rather than left wondering why the setting had no effect.

**What stays a key.** The leaves kanibako itself declares are still keys at `agent.default` —
`model`, `endpoint`, `transform`, `access`, `allow_helpers`, `bootstrap`, `continue_mode`,
`run_args`, `template`, `canon`, `transform_settings`. Where a plugin sets its own default for
one, that default now answers before `agent.default` (see *An agent plugin's own default beats
`agent.default`*); set it per agent.

⚑ **A second, invisible half of the same change.** A plugin's own declared defaults were being
recorded internally under `agent.default.` as well, which on a goose box made the resolve refuse
its own floor — and because nearly every command loads settings, that reached far more than
`start`. Those defaults are now recorded under the agent that declares them. You did not set them
and you cannot see them; the symptom was commands failing on a goose box, and it is gone.

---

### 2.65 A plugin's setting is a key on its own agent, and on no other

**Read this if a settings file or an agent file of yours sets a plugin's own setting under a
different agent — goose's `provider` under `agent: claude:` is the shipped case. One value may
need moving; if you have none, nothing here applies to you.**

**What changed.** `agent.default.*` is the *universal* vocabulary — a leaf there is a key on every
agent (that is the previous section). Every other leaf belongs to the agent whose plugin declares
it. Kanibako used to pool the installed plugins' declarations into one list and check every agent
against all of it, so goose declaring `provider` made `agent.claude.provider` a key too. It is not
one, and it never meant anything: nothing reads it, on any agent but goose.

**What you must do.** Move the value under the agent that declares it.

```yaml
# before — accepted, and did nothing
agent:
  claude:
    provider: openai

# after
agent:
  goose:
    provider: openai
```

Left where it is, the resolve refuses it by name — with the same message any undeclared key gets,
naming the files this resolve loaded. That refusal sits behind the shared settings load, so it
stops nearly every kanibako command, not just `start`. The same value in an agent's *own* file
(`agents/claude/agent.yaml`) stops the launch and names the file and the line to delete.

**What is NOT affected.**

- The leaves kanibako itself declares — `model`, `endpoint`, `transform`, `access`,
  `allow_helpers`, `bootstrap`, `continue_mode`, `run_args`, `template`, `canon`,
  `transform_settings` — are keys on **every** agent and always were. goose declaring `model` does
  not make `agent.claude.model` goose's.
- `agent.goose.provider` is unchanged, at every command.
- **An agent whose plugin is not installed here is still conceded**, exactly as *An undeclared key
  in a settings file now stops the command, and the cure is a hand-edit* describes:
  `agent: goose: provider:` on a claude-only machine still resolves, because there is no list to
  check it against. That concession now also holds at the two gates that read the agent's own file —
  it did not before, so a goose box on a machine where you had removed the goose plugin refused to
  start. That is fixed.

⚑ **A refusal now names the agent and lists that agent's own vocabulary.** It used to list the
union of every installed plugin's settings, which offered you a cure that would not have worked:
`kanibako agent set claude provider=x` was told `provider` was among the declared keys.

---

### 2.66 Kanibako no longer passes a model, and that exposes a bad line in some boxes

kanibako used to floor claude at `opus` and codex at `gpt-5.5`, so every launch carried a `--model`
flag. Both floors are empty now: with no model set anywhere, kanibako puts no `--model` on the
command line and the agent uses its own built-in default. *"A generated agent settings file no
longer carries a model default"* covered the half of this that stopped **writing** a model into a
new agent settings file; this is the half that stopped **passing** one at launch.
`agent.<node>.model` at any scope, and `-M` for a single launch, are unchanged and still win.

**Who is affected by the exposed defect.** claude boxes **created** between 2026-08-17 and
2026-08-31, including any created by `v1.8.0-rc2`. Their box home was seeded with a
`~/.claude/settings.json` containing `"model": "default"`, which is not one of Claude Code's model
aliases. A box home is seeded once, at create, and the home bind owns the file afterwards, so
upgrading kanibako does not rewrite it. Boxes created by `v1.8.0-rc1`, by 1.7.2, or from this
release on, seeded no model and are fine. codex boxes are unaffected — nothing ever seeded a model
into `~/.codex/config.toml`.

**How you tell.** The agent starts and every prompt fails with *"There's an issue with the selected
model (default). It may not exist or you may not have access to it."* Until now that appeared only
in the VS Code panel, because the `--model` kanibako passed overrode the settings file on the CLI
path. With no flag passed, the CLI session reads the same line and fails the same way. To check
before you hit it, from inside the box:

```
grep model ~/.claude/settings.json
```

**The cure, one step, from inside the box:** delete the `"model"` line from
`~/.claude/settings.json`. That fixes it for good — with the key absent, Claude Code picks the
default your account actually has. (`/model <name>` fixes a running session only.)

### 2.67 Anything in `kanibako.cfg` that is not a declared `config.*` key stops the command

`kanibako.cfg` holds the `config.*` bootstrap paths and nothing else. In v1.7.2 it also
carried settings; in v1.8.0 those settings are read from the settings files, and anything else
left in the config file was **dropped without a word**. It is now an error that names the file
and every key in it that does not belong:

```
Error: /home/you/.config/kanibako.cfg carries settings, which it cannot hold:
  box.image
That file holds the config.* bootstrap paths and nothing else. Delete those lines from it, then
set what you meant with 'kanibako system set <key>=<value>', which writes the settings file.
```

⚑ **The order in that message is deliberate: the hand-edit comes first.** Every verb resolves its
paths through this read, `kanibako system set` included, so setting the key before you have cleaned
the file just meets the same error again.

**Why this is worth an error rather than a quiet ignore.** A `box:` table sitting in that file
looks like it is choosing your image. It is not, and it has not been for the whole of v1.8.0 — so
a box could run a different image than the file in front of you said, with nothing anywhere
reporting the difference. The point of the message is that you find out.

🛑 **If there is a leftover, it is most likely one kanibako itself wrote — and TWO different
writers put one there.** **Initializing** the host wrote it: v1.7.2 created this file carrying
three tables, not one — the `config:` foundation, a `system:` table (`backup`, `channelroot`,
`base_template`, `cache`, `runtime`), and a `box:` table (`image`, `agent_name`, `share_images`).
That is the broader case, and it does not depend on `kanibako setup` ever having been run: a file
**written by v1.7.x at all** carries the two extra tables. Separately, **`kanibako setup`** recorded
`system: setup_completed:` — and `system: templates_stamp:` — in the same file; the marker moved to
`<data>/global/settings.yaml` during 1.8.0 development, and nothing removes the old line when it
does.

So the first v1.8.0 command that reads such a file stops — `kanibako setup` included, which is why
the hand-edit comes before it (see *One page: what changed and what you must do*, item 1). Whether
yours has a leftover is a question about your file, not about your version: **open it and look.** If
a `setup_completed` line is there, delete it rather than moving it — v1.8.0 raises the setup
baseline, so a v1.7.2 value is refused as too old wherever it sits.

**What to do**, once, per file. The files are `$XDG_CONFIG_HOME/kanibako.cfg`
(`~/.config/kanibako.cfg` when that variable is unset) and, if you have one, the site file
`/etc/kanibako/base.cfg`. Delete every top-level table that is not `config:`, and set what
you actually wanted:

```yaml
# ~/.config/kanibako.cfg — REFUSED
config:
  data: /srv/kanibako
box:
  image: ghcr.io/you/your-rig:latest    # never applied; now an error
system:
  channelroot: /srv/channels            # never applied; now an error
```

```yaml
# ~/.config/kanibako.cfg — the whole of it
config:
  data: /srv/kanibako
```

```
# and the two settings, where they take effect
kanibako system set box.image=ghcr.io/you/your-rig:latest
kanibako system set system.channelroot=/srv/channels
```

⚑ ***System-scope config now lives in ONE file*** **used to tell you the opposite** for the
eleven `system.*` path keys — to leave hand-placed ones in the config file, because they still
applied as a floor. They did not apply, and they now refuse; that paragraph has been corrected and
points here.

⚑ **The same release stops an undeclared FLAT spelling from being read as a key.** A top-level
`box_image:` in a settings file resolved exactly as the declared `box: image:` did — two
spellings for one key, one of which the keyspace does not declare. Only `box: image:` is read
now. In the config file the flat spelling is refused by name like any other; in a settings file
see *An undeclared key in a settings file now stops the command, and the cure is a hand-edit*.

⚑ **The refusal now reaches INSIDE the `config:` table too.** Until this release the rule ran one
way only: a top-level `nonsense:` was refused by name, while `config:` with a `nonsense:` under it
was accepted without a word. It did not reach the resolved foundation — the resolver builds that
from the declared keys alone — **but a declared key could still `@`-reference it**, so
`config: {nonsense: /srv/elsewhere, data: "@config.nonsense/kanibako"}` put your store under
`/srv/elsewhere/kanibako` off a name that is not a key. Layer 1 holds the `config.*` keys the
message lists and no others, so a key that is not one of them is an error that names it:

```
Error: /home/you/.config/kanibako.cfg carries config keys that do not exist:
  config.nonsense
Layer 1 declares exactly these (spec §1): config.agents, config.data, config.journal,
config.primary_workset, config.registry, config.settings. Fix or delete those lines;
config.* keys are only ever set by editing that file.
```

That is the shape a typo takes — `data_home:` where `data:` was meant, or a `box:` table indented
one level too far and so sitting *under* `config:`. Neither took effect before, and neither said
so. **If you have ever hand-written this file, read the keys under `config:` once.**

🛑 **The reference case is the one that can break a working host, so check for it specifically.**
If a declared key's value references `{config.<something>}` (before this release,
`@config.<something>`) and that something is not in the list the message prints, the file now
refuses where it used to resolve. The cure is to inline the value:
write `data: /srv/elsewhere/kanibako` and delete the invented key. Nothing moves on disk — the path
you were already resolving to is the one you write down.

⚑ **A `config:` entry that is not a table is refused rather than read as empty.** Writing the value
where the table goes —

```yaml
config: /srv/kanibako
```

— used to resolve to no bootstrap paths at all, in silence: the store back at its default location,
which is the failure *The bootstrap config files are renamed: `kanibako.cfg` and `base.cfg`*
describes from the other side, and it looks like kanibako losing your install. A `config:` with
nothing under it is still fine; it means what an empty file means.

### 2.68 The bootstrap config files are renamed: `kanibako.cfg` and `base.cfg`

**Read this if you have a config file**, which is nearly everyone — v1.7.x wrote one the first
time it set up a host. Nothing inside the file changes; only its name does.

**What changed.** Both bootstrap config files are renamed:

| file | v1.7.2 | v1.8.0 |
|---|---|---|
| user config | `$XDG_CONFIG_HOME/kanibako_config.yaml` (`~/.config/kanibako_config.yaml` when that variable is unset) | `kanibako.cfg`, same directory |
| site config | `/etc/kanibako/config_base.yaml` | `/etc/kanibako/base.cfg` |
| site settings | `/etc/kanibako/settings_base.yaml` | **unchanged** |

🛑 **`settings_base.yaml` keeps its name, and it sits in the same directory as the file that
lost one.** That is the reason for the new extension rather than an accident of it: **`.cfg`
marks Layer 1.** A `.cfg` file is bootstrap config — the `config.*` paths kanibako must resolve
before it can find anything else — and it holds nothing but those. A settings file is `.yaml`.
The two files in `/etc/kanibako/` now say which layer they belong to, so you no longer have to
know.

**What you must do.** Rename each file you have. Same keys, same shape, same values, so this is
`mv` and nothing else:

```bash
mv ~/.config/kanibako_config.yaml      ~/.config/kanibako.cfg     # or under $XDG_CONFIG_HOME
sudo mv /etc/kanibako/config_base.yaml /etc/kanibako/base.cfg     # only if you have one
```

Most installs have no site file. An `mv` that reports a missing source is a file you never had,
and there is nothing to carry.

**What you see if you don't.** Until a v1.8.0 `kanibako setup` runs, `start`, `box start`,
`create`, `box create`, and `agent reauth` refuse with the error *The upgrade gate: nothing new
appears until `kanibako setup` runs* quotes, which names this rename. The setup gate checks only
that the old file exists, to recognize a v1.7 host; nothing reads its contents, `config.data`
included. Once setup has run, kanibako runs on the default layout, exactly as though you had never
configured it. So if your `config.data` pointed the store somewhere other than
`$XDG_DATA_HOME/kanibako`, the next command looks in the default location and finds a host with no
boxes, no worksets, and no agents in it. **The failure looks like kanibako losing your whole
install**, so if a host comes up empty, check for a file still called by its old name,
`kanibako_config.yaml`, before anything else.

⚑ **Rename before you clean out, and the order matters.** The refusal in *Anything in `kanibako.cfg`
that is not a declared `config.*` key stops the command* — a settings table in a file that may hold
only `config:` — is raised by the code that *reads* the config file, which is now `kanibako.cfg`. A
file still under the old name is ignored rather than refused, so the rename is what surfaces the
message that tells you what to delete. Item 1 of *One page: what changed and what you must do* walks
both steps in that order.

### A director's spawn budget comes from the host

Each `start` writes the host's resolved `system.helpers.depth` and `.breadth` into the box
read-only at `~/spawn.yaml`, and its helpers inherit that budget. Inside the director, these
no longer change it:

- a v1.7.2 `spawn:` table in `~/.config/kanibako_config.yaml` (in `kanibako.cfg` it is
  refused; see *Anything in `kanibako.cfg` that is not a declared `config.*` key stops the
  command*);
- `kanibako system set system.helpers.*` and `kanibako box helper spawn --depth` / `--breadth`;
- a file you put at `~/spawn.yaml`, which the bind hides.

Delete them, set the keys on the host, and restart the box:

```bash
kanibako system set system.helpers.depth=2
kanibako system set system.helpers.breadth=3
```

A host value that is not a whole number stops `start`:
`system.helpers.depth in <file> must be a whole number, got '<value>'`.

### 2.69 A malformed `env:` entry an older kanibako wrote for you now stops the box

**Read this if you ever ran `kanibako … set agent.<agent>.env.<something>` on a 1.8.0 development
build** — and note that you may be carrying this without ever having hand-edited a file, which is
what separates it from *An undeclared key in a settings file now stops the command, and the
cure is a hand-edit*.

**What happened.** The command that writes an agent's environment variables did not check that
what followed `env.` was a usable variable name. It checked only that the key said `env` somewhere,
so it accepted and stored names it should have refused:

```console
$ kanibako system set agent.claude.env.=x
Set agent.claude.env.=x
```

That reports success and writes an entry whose name is the empty string. `agent.claude.env.foo-bar`
and `agent.claude.env.1FOO` were stored the same way. The door is fixed — all three are refused
now, with nothing written — but **the fix does not reach into a file that already has one**:

```yaml
# agents/<agent>/agent.yaml — what the old command left behind.
self:
  env:
    ? ''
    : x
    FOO: good
```

**What you see.** The box will not start. Kanibako refuses to resolve settings that are not keys,
so the entry stops every command that builds the resolved snapshot — `start`, `shell`,
`box show --effective`, and the rest of the list in *An undeclared key in a settings file now stops
the command, and the cure is a hand-edit* — with that section's message:

```
Error: the settings resolved for this box carry 1 entry that is not a settings key (spec §0 — the keyspace is CLOSED):
  - agent.claude.env.: 'agent.claude.env.' has an empty path segment; a key is dot-separated non-empty segments (spec §0)
```

⚑ **The key reads oddly, and that is the tell.** `agent.claude.env.` ends in a dot with nothing
after it because the name *is* empty — it is not a truncated line or a typo in the error. A
`foo-bar` entry names itself plainly instead, with §2a's reason: *'foo-bar' is not a legal
environment variable name*.

**What you need to do.** Delete the entry from the `env:` table of the agent's settings file and
start again. Nothing else moves, on disk or anywhere else — a legal variable in the same table is
untouched, and the box needs no other repair.

```console
$ kanibako agent info claude       # the quickest way to see which name is malformed
Env:
   = x                             ← the empty name; delete this line
  FOO = good
```

There is no one-key CLI cure, and the message says so: `kanibako box reset <key>` cannot remove
what is not a key, and neither can `kanibako agent reset <agent> <key>`. `kanibako agent reset
<agent> --all --force` does remove the entry, but it clears every other setting in the agent's
file with it — `FOO` above included — so deleting the one line by hand is the cure that keeps
them. `agent info` and `agent list` still read the file and still display the entry, which is
deliberate — a poisoned file stays inspectable and repairable, and only *starting a box* on it
refuses.

### 2.70 The packaged canon book is `charter`, and the handbook lost a level

**Upgrading from v1.7.2, only part (a) concerns you, and it needs nothing done:** the canon books
are new in v1.8.0 (see *The canon books — where your instruction files now live*), so you have no
file, box, or settings entry that spells the old paths. Parts (b) to (e) are for anyone who ran
**`1.8.0rc1` or `rc2`**, which shipped the book as `bible` and the handbook one level deeper. Part
(e) also applies to a box made on `1.8.0.dev98`.

**(a) `~/canon/bible/` is now `~/canon/charter/`.** The same book with the same chapters —
`general/`, `workset/`, `box/`, plus the `agent/` chapter your agent plugin contributes — and the
same `ROM_CONTENTS.md` index at its root. The book is delivered by read-only binds from the
packages, so a box picks up the new root at its next start with nothing for you to do. One file
inside it moved too: the box guide is `charter/general/ROM_GENERAL.md`; it moved up a level from the old
`bible/general/directives/ROM_GENERAL.md`, and `charter/general/directives/` holds a new
`IDENTITY.md` instead. Both are packaged read-only content, so the only thing to check is a note or
a script of your own that names an old path.

**(b) A claude box made by `1.8.0rc2` keeps eight `bible` hook paths in its own settings, and
those hooks stop running.** `~/.claude/settings.json` is seeded into the box home once, at create,
and the home bind owns it afterwards — so it is the box's file, not kanibako's, and no upgrade
rewrites it. A box made before the rename still points its `edited`, `startup`, `resume`,
`clear-start`, `compact`, `clear-end`, `end`, and `stop` hooks at
`~/canon/bible/general/scripts/hooks/*.sh`, which no longer exists. Fix it host-side, per box,
before your next start:

```console
$ sed -i 's|canon/bible/|canon/charter/|g' <box_dir>/home/.claude/settings.json
```

The `sed` leaves the `check-comms.sh` behavior hook alone; it still names `~/canon/handbook/`. The
statusline is now seeded at `~/canon/charter/agent/scripts/interface/statusline.sh`; the handbook
copy an rc2 box names still ships, so that box's statusline keeps working. A box created on v1.8.0
proper is seeded with the new paths and needs nothing.

A box made on `1.8.0.dev98` has no `bible` paths, so the `sed` does nothing there. Its
`settings.json` was seeded with only `$schema` and `includeCoAuthoredBy`, so it lacks the hooks and
the statusline. Merge the shipped claude `settings.json` into
`<box_dir>/home/.claude/settings.json` by hand, and keep any keys you added.

**(c) The handbook's per-scope entry files moved up out of `directives/`.** Each scope contributes
one chapter to the handbook, and that chapter's entry file now sits at the chapter root:

| chapter | the file, host-side | was |
|---|---|---|
| general (system store) | `<data>/global/canon/handbook/general/SYS_GENERAL.md` | `…/general/directives/SYS_GENERAL.md` |
| agent | `<data>/agents/<node>/canon/handbook/SYS_AGENT.md` | `…/canon/handbook/directives/SYS_AGENT.md` |
| workset | `<workset>/canon/handbook/SYS_WORKSET.md` | `…/canon/handbook/directives/SYS_WORKSET.md` |
| box | `<box_dir>/canon/handbook/SYS_BOX.md` | `…/canon/handbook/directives/SYS_BOX.md` |

⚑ **These are host-side files you own and edit, and nothing moves them for you.** The handbook
index `<data>/global/canon/handbook/SYS_CONTENTS.md` names `<chapter>/SYS_*.md` and names nothing
under `directives/`, so a chapter left at the old path is named by nothing. `kanibako setup` will
not sort it out either: every one of these stores is create-if-absent on every path, so a refresh
never moves your file and never overwrites it — it only adds stock content beside it. Move each
file you wrote up one level, keep your content, and delete the old copy you moved it from.

Inside the general chapter, the old `directives/rules/` flattened in the same pass; its files now sit in `directives/`:
`rules/CANON.md` is renamed; it is now `directives/LOWER_CANON.md`. `rules/DATAPOLICY.md` is renamed too;
it is now `directives/DATAPOLICY.md`, while `rules/INTERACTION.md` moved up and was rewritten. Two procedures
joined the chapter, `DOCUMENT_UPDATES.md` and `STATE_CLEANUP.md`, beside the existing
`USING_CHANNELS.md`. ⚑ **Take anything you wrote out of
`<data>/global/canon/handbook/general/directives/rules/`, then delete that directory.**
Create-if-absent leaves it where it is and adds the new flat files beside it, and the two do not
line up for a clean diff: `CANON.md` was renamed as well as rewritten, so your `rules/CANON.md` is
the file that became `directives/LOWER_CANON.md`. Leaving it costs you your own edits rather than a
broken chapter — `SYS_GENERAL.md` pulls the chapter's directives in with a glob, `directives/*`, and
a surviving rules subdirectory falls inside that pattern, but the flattener takes files only, so the
directory is skipped in silence and everything you wrote inside it goes unread.

**(d) Delete any bind entry of yours whose destination is under `~/canon/bible/`.** A bind is keyed
by its destination (see *Bind entries are keyed by DESTINATION; entry names are gone*), and a
destination is data rather than a declared name, so this is **not** refused as an unknown key:

```yaml
# any settings file — accepted, and now delivers where nothing reads
box:
  bindings:
    ro:
      "~/canon/bible/general": ["/host/my-guidance"]
```

Nothing warns about it and no verb cleans it up, because from kanibako's side it is an ordinary
bind at an ordinary destination. Grep your settings files for `canon/bible` and delete what you
find.

**(e) The notebook entry file is `~/canon/notebook/LOCAL_CONTENTS.md`, imported by the handbook
index.** The prereleases seeded it as `~/canon/notebook/MY_CONTENTS.md` and imported it from `COLLECTION.md`; now
`SYS_CONTENTS.md` imports `LOCAL_CONTENTS.md`. Three old copies survive the upgrade, and nothing
replaces them: the system handbook store is create-if-absent, a `kanibako setup` refresh of the
staged box mold adds and overwrites files but never removes one the package stopped shipping, and a
box's notebook is seeded once, at create. Without steps 1 and 3 the notebook silently does not load;
without step 2 every new box is seeded with the stale `MY_CONTENTS.md` beside `LOCAL_CONTENTS.md`.

1. Host-side, add these two lines to the end of `<data>/global/canon/handbook/SYS_CONTENTS.md`.
   The import must be alone on its line, or it is copied through as text:

   ```markdown
   The Lower Canon:
   __IMPORTSECTION__("~/canon/notebook/LOCAL_CONTENTS.md")
   ```

2. Host-side, delete `<data>/global/template/box/home/canon/notebook/MY_CONTENTS.md`.
3. In each box: if `~/canon/notebook/LOCAL_CONTENTS.md` does not exist, run
   `mv ~/canon/notebook/MY_CONTENTS.md ~/canon/notebook/LOCAL_CONTENTS.md`. If it exists, carry
   anything you wrote in the old file into it, then delete the old file.

### 2.71 A store set up by `1.8.0rc2` has a broken comms hook, and upgrading does not replace it

**Upgrading from v1.7.2:** `check-comms.sh` is new in v1.8.0, so you have no copy of it and no store
surgery to do — but it only arrives if you **accept the template refresh** described below, because
the automatic first-run install fires on a first run only and you already have a config file.

**This section is for anyone whose store was created or set up under `1.8.0rc2`** — which includes
people who never ran `kanibako setup` at all, because the first kanibako command you run on a fresh
install lays the templates down for you.

**`rc2` shipped the hook with six defects.** (`rc1` did not ship this file at all.) It watched
`chat/broadcast.log`, a name retired in **1.6.0** when broadcasts moved to `chat/broadcast.md`, so **broadcast alerts never
fired at all**; a directory-read error inside your mailbox could abort it with no message,
stopping mail detection **for as long as that condition lasted** and printing a bare hook failure on
every tool call meanwhile; its alert went only to `systemMessage`, which Claude Code shows to you,
so **the agent never saw its mail alerts**; it announced a dot-file (`.name.tmp`) as mail while the
sender was still writing it; and it garbled a mail file name containing a quote or a backslash, and
on a box without `jq` a name holding any other control character made the alert invalid JSON, so it
was lost. All six are fixed in this release.

**Upgrading the package does not give you the fix, and neither does making a new box.** The hook is
delivered from one store-wide directory — `global/canon/handbook/general/` under your kanibako data
directory (`$XDG_DATA_HOME/kanibako`, i.e. `~/.local/share/kanibako`, unless you repointed
`config.data` or `system.canon`) — that the installer treats as yours: it is written
**create-if-absent**, so a file already there is never overwritten. That is deliberate, because your
edits to a seeded template are meant to survive an upgrade. `kanibako setup --refresh-templates`
does not **overwrite** it either; that refresh covers packaged **staging** content only. (It will
*create* the file once it is absent, which is what the remedy below relies on.) Every box on the
store binds that same directory read-only, so a new box, a recreated box, and anything an agent
could do from inside a box all see the same stale file.

**To take the fix, act on the store, host-side.** Either copy the corrected file out of the
installed package — `kanibako/data/templates/system/canon/handbook/general/scripts/behavior/check-comms.sh`
inside your site-packages — over the store copy, or delete the store copy and let the installer
re-lay it, which it will because the file is then absent:

🛑 **Read the two warnings under this block before running it** — deleting discards any edits you
made to that file, and there is a safe way to see what is at stake first.

```
rm ~/.local/share/kanibako/global/canon/handbook/general/scripts/behavior/check-comms.sh
kanibako setup --refresh-templates
```

⚠️ **Plain `kanibako setup` is not enough when it would also update a shipped file.** If adding
missing files is all it would do, it re-lays the deleted file without asking (`Templates installed
(N added).`). But if it would also UPDATE a shipped file, the whole step waits on a prompt that
defaults to **no** (`Update templates now? [y/N]`), and in a non-interactive shell with no flag it
is skipped entirely — so deleting the file and pressing Enter leaves you with **no hook at all**,
which is worse than the stale one. Pass the flag, or answer `y`.

⚠️ **`--refresh-templates` is wider than this one file:** it also replaces edits you made to other
*shipped* template files. If you have such edits, prefer the copy-one-file route above.

⚠️ **Deleting discards any edits you made to `check-comms.sh`** — which is exactly why the installer
refuses to overwrite it. **To see what is at stake before you touch anything, run plain
`kanibako setup`.** Plain `setup` is fine for *looking*; the warning above is about *fixing*. It
lists `Kept YOUR copy (N file(s) differ from the shipped one):` and never writes a kept file. If it
would only add missing files, it adds them without asking (`Templates installed (N added).`) and
changes no existing file. If it would UPDATE a shipped file, it lists `Files to ADD` /
`Files to UPDATE`, tells you that edits to shipped files would be replaced, and asks `Update
templates now? [y/N]`: answer `n` (or press Enter) and it writes nothing.
🛑 **Do not use `--refresh-templates` to look:** it is not a dry run — it writes first and reports
afterwards, so by the time you read the list your shipped-template edits are already gone.

---

### 2.72 Retired: file-drop plugins and `config.data`

Superseded by *File-drop plugin directories are no longer a discovery route*: no `plugins/`
directory is read, so there is nothing to move. The `code --remote` wrapper move still stands; see
*The `code --remote` wrapper moved from the data store to the cache root*.

### 2.73 An agent's description is a settings key, and the agent file's `name:` is gone

**Read this if you have ever run `kanibako setup`** — which is everyone. Setup wrote a `name:` line
into every agent settings file it created, and **the next launch refuses on that line**. Two
commands per agent fix it, and the section below gives them.

**What changed.** The per-agent file carried an identity field spelled `name`. It was not a settings
key: it was a field of the record, outside the keyspace, reachable only through the `agent` verbs and
kept working by an allowlist written for it alone. `agent.<agent>.label` is the key that carries an
agent's human-readable description now, and it is an ordinary agent-scope key — it cascades,
`agent.default.label` is the all-agents fallback, and every door reaches it.

```yaml
# agents/claude/agent.yaml — before
self:
  name: Claude Code
  model: opus

# agents/claude/agent.yaml — after
self:
  model: opus
```

**What you must do.** Delete the `name:` line from every `agents/<agent>/agent.yaml` under your data
directory. You do not have to replace it: `kanibako-agent-claude`, `-codex`, and `-goose` now declare
their own descriptions, and those are what `kanibako agent info` reads once the line is gone.

| agent | setup wrote | you now read |
|---|---|---|
| claude | `Claude Code` | `Claude Code` |
| codex | `OpenAI Codex CLI` | `Codex CLI` |
| goose | `Goose` | `Goose Harness` |
| any other | its plugin's `display_name` | its plugin's `label`, or the agent's own name |

The two that moved are the spec's own strings. If you had **changed** the line to something of your
own, set it as the key instead — which writes to the same file, under the same `self:` root:

```bash
kanibako agent set claude label="My Claude"
```

**What you see if you don't.** The launch refuses, by name, naming the file and the line — `name` is
not a declared key, and an undeclared entry in a settings file stops the command (see *An undeclared
key in a settings file now stops the command, and the cure is a hand-edit*). There is no
compatibility read and no grace period, and that is deliberate: an entry the keyspace does not
declare has no meaning to give the box, and carrying it through unread is the behavior the closed
keyspace replaced.

```
Error: the agent settings file for 'claude' carries 'name', which is not a settings key: 'name' is not a declared agent key of 'agent.claude' …
  Fix: remove `self.name` from <data>/agents/claude/agent.yaml (or correct the spelling), or clear every override with 'kanibako agent reset claude --all'.
```

⚑ **`kanibako agent info`, `show`, `list`, and `get` refuse such a file with the same message**
(see *"The `agent` verbs refuse an agent file with an undeclared key, as the launch does"*).
The error names the line to delete; `kanibako agent reset claude --all` also clears it, with every
other setting in the file.

**What else moves.**

- **`kanibako agent set/get/reset <agent> name` refuse by name, rc 1**, the way any other non-key
  does. The allowlist that kept `name` working is gone, and with it the last tail the `agent` verbs
  wrote by hand rather than through the shared setter.
- **`kanibako agent info` prints `Label:` where it printed `Name:`**, and `agent show` lists
  `label = …` where it listed `name = …`. Both now show the **resolved** value, in cascade order:
  the agent's own file, then the system file's `agent.<agent>.label`, then its `agent.default.label`,
  then the plugin's declaration — so the line names a key you can set. The plain-shell box
  (`agent info shell`) skips `agent.default.label`, as it skips every `agent.default` value: it
  reads its own file, then the system file's `agent.shell.label`, then the shipped
  `Command Line Shell (shell)` (spec §2d). ⚑ `kanibako agent get <agent>
  label` still reads the **stored** value and answers `(not set)` when you have set none; that is
  what `get` means at every noun.
- **`kanibako agent reset --all <agent>` clears every setting under `self:`.** It used to preserve
  `name`. Nothing there is exempt now, because nothing left under `self:` is anything but an
  override. A key beside `self:` is not a setting and is left for you to move or delete by hand.
- **A freshly generated agent file is empty** (`self: {}`). The one line it used to arrive with was
  `name`, and the file holds what you set and nothing else.

⚑ **The other two things spelled `name` are untouched.** `meta.agent.<agent>.name` is the agent's
store DIRECTORY, read-only and unrelated; `<box>` names and `--name` have nothing to do with either.

---

### 2.74 One installed agent is no longer picked for you

**Read this if you never chose a default agent** — if `kanibako start` has been working for you
without a `system.agent`, it stops working here.

**What changed.** When nothing named an agent — no `--agent`, no box or workset
`pref.system.agent`, no `system.agent` — the *installed-agent count* used to decide: exactly one
installed plugin was launched implicitly, and zero or two-or-more was an error. The count decides
nothing now. A launch nobody pointed at an agent refuses, rc 1, whatever is installed.

**What you must do.** Once, on each host:

```bash
kanibako setup            # or: kanibako setup --agent claude
```

Or name one per run, `kanibako start --agent claude`, or per box,
`kanibako box set pref.system.agent=claude`. `kanibako shell` is unaffected: it needs no agent and
still reaches the container.

**What you see if you don't.** One of two messages, and they are not the same message:

```
Error: No default agent is configured (system.agent is unset).
Choose one with:
  kanibako setup
Or name one for a single run with '--agent <name>'.
'kanibako shell' reaches the box's container without an agent.
```

```
Error: No default agent is set: system.agent is null (a blank value and '~' spell this too),
so an agent must be named explicitly.
Name one with '--agent <name>', or set this box's agent with:
  kanibako box set pref.system.agent=<name>
'kanibako shell' reaches the box's container without an agent.
```

The first means nothing has ever set `system.agent`. The second means a settings file set it to
null — *no default*, deliberately — so an agent must be named below it. ⚑ **Null is reachable by
typo:** kanibako reads `null`, `Null`, `NULL`, `None`, `~` **and a key left blank after its
colon** all as null, so `system.agent:` with nothing after it lands on the second message. `'None'`
and `none` are *strings*, so they ask for an agent of that name and fail as not installed — a
third message, meaning something else again.

🛑 **`pref.system.agent: null` does not give you a plain-shell box** — it is the second refusal
above. ⚑ **Nothing you could do in v1.7.2 stopped working here:** `pref.*` did not exist in v1.7.2
at all, so no released version ever reached a plain shell by writing `null`. That reading of `null`
was introduced during the 1.8.0 rc series and withdrawn before the release; the key still accepts
`null`, and it now means *no default is set*.

The plain-shell box is, as it was in v1.7.2, reached by NAMING the `shell` pseudo-agent:

```bash
kanibako start --agent shell                  # one run
kanibako box set pref.system.agent=shell   # this box, persistently
```

v1.7.2 spelled that second line `box.agent_name: no_agent`; the key was retired (see *Settings
keys renamed or retired*), and `pref.system.agent` is its replacement — the refusal a box carrying
the old key gets prints exactly that `box set` line, with your stored value in it. The `shell`
pseudo-agent is the name for this: it is what resolves today, and `kanibako shell` still reaches
any box's container without an agent.

⚑ **`kanibako setup`'s "skip" option asks you to confirm now however many agents are installed.** It
used to waive the confirmation at exactly one, because that one would have been picked implicitly.

---

### 2.75 `agent.default.run_args` reaches a launch, and a per-agent value replaces it

**Read this if you have ever set `run_args` at the system, workset, or box scope** — that is, by its
bare name (`kanibako system set run_args=…`) or in full (`agent.default.run_args`), rather than
against one agent. If you have only ever set it on an agent, with `kanibako agent set <agent>
run_args=…` or `agent.<agent>.run_args`, nothing here changes what your boxes do.

**What changed.** The any-agent default was settable and was displayed, and no launch read it. A
box took its `run_args` from the agent's own settings file and from nowhere else, so an
`agent.default.run_args` sat in your settings file being listed by `kanibako system show
--effective` as an override while every box started without it. It is read off the settings cascade
now, like every other agent setting.

**What to do:** run `kanibako system show --effective` — and the same at any workset or box where
you have set it — and look for a `run_args` line. Whatever it shows is what an agent without its own
value will now be started with. `kanibako system reset run_args` removes it if that is not what you
want. If you set it once, found it did nothing, and added the flags somewhere else instead — a shell
alias, a wrapper script, a per-agent `run_args` — remove one of the two, or the agent gets them
twice.

**A per-agent value REPLACES the default; it is not added to it.** This is the ordinary rule for an
agent setting (`agent.<agent>.<key>` falls back to `agent.default.<key>`, it does not extend it),
and it is the same rule `model` and `access` have always followed. An agent with its own `run_args`
is started with that list and nothing else, so flags you want it to share with the default appear
in both lists.

```yaml
# global/settings.yaml — every agent gets --verbose …
agent:
  default:
    run_args: ["--verbose"]
  claude:
    run_args: ["--debug"]        # … except claude, which gets --debug ALONE.
```

⚑ The agent's own settings file (`agents/<agent>/agent.yaml`) counts as the per-agent value and
replaces the default the same way. **This is how you opt ONE agent out of a default you set for
every agent:** write `run_args: []` into that agent's file — an explicit *no arguments* — or
`kanibako agent set <agent> run_args=""`. A file that has never mentioned `run_args` sets nothing
and lets the default through, and the two are kept apart everywhere: `kanibako agent get <agent>
run_args` answers with an empty line for the opt-out and `(not set)` for the untouched file.
⚑ Splitting and quoting are unchanged — see
**"A `run_args` stored as a string now takes effect"** above, which describes the whitespace
split and why an argument containing a space is written into the list by hand.

⚑ **And a `run_args` you set at a scope is now STORED as a list, whichever command you used.**
`kanibako system set run_args="--verbose --debug"` used to write that line into
`global/settings.yaml` verbatim, as one string, while `kanibako agent set <agent> run_args=…` wrote
a list of words into the agent's own file — one key with two shapes on disk. It is split once,
before storage, everywhere now, `pref.agent.<agent>.run_args` included, so the example above is what
a file the CLI wrote and a file you edited by hand both mean. Values already on disk are not
rewritten, and a string left in one is read as the same words it always was (see **"A
`run_args` stored as a string now takes effect"** above). A variable you named `run_args` is a
different thing and is not affected: `system.env.run_args` and `agent.default.env.run_args` hold a
value you chose, not a command line, and stay exactly as you typed them.

### 2.76 A variable named by both `env` and `secret_path` is refused

**What changed.** `<scope>.env.<VAR>` sets a variable to a value you write in a settings file.
`<scope>.secret_path.<VAR>` points at a host file and has the box read the variable out of it at
agent start, so the secret never passes through kanibako. They are different families with
different purposes, but they deliver to the same place: one environment variable inside the box.

Naming one variable with both used to start the box, and the `secret_path` value won:

```yaml
# a box settings file
box:
  env:
    OPENAI_API_KEY: sk-the-one-I-pasted-here
  secret_path:
    OPENAI_API_KEY: ~/.config/openai/token
```

**kanibako now refuses that launch and names both keys:**

```
Error: the environment variable 'OPENAI_API_KEY' is named by BOTH scalar families:
'box.env.OPENAI_API_KEY' holds a VALUE for it, and 'box.secret_path.OPENAI_API_KEY' points at a
host file the box exports it from. …
```

**Why.** The old outcome was not a rule, it was an accident of ordering: the `env` value reached
the container through podman's `-e`, and the shim that reads a mounted secret ran afterwards and
overwrote it. Nothing chose that, nothing documented it, and nothing would have told you if it
changed. So there is **no precedence between the two families at all** — not "the secret wins", not
"the nearer scope wins" — and a variable claimed by both is treated as what it is: two declarations
where one can only ever be discarded, and you were not told which.

**Every scope pairing is the same refusal.** `box.env.TOK` against `system.secret_path.TOK`
refuses exactly as `system.env.TOK` against `box.secret_path.TOK` does, and as two keys in one
file do. Refusing only some arrangements would be a precedence wearing a refusal's clothes.

**What you must do.** Keep **one** of the two keys and delete the other.

* Keep **`secret_path`** when the value is credential material — a token, a key, a password. That
  is what the family is for: the value stays in a `0600` host file, is mounted read-only, and is
  never read into kanibako, never written to a snapshot or a log, and never placed on the podman
  command line where `ps` can see it.
* Keep **`env`** when the value is ordinary configuration.

`kanibako box show --effective` resolves the same settings and reports the same refusal without
starting anything, so you can find these before a launch does.

**This cannot happen on a default install.** No variable kanibako or its agent plugins ship is
named by both families.

**⚑ One of the two keys may be one you never wrote — check your persona.** When a persona store
resolves a bearer-token pointer, it supplies that pointer as a live agent-scope key
(`agent.<agent>.secret_path.<VAR>`) at every launch; it is a resolution input rather than file
content, so grepping your settings files will not find it. Your own `env` key naming that same
variable — a token you pasted in as a plain value before the persona existed, typically — is this
refusal. The cure is to delete your `env` key and let the persona's pointer own the variable.
A persona can also supply a plain `env.<VAR>`; the mirror case is your own `secret_path` key naming
that variable, and there the cure runs the other way — drop the persona's variable from your
`secret_path` table, or rename one of the two.

**⚑ `-e VAR=VALUE` is not one of the two, and is unaffected.** The per-run flag is the `env`
family's command-line level, not a key, so it can never be half of this pair. A `-e` naming a
variable a `secret_path` also names is not refused, and the `-e` value wins for that launch (see
*`-e` beats a `secret_path` key*).

**Turning a token OFF is still one line and is not this refusal.** Writing
`secret_path.<VAR>: null` means "this endpoint needs no token" and declares no variable at all,
so it never contends with an `env` key of the same name.

### 2.77 `workset show --effective` exits 1 on a working set file it cannot resolve

**Read this if a script runs `kanibako workset show <ws> --effective` and checks its exit status.**

**What changed.** `--effective` now also prints the binding each `common` / `caches` / `seeded`
declaration derives, and producing that means resolving the working set's file the way a launch
would. That resolution is strict: an unknown `{$VAR}`, a reference to something that is not a key, or
a category table of the wrong shape stops it. Those files used to reach this view untouched — the
plain listing is a straight read of the YAML and expands nothing — so a working set whose binding
was sourced at `$NOPE/y` was never resolved at all: the view printed the scalar values it could
read and exited **0**. It now prints `Error: Unknown variable: {$NOPE}` and exits **1**.

It is not limited to working sets that use the abstract categories: the file is resolved before
kanibako knows whether there is anything to derive.

`kanibako workset share list <ws> --effective` resolves the same way. Both views read the base and
system settings files as well as the working set's, apply its `pref:` requests, and resolve its
`{workset.*}`, `{meta.workset.*}`, and `{meta.runtime.*}` references as a launch does. So they also exit
**1** on a `config:` table in the working set's settings file and on a `pref:` request a launch
refuses (a bare relative path, for one). `share list --effective` also exits **1** on an undeclared
key in the base or system file, which it used to list past; `show --effective` already stopped on
one, with the message a box gives. A share sourced at `{workset.auth.path}/notes` now lists
`<working set>/auth/notes`, where it listed `/notes`, and one sourced at `{meta.runtime.ws_root}/r`
lists `<working set>/r`, where it listed `/r`.

**What to do.** Nothing, if your working set files resolve — and if one of them does not, this is
the view telling you a launch in that working set would fail too. Fix the value it names.
`kanibako workset show <ws>` without `--effective` is unaffected and still prints the file as
written, so a script that only wants the stored content should drop the flag.

---

### 2.78 A standalone box's name keeps its project directory's case

**Read this if any standalone project directory has a capital letter in its name.** If they are
all lowercase, nothing here reaches you.

**What changed.** A standalone box is named `<kuid>_<leaf>`: a stable id, an underscore, and the
project directory's current basename. The leaf is re-derived at every command, which is what lets
a box keep its identity when you move the directory — and until now it was folded to lowercase on
the way through. It no longer is. The kuid half is still lowercase; the two halves are opposite
deliberately, because a leaf carries a name you chose and a kuid has one spelling of its own.

So a standalone box in `~/src/MyProject` reported `k3xy0_myproject` before and reports
`k3xy0_MyProject` from your first command on v1.8.0. Nothing on disk is renamed for you, and
nothing needs to be: names are compared without regard to case everywhere kanibako compares them,
so the `standalone:` row written under the old spelling is still found, and it is rewritten under
the new one the next time the box is registered.

**What to do — one `mv` per affected box, and only if it has channel messages you want to keep.**
A box's mailbox and its global share are directories *named for the box*, so on a case-sensitive
filesystem they do not follow the rename: the box gets a new, empty inbox and its old messages
stay where they were, at an address nothing now reads. Move each one to the new spelling before
your next launch:

```bash
# <data> is $XDG_DATA_HOME/kanibako, or whatever `config.data` points at if you moved it.
cd <data>/channels
mv mailboxes/__STANDALONE__/k3xy0_myproject mailboxes/__STANDALONE__/k3xy0_MyProject
mv share/__STANDALONE__/k3xy0_myproject     share/__STANDALONE__/k3xy0_MyProject
```

`kanibako box list` prints the new name; the old directory's name is that with the leaf
lowercased. On macOS and other case-insensitive filesystems the two paths are already the same
directory and there is nothing to move.

⚑ **Related, and it affects new boxes only.** A box name is now stored in the case you type it,
so `kanibako create --name Foo` makes a box called `Foo` rather than `foo`, and its directories
and container are named to match. A capital was unreachable in a box name before. Nothing new is
refused — `Foo` still collides with an existing `foo`, and the refusal names the stored spelling.
A fully-formed standalone `--name <kuid>_<leaf>` accepts a capital in the leaf too; its kuid half
is canonicalized to the kuid's one spelling — lowercased, with Crockford's input substitutions
applied (`o`→`0`, `i`/`l`→`1`), so `--name k3xyo_foo` is stored as `k3xy0_foo`.
The container for a standalone box is named from its PATH, not its name, so it is unaffected.

---

### 2.79 Every agent now gets the host's `TERM`, so a `TERM` key at another scope refuses

**Read this if you set `TERM` in any settings file.** For everyone else this section is a box that
finally knows what terminal it is in, and there is nothing to do.

**What changed.** Kanibako declared a terminal type for the plain-shell box and for nothing else, so
an agent box ran with whatever `TERM` its image happened to set — usually `xterm` or nothing at all,
whatever your terminal actually was. **`agent.default.env.TERM` is now a declared default whose
value is `{$TERM}`**, the host's own terminal type, and every agent inherits it. An empty or unset
host `TERM` resolves to `xterm`, so a box always receives one.

**A `TERM` that is set is passed through exactly as written and is never checked.** Whether the
value names a terminal your box's image knows is a question about that image's terminfo database,
which kanibako cannot see from the host. If a box gets a degraded terminal, set the key to a
terminal the image does have — `xterm-256color` and `screen-256color` are safe nearly everywhere.

**Overriding it for one agent costs one key, and the others are unaffected.** The agent tier is
overlaid one variable at a time, so a value on a single agent replaces the default for that agent
alone:

```bash
kanibako system set agent.claude.env.TERM=xterm-256color
```

To change it for every agent, write kanibako's own key in a nearer file — that is the ordinary
cascade, not a contest:

```bash
kanibako system set agent.default.env.TERM=xterm-256color
```

A plain-shell box inherits it too (spec §2d, "Pseudo-agent(s)"). To change it for plain-shell
boxes alone, set `agent.shell.env.TERM`.

**⚑ A `TERM` key at any OTHER scope now refuses the launch.** Because kanibako's declaration sits at
agent scope, `box.env.TERM`, `workset.env.TERM`, and `system.env.TERM` are each a *second* scope
naming one variable, which is the contested slot *An environment variable may be declared at ONE
scope only* refuses — and the message names kanibako's key alongside yours:

```
Error: the environment variable 'TERM' is claimed by two keys: 'agent.default.env.TERM' at the
'agent' scope already holds it, and 'box.env.TERM' at the 'box' scope names it again. …
```

**The cure is a re-spelling, not a move.** Put the value on an agent-scope key and delete yours:

```bash
kanibako box reset <box> box.env.TERM
kanibako system set agent.default.env.TERM=<your value>
```

A `TERM` that varies per box has no agent-scope spelling, because the agent tier is not per box. If
that is what you had, keep the value on the box by resetting kanibako's key for the agent that box
runs — `kanibako system set --null agent.<agent>.env.TERM` — which frees the variable for your
`box.env.TERM` to own.

**Where it lives.** The declaration is one line in kanibako's packaged `core-defaults.yaml`, under
its `env:` section, beside `COLORTERM` (see *`COLORTERM` passes your host's value through, and is
absent when your host sets none*). That file ships inside the package and an upgrade replaces it, so
it is not a configuration surface: the settings keys above are how you override the value.

### 2.80 A list or a map at `env.<VAR>` or `secret_path.<VAR>` is refused instead of coerced

**Read this if a settings file of yours holds more than one value under either key.** The CLI
cannot write such a value — `kanibako system set` takes a single scalar — so this only reaches you
if you wrote it by hand.

**What changed.** Both families hold **one scalar**: an environment variable is a string, and a
`secret_path` is one host path. v1.7.x took whatever YAML held there and ran it through Python's
`str()`, which produced a Python *repr* and delivered it:

```yaml
# a box settings file — v1.7.x accepted this
box:
  env:
    FOO:
      - --x
      - --w
  secret_path:
    TOKEN:
      - ~/.config/a/token
      - ~/.config/b/token
```

```
# v1.7.x — inside the box
$ echo $FOO
['--x', '--w']
```

The `secret_path` half failed differently: kanibako stats every host source before it builds a
mount, and the repr is not a path that exists, so the entry was dropped with a warning naming it —
`secret_path: token file not found at ['~/.config/a/token', '~/.config/b/token']; TOKEN unset
(agent may fail auth)`. You were told, but what you were told was that a file was missing, when the
real fault was that the key held a list at all. The variable never reached the box.

**v1.8.0 refuses both, names the key, and says what the value has to be:**

```
Error: box.env.FOO holds a list; the env.<VAR> family is SCALAR (spec §2a) and an environment
variable is a STRING. Its value is never coerced into a string nor shell-split, so write ONE
quoted value - 'x y' is one variable holding two words, not two values.
```

The refusal runs at the launch, and `kanibako system get box.env.FOO` reports it too rather than
printing the repr back at you.

**What you must do.** Write one value per key:

```yaml
box:
  env:
    FOO: "--x --w"        # ONE variable holding two words
  secret_path:
    TOKEN: ~/.config/a/token
    OTHER_TOKEN: ~/.config/b/token   # a second secret is a second key
```

⚑ **A variable is never shell-split.** `FOO="--x --w"` reaches the box as that one string, exactly
as `export FOO='--x --w'` would in your own shell — kanibako does not turn it into an argument
list, and there is no spelling of this key that does.

⚑ **Scalars are untouched.** A number, a `true`, an empty string, and a `null` reset all behave as
they did; only a list or a map is refused.

---

### 2.81 An agent's store directory and cascade slot are its name in lowercase

**Read this if an agent plugin you have installed declares a name with a capital letter in it.**
Every agent kanibako publishes — `claude`, `codex`, `goose` — declares a lowercase name, and a
lowercase name is already its own node, so a stock install has nothing to do here. Check yours:

```bash
ls <data>/agents/    # <data> is $XDG_DATA_HOME/kanibako, or whatever `config.data` points at
```

Anything there with a capital in it is affected. The plain-shell slot (`shell`) is kanibako's
own and is lowercase.

**What changed.** An agent has two spellings and v1.7.x had only one. Its **name** is what the
plugin calls itself and keeps that plugin's case; its **node** is the spelling kanibako builds
things out of — the `agent.<agent>.*` cascade slot, and the `<data>/agents/<agent>/` store
directory beneath it — and the node is **always lowercase**. A plugin declaring `Kirobo` therefore
keeps the name `Kirobo` while its node, its slot, and its store are `kirobo`.

Two things follow, and one of them is why a capital was worth fixing rather than allowing: a plugin
called `Shell` wrote `<data>/agents/Shell/`, which on macOS *is* `<data>/agents/shell/` — the
reserved plain-shell pseudo-agent's own store, shared by accident. And `--agent Kirobo` was refused
with *"Agent 'Kirobo' is not installed"* when `kirobo` was the installed spelling, or the reverse.
Agent names are now matched **without regard to case**, so either spelling reaches the plugin.

**What to do — one `mv`, then re-spell the agent wherever you wrote it.** Nothing is renamed for
you.

1. **Move the store directory to the lowercase name**, before your next launch. Everything inside
   it — the agent settings file, the shared common directory, the caches — moves with it and needs
   no edit:

   ```bash
   cd <data>/agents
   mv Kirobo kirobo
   ```

   On macOS and other case-insensitive filesystems the two paths are already one directory and
   there is nothing to move. If kanibako has already created an empty `kirobo` beside your
   `Kirobo`, move the contents across and delete the empty one. If the lowercase directory is the
   one in use and the capitalized one is a stray — a `<data>/agents/Claude/` beside
   `<data>/agents/claude/`, left by a `system set agent.Claude.…` before this release — do not
   `mv` it, which would nest it inside the lowercase one: nothing ever read those values, so set
   them again and delete the capitalized directory.

2. **Re-spell every settings key that names the agent.** A capitalized node in a settings file —
   `agent: {Kirobo: …}` in the system settings file (`<data>/global/settings.yaml` unless
   `config.settings` moves it), or `pref: {agent: {Kirobo: …}}` in a working set's or box's file —
   is read as the lowercase node, and every command that reads the file warns, naming the file and
   both spellings. That is short-term relief, not a second spelling: rename the key in the file,
   by hand. A file that spells one node both ways (`Kirobo:` beside `kirobo:`) is refused, naming
   both, until you keep one. A key you type folds the same way and warns the same way, so
   `kanibako system set agent.Kirobo.model=…` writes the `kirobo` node's value, which lives in its
   own settings file (`<data>/agents/kirobo/agent.yaml`), not in `<data>/global/settings.yaml`.

3. **Re-spell the agent inside any reference you wrote as a VALUE**, not just in the keys. A
   `{meta.agent.Kirobo.path}` or a `{agent.Kirobo.<key>}` on the right-hand side of a setting is a
   key path too, and the `set` above does not reach one. 🛑 **This is the step with no error to
   warn you:** a reference naming a spelling nothing declares is *dangling*, and a dangling
   reference embedded in a value renders as an empty string rather than failing — so a bind whose
   source read `{meta.agent.Kirobo.path}/caches` becomes a bind of the wrong directory and nothing
   is reported. Search for the old spelling anywhere in your settings files, both sides of the
   colon:

   ```bash
   grep -rn Kirobo <data>/global/settings.yaml <workset root>/workset.yaml <box>/box.yaml
   ```

⚑ **The selection key needs no edit.** `system.agent` and the `pref.system.agent` in a box's file
hold a *name*, not a node, and a name is matched without regard to case — so a stored `Kirobo`
still selects the plugin and is resolved to the `kirobo` node on the way to the launch. The same
goes for `--agent` and for `kanibako setup --agent`: either spelling reaches the plugin.

⚑ **The agent NAME folds quietly; a KEY folds with a warning.** `kanibako agent show Kirobo`
names an agent and reaches the `kirobo` node without comment. `agent.Kirobo.model`, typed or
stored, is a key and is spelled wrong: it reaches the `kirobo` node too, with the warning step 2
describes, which is why step 2 edits the files.

⚑ **Nothing about a box, a working set, or a persona changed here.** Their names have no
name/node split: the case you typed is the case that is stored, which is *A standalone box's name
keeps its project directory's case*.

---

### 2.82 The plain-shell store is `<data>/agents/shell/`, and `{$AGENT}` in a plain-shell box is `shell`

**Read this if you ever edited `<data>/agents/general/agent.yaml` or `<data>/agents/no_agent/agent.yaml` by
hand, or if anything you run inside a plain-shell box reads `{$AGENT}`.** A stock install has
one thing to do: nothing breaks on its own, but the old directories are left behind and can
be deleted once you have moved your edits.

**What changed.** The plain-shell box used to resolve under a template slot called `general`
that the keyspace never declared, with a second spelling — the `no_agent` target — beside it
for the same condition. Both were words for one role, and neither was a real settings node.
The slot is now the `shell` pseudo-agent (spec §2d, "Pseudo-agent(s)"): a declared node, so
`agent.shell.*` resolves. It states four keys of its own and inherits `agent.default` for the
rest (below). Concretely: the per-agent
settings file for a plain-shell box lives at `<data>/agents/shell/agent.yaml` (`<data>` is
`$XDG_DATA_HOME/kanibako`, or whatever `config.data` points at), and `{$AGENT}` inside a
plain-shell box is now `shell`, not `general`.

**What to do — move your edits by hand, then delete the old directories.** Nothing is
renamed for you (clean break — no migration code, no symlink, no fallback read):

```bash
mv <data>/agents/general/agent.yaml <data>/agents/shell/agent.yaml      # if you edited the general slot's file
mv <data>/agents/no_agent/agent.yaml <data>/agents/shell/agent.yaml     # if you edited the no_agent target's file
cd <data>/agents && rmdir general/template no_agent/template general no_agent 2>/dev/null || true   # empty once agent.yaml and any template/ content have moved; absent dirs are fine
```

If you edited both files, merge them by hand first: they were two spellings of one box's
settings, and the survivor holds the union. If you edited neither, there is nothing to move,
and the two old directories can simply be deleted. `kanibako setup` creates the
`<data>/agents/shell/` store with its `canon/` and `template/` directories, but no `agent.yaml`.

**Template files for a plain-shell box.** In v1.7.2 a new plain-shell box was also seeded from
`<data>/agents/general/template/` (or `<data>/agents/no_agent/template/`), if you had created one.
It no longer is, and by default `<data>/agents/shell/template/` does not take its place: the
`shell` pseudo-agent's template key `agent.shell.template` defaults to `<None>` (spec §2d), and a
template layer whose source is `<None>` is skipped. A new plain-shell box is seeded from the
system template and, for a box in a workset, that workset's template.

To keep the files for plain-shell boxes only — the faithful equivalent of the old directory —
move them into the shell store and point `agent.shell.template` at it:

```bash
mkdir -p <data>/agents/shell/template/box/home
cp -a <data>/agents/general/template/. <data>/agents/shell/template/box/home/
kanibako system set agent.shell.template={config.agents}/shell/template
```

The `set` writes the key to the system settings file, `<data>/global/settings.yaml`:

```yaml
# <data>/global/settings.yaml
agent:
  shell:
    template: "{config.agents}/shell/template"
```

Or move them to a template every box reads. The system template seeds EVERY new box, whatever
agent it runs; a workset's template seeds that workset's boxes:

```bash
# every new box gets these:
mkdir -p <data>/global/template/box/home
cp -a <data>/agents/general/template/. <data>/global/template/box/home/
# or, that workset's boxes only:
mkdir -p <workset root>/template/box/home
cp -a <data>/agents/general/template/. <workset root>/template/box/home/
```

Use `no_agent` in place of `general` if that is where your files are. Once they are copied,
empty the old `template/` directory and re-run the `rmdir` line above. Boxes that already exist
keep the home they were seeded with.

**A plain-shell box inherits `agent.default`, except four keys.** As in v1.7.2, a plain-shell
box reads every `agent.default` value — core's and the ones in your settings files — wherever
the `shell` tier sets nothing itself; it never reads a plugin's value (spec §2d,
"Pseudo-agent(s)"). That covers `bootstrap`, `access`, `allow_helpers`, `endpoint`, `run_args`,
`transform`, `transform_settings`, `canon`, and every `agent.default` category entry (`bindings`,
`caches`, `seeded`, `synced`, `masks`, `env`, `secret_path`, `common`). The shell tier states
four keys of its own, and these do not follow `agent.default`:

| Key | Plain-shell value |
|---|---|
| `agent.shell.label` | `Command Line Shell (shell)` |
| `agent.shell.model` | `<None>` |
| `agent.shell.continue_mode` | `<None>` |
| `agent.shell.template` | `<None>` (see "Template files for a plain-shell box", above) |

**What changed from v1.7.2:** an `agent.default.model` or `agent.default.continue_mode` you set no
longer reaches a plain-shell box. To give one to plain-shell boxes, set the shell's own key:

```bash
kanibako system set agent.shell.model=<value>
```

To keep any other `agent.default` value away from plain-shell boxes, set the shell's own key the
same way, for example `kanibako system set agent.shell.bootstrap=tmux`. The command writes
`agent.shell.bootstrap` into `<data>/global/settings.yaml`, and `agent.shell` outranks
`agent.default` wherever each is written.

**A plain-shell box's handbook chapter is `<data>/agents/shell/canon/handbook/`.** Like every
agent's, its canon is its own store. `kanibako setup` stamps kanibako's chapter there once, and
never into an existing `canon/`. Files you placed in the shared `<data>/agents/default/canon/`
stop reaching plain-shell boxes too; move them as described in *The canon books — where your
instruction files now live*, into `<data>/agents/shell/canon/handbook/`.

**`kanibako shell --persistent` and `kanibako start --entrypoint` follow the box's own agent.**
These launches run no agent program. In v1.7.2 they read the plain-shell slot's settings and then
`agent.default.bootstrap`, so a bootstrap set for the box's agent, such as
`agent.claude.bootstrap`, did not apply to them. They now use the box's agent's value, the one
`kanibako start` already uses to decide whether a launch is persistent. If that agent's bootstrap
is `none`, `kanibako shell --persistent` at its box is now refused, as
`kanibako start --persistent` already was.

⚑ **Check anything inside a plain-shell box that branches on `{$AGENT}`.** A script testing
`{$AGENT} = general` now takes the wrong arm. The value is `shell`.

**Selecting the plain-shell box by name.** `--agent no_agent` is now `--agent shell`, and
`pref.system.agent: no_agent` / `system.agent: no_agent` in a settings file is
`pref.system.agent: shell` / `system.agent: shell`. The old spelling is not translated —
it fails the installed-set lookup, because nothing by that name is registered anymore.
Re-spell it wherever you wrote it:

```bash
grep -rn no_agent <data>/global/settings.yaml <workset root>/workset.yaml <box>/box.yaml
```

### 2.83 The `code --remote` wrapper moved from the data store to the cache root

**Read this if you use `kanibako code --remote`.** The generated `podman-dispatch` wrapper that VS
Code's `dev.containers.dockerPath` points at moved from `$XDG_DATA_HOME/kanibako/vscode-remote/bin/`
to `{system.cache}/vscode-remote/bin/` (default `$XDG_CACHE_HOME/kanibako/vscode-remote/bin/`). This
applies to every install, whatever `config.data` says.

**What changed.** The wrapper is regenerable output — `kanibako code --remote` rewrites it on every
run — so it now lives in the cache root, and repointing `system.cache` moves it. It used to sit in
the data store, at a path built from `$XDG_DATA_HOME` plus a hardcoded `kanibako`.

**How a user notices.** The first `kanibako code --remote` after the upgrade finds `dockerPath`
naming the old file and asks, y/N, to point it at the new one.

**What you must do.** Run `kanibako code --remote` once, against any remote — one wrapper and one
`dockerPath` serve them all — and accept the `dockerPath` update. Then delete
`$XDG_DATA_HOME/kanibako/vscode-remote/`; nothing reads it.

**If your VS Code `settings.json` contains comments or trailing commas** — JSONC, and common — the
command will not rewrite it, because doing so would drop your comments. It prints the exact
`"dev.containers.dockerPath"` line to paste and exits `1` **before** regenerating the wrapper, so
neither half has happened: paste the line yourself, then re-run the command to get the wrapper.
Nothing is modified or lost in the refusal. The same happens if the file cannot be read, if you
decline the prompt, or if you run this without a terminal (the update is a y/N prompt).

### 2.84 `box duplicate --to` takes the mode names: `primary`, `named`, `standalone`

**Read this if you script `kanibako box duplicate --to`.** The three values `--to` accepts are now
the box modes' own names. Two of them changed:

| v1.7.2 | v1.8.0 |
|--------|--------|
| `--to default` | `--to primary` |
| `--to workset` | `--to named` |
| `--to standalone` | `--to standalone` (unchanged) |

**What changed.** `--to` used to take `default` and `workset`, which are not modes: the modes are
`primary`, `named`, and `standalone`, and `named` is the mode of a box that belongs to a workset.
The destination for `--to named` is still chosen with `--workset <ws>`, as before.

**What you must do.** Re-spell the value wherever you wrote it. The old spellings are not
translated: `--to default` and `--to workset` fail at argument parsing, exit `2`, and the error
lists the three valid choices. `box convert` and `box move` are not affected: neither has `--to`,
and their `--default`, `--standalone`, and `--workset <ws>` flags are unchanged.

### 2.85 The host helper socket name is measured in bytes

**Read this only if a host-side script builds the helper socket path under `$XDG_RUNTIME_DIR/kanibako/`
itself.** The socket is `helper.sock` in a directory named `<box>-<workset>` when the socket's full
path is under 104 UTF-8 bytes; otherwise the directory is named with the first 16 hex characters of
SHA-256 over `<box>-<workset>` (see *A persistent box has helpers, and the helper socket moved into
`~/.kanibako/state/hub/`*). Before, the path was measured in characters, so a box name with non-ASCII letters whose
path was under 104 characters but 104 bytes or longer kept the plain name, and at 108 bytes or
more the helper hub then failed to start.

**What you must do.** Nothing inside a box: the socket is recreated at every launch, in the directory
mounted at `~/.kanibako/state/hub/`. A host script that computes the path must measure it
in bytes.

### 2.86 A `bootstrap` of `null` or `""` means no bootstrap program

**Read this if any of your settings gives `bootstrap` the value `null` or `""`** — at any scope:
`agent.default.bootstrap` or `agent.<agent>.bootstrap` in `<data>/global/settings.yaml`, the
`bootstrap` line of an agent's own `<data>/agents/<agent>/agent.yaml`, or a box's or a workset's
`pref.agent.<agent>.bootstrap`. A `null` written by `--null` counts.

**What changed.** In v1.7.2 a `bootstrap` of `null` or `""` fell back to `tmux`, as if the key were
not set. Both are now values — spec §2h keeps `""` distinct from unset — and both mean no
bootstrap program, exactly like `bootstrap: none`: the box runs in the foreground and ends with its
terminal, and `--persistent`, `--detach`, and the background start that `kanibako code` performs are
refused. The refusal names the setting that gave the value — the agent's own key,
`agent.default.bootstrap`, or a box's or a workset's pref of either, named with its file — and how
to give the agent a program. A `null` or `""` on `agent.default.bootstrap` reaches every agent
that does not supply its own, plain-shell boxes included (see *The plain-shell store is
`<data>/agents/shell/`, and `{$AGENT}` in a plain-shell box is `shell`*).

**What to do.** Find the line, then delete it (the default `tmux` answers again unless another
setting names a value) or give the agent a program. For a line in `<data>/global/settings.yaml` or
an agent's own file, the `kanibako system set` command below does that: it writes
`<data>/agents/<agent>/agent.yaml`, which also outranks any `agent.default.bootstrap`. A
`pref.agent.<agent>.bootstrap` in `<box>/box.yaml` or `<workset>/workset.yaml` outranks that file,
so edit that pref where it is written:

```bash
grep -rn 'bootstrap' <data>/global/settings.yaml <data>/agents/*/agent.yaml <box>/box.yaml <workset>/workset.yaml
kanibako system set agent.<agent>.bootstrap=tmux
```

If you meant foreground-only on purpose, `none` says so and behaves the same.

### 2.87 A config file that is one value or a list is refused instead of read as empty

**Read this if a command stops with `the config file <path> is a single value, not a mapping of
keys` or `… is a list, not a mapping of keys`.** kanibako never writes such a file, so it only
reaches you through a hand edit.

**What changed.** Every kanibako config file holds keys at its top level. v1.7.2 and v1.8.0-rc2
read a file whose whole content was one value (`hello`) or a list (lines starting `- `) as if it
were empty, so nothing in it took effect and nothing said so. It is now refused, naming the file.
An empty file, or one holding only comments, is still read as empty.

**What to do.** Open the named file. Write what you meant as keys in their tables, or delete the
file if it holds nothing you need.

This includes a workset's own `<workset root>/workset.yaml`: every command that reads it now
refuses, `box list` warns and skips that workset, and `workset rm --purge --force` still removes it.

### 2.88 `box move`, `convert`, `duplicate`, and `extract` copy a symlink as a symlink

**Read this if a box's workspace, home, vault, or data holds symlinks and you move, convert,
duplicate, archive and extract it, or restore a vault snapshot.**

**What changed.** In v1.7.2 these copies followed each link: the copy got the linked file's or
directory's contents in place of the link. Now the link itself is copied, with exactly the text it
had, and a linked directory is never entered. That holds for `box move`, `box convert`,
`box duplicate`, `box extract`, and `box vault restore`, and for a vault snapshot that falls back to
a plain copy because `rsync` is missing or failed. A dangling link is copied like any other, so it
no longer aborts a move or convert. `box extract` now accepts an archive holding an absolute link
or one leading out of the archive, which it used to refuse whole with `Error: Failed to extract
archive`; a hard link leading out of the archive is still refused.

**What to check.**

- **A link you relied on being copied as its target's contents is now a link.** If the box needs
  the contents, copy them in yourself (`cp -rL <link> <dest>` copies what a link points at).
- **A relative link that leads out of the copied tree keeps its text**, so it is read from the new
  location. Check that it still points where you mean after a move or convert. A link that is
  itself the source of one of the box's bind mounts is the exception: its text is rewritten to
  reach the same host path, unless a `Note:` says the box's settings did not resolve.
- **A duplicate shares what an absolute link points at with its source.** Editing through the link
  in either box changes the same file.
- **`box duplicate --force` onto an existing directory no longer writes through a link already
  there, or copies a file into a directory of the same name.** A link from the source now
  replaces an existing file or link of its name, but never an existing directory. The duplicate
  copies everything else, then stops with `Error: Could not copy the workspace <src> to <dst>; …`,
  names the entries it could not copy, and exits `1`. Clear what is in the way at the destination
  and run it again.

### 2.89 A `workset.logs` of `null` means no logs

**Read this if a `<workset>/workset.yaml` sets `workset.logs` to `null`** — the primary
workset's, a named workset's, or a standalone box's root file. A `null` written by `--null` counts.

**What changed.** In v1.8.0-rc2 a `null` `workset.logs` was read as if the key were not set: the
logs went to the default directory (`<workset>/logs/`, or `<project>/box_data/` for a standalone box) and
the box got its `~/.kanibako/state/helpers.jsonl` mount. `null` is now a value that names no
directory. The helper hub keeps no message log, the box gets no `helpers.jsonl` mount, the
credentials watcher's output is discarded, and `box rm --purge`, `box purge`, and
`workset disconnect --remove-files` have no box logs to delete. The helper socket is still
mounted. An empty `workset.logs` (`""`) still takes the default directory, as before. The
`helpers.jsonl` mount is one of kanibako's own binds, so each launch warns that it is left out
until its entry is `null` as well (see *One of kanibako's own binds warns when only its entry or
only its source is `null`*).

**What to do.** If you want the logs, delete the `logs:` line (the default directory answers
again) or give it a path. Logs already written to the default directory stay there; delete them
yourself if you no longer want them. If you want no logs, set the entry `null` as well, in the
same file or in `<box>/box.yaml`, and the warning stops:

```yaml
box:
  bindings:
    ro:
      ~/.kanibako/state/helpers.jsonl: null
```

### 2.90 An agent plugin's own default beats `agent.default`

**Read this if a settings file sets `agent.default.transform` or `agent.default.label`** and you
expect it to reach claude, codex, or goose.

**What changed.** In v1.8.0-rc2 a plugin's declared default sat at the `agent.default` tier, under
your settings, so your `agent.default.transform` replaced claude's `tweakcc`. The plugin's default
now sits at its own agent's tier, `agent.<agent>.<key>`, and that tier answers before
`agent.default` does. So a key the plugin sets a default for ignores your `agent.default.<key>` for
that agent: `transform` for claude, and `label`, which is new since v1.8.0-rc2, for all three
shipped agents. Upgrading from v1.7.2 changes nothing here for the shipped agents, which declared
neither key then; only a third-party plugin's own defaults move above `agent.default`. The order, lowest first: kanibako's `agent.default` default, your `agent.default` setting,
the plugin's default, your `agent.<agent>` setting. `agent.default.<key>` still reaches every agent
whose plugin sets no default for that key, which for the shipped agents includes `model` and
`endpoint`.

**What to do.** Set the value per agent: `kanibako agent set claude transform=<name>`, or
`agent.<agent>.<key>` in the system settings file.

### 2.91 A `null` setting inside a bind's source leaves the bind out instead of mounting a host path

**Read this if a settings file embeds a reference inside a longer path** (`@<key>/<more>`, or
`@{<key>}` followed by more text) and the key it names is `null`: set with `--null`, written as
`null`, or `<None>` by declaration, as a standalone box's `workset.auth.path` and
`workset.template` are, as `box.shell` is when unset, and as the primary workset's
`workset.workspaces` is when that workset sets none.

**What changed.** In v1.7.2 and v1.8.0-rc2 the `null` rendered as an empty string, so the path
became one under the host's root: `@workset.auth.path/x` in a standalone box was the host
directory `/x`, and `workset.vault_ro: null` in a primary or named workset made the vault source
`/<box>`. Such a value is now `null` as a whole:

- A `bindings`, `caches`, `common`, `synced`, or `seeded` entry with that source is left out. A
  source that is exactly one reference to a `null` key is left out too; before, it stopped the
  launch with `… is NoneType, expected a BindEntry …`. A binding you added is left out silently;
  one of kanibako's own may warn (see *One of kanibako's own binds warns when only its entry or
  only its source is `null`*).
- A destination that references such a key refuses the launch and names the destination,
  except in a `seeded` entry, where the layer is skipped.
- A `secret_path` whose value embeds one is left out, so the box starts without that secret.
  Before, the secret's host path was the one under `/` (`/tok` for `@workset.auth.path/tok`).
  Each launch warns once, naming the `secret_path` key, the `null` key it refers to, and the file
  that set the `null` (or kanibako's defaults for this box, as for a standalone box's
  `workset.auth.path`).
- An `env` variable whose value embeds one is left out of the box.

A reference to a key that has no value at all is unchanged: it still renders as an empty string.
In v1.7.2 and v1.8.0-rc2, `@box.image`, `@box.share_images`, `@box.enable_vault`, and `@box.shell`
rendered as an empty string at launch unless a settings file set them; they now resolve to their
declared defaults, so `{box.shell}/<path>` is `null` and its bind is left out.

**What to do.** Decide what you meant for each bind:

- **You want the mount.** Set the key it references to a path, or write the source as a literal
  path.
- **You want no mount.** Leave the key `null`. For one of kanibako's own binds, also set its entry
  `null` (see *One of kanibako's own binds warns when only its entry or only its source is
  `null`*).
- **You want no secret.** Set the `secret_path` entry itself `null`; that is silent.

```bash
grep -rn '@[a-z{]' <data>/global/settings.yaml <data>/agents/*/agent.yaml <box>/box.yaml <workset>/workset.yaml
```

### 2.92 One of kanibako's own binds warns when only its entry or only its source is `null`

**Read this if a launch warns `The standard bind …`**, or if a settings file sets to `null` a key
that one of kanibako's own binds reads (such as `workset.vault_ro`, `workset.logs`, or a
`system.channels.*` or `workset.channels.*` key), an entry of such a bind, or a whole
`bindings.ro` or `bindings.rw` arm. kanibako's own binds are the workspace, vault, channel, canon
handbook, helper-log, and shared-image binds, and a plugin's binds.

**What changed.** Such a bind is left out silently only when its entry and its source key are both
`null` (keyspec §2a). In v1.8.0-rc2 a `null` entry alone left the bind out with no message, and a
`null` source key alone stopped the launch, mounted a host path, or was read as unset (see *A `null`
setting inside a bind's source leaves the bind out instead of mounting a host path* and *A
`workset.logs` of `null` means no logs*). Now the bind is left out and
each launch warns once, naming the entry, the source key, and the file that set the `null`. A whole
arm set `null` counts as each of its entries set `null`. A `null` that kanibako's own defaults
supply does not warn, and neither does a binding you added yourself.

The warning names an entry as `box.bindings.ro[<dest>]`, and so does every other place kanibako
names a bind, `masks`, `caches`, `common`, `seeded`, or `synced` entry: the rows of `box show`,
`workset show`, and `system show` (a `pref.*` request's entries included), the `--effective`
blocks and their `binding_derivations.*` lines, `workset share list --effective`, the refusals of
an entry that is not a bind and of two declarations at one destination, and every
`declared by '…'` clause. v1.8.0-rc2 wrote `box.bindings.ro.<dest>`, which is not a key. A script
that reads these outputs must match the bracket; the key you pass to `get` and `set` is unchanged.

**What to do.** Set the other half `null` too. For `workset.vault_ro: null`, in the same workset
file or in `<box>/box.yaml`:

```yaml
box:
  bindings:
    ro:
      ~/vault/ro: null
```

If you meant to keep the bind, remove the `null` instead.

### 2.93 A `workset.boxes` of `null` is refused

**Read this if a `<workset>/workset.yaml` sets `workset.boxes` to `null`** — the primary
workset's, a named workset's, or a standalone box's root file. A `null` written by `--null` in
v1.8.0-rc2 counts; `set --null workset.boxes` now refuses at the door with exit 1 and writes
nothing.

A stored `workset.registry`, `null` or not, is refused on its own terms: see *The workset registry is a fixed file, and a standalone box is marked in it*.

**What changed.** In v1.8.0-rc2 a `null` `workset.boxes` was read as if the key were not set, so
`workset connect` put the box under the default directory (`<workset>/boxes/`), while starting
the box refused. A box store is not optional, so `null` now stops every command that resolves
it, with exit 1 and a message that names the key and the file. For the primary workset that
includes `box create` and `box list`.

**What to do.** Delete the `boxes:` line to use the default directory, or set `workset.boxes` to
the directory you want. A box that v1.8.0-rc2 connected while the `null` was set lives under
`<workset>/boxes/`, so deleting the line finds it again.

### 2.94 A `workset.workspaces` of `null` refuses to create a workspace or launch a box in it

**Read this if a `<workset>/workset.yaml` sets `workset.workspaces` to `null`** — a named
workset's, or a standalone box's root file. A `null` written by `--null` counts.

**What changed.** In v1.8.0-rc2 a `null` `workset.workspaces` was read as if the key were not
set, so every command that creates a workspace put it under the default directory
(`<workset>/workspaces/`, or `<root>/workspace/` for a standalone box). A `null` means the working
set has no workspace directory, so those commands now stop with exit 1, before changing anything,
and name the key and the file:

- `workset connect` of a directory inside the working set;
- `box convert --workset <ws> --move`, and a `box move` or `box convert` (a `--name` rename
  included) that lands inside the working set;
- `box duplicate --to named`, with or without `--bare`;
- where the directory's own `<dir>/workset.yaml` already has the `null`: `box create
  --standalone`, `box duplicate --to standalone` without `--bare`, and `box convert --standalone`.

`workset connect` of a directory outside the working set still works; it no longer creates the
`workspaces/<name>` link.

A launch stops too. v1.8.0-rc2 started such a box with the default workspace directory mounted at
`~/workspace`; every box mounts its workspace there, so a box whose workspace comes from a `null`
`workset.workspaces` now refuses to start (`start`, `shell`, `code`, and `agent reauth` when it
opens the box to log in), with exit 1, before changing anything, naming the box, the key, and the
file. That covers a standalone box, and a box inside a named working set. A box connected from a
directory outside the working set still starts, and so does a box in the primary working set.

A standalone box under the `null` has no workspace, and kanibako no longer names one for it.
v1.8.0-rc2 showed the default `<root>/workspace` as its workspace; now `box info` shows
`Project: <None>`, `box show --effective` lists no `~/workspace` bind, and `box move`,
`box remap`, and `box convert` of the box stop with exit 1, naming the key and the file.

**What to do.** To create the workspace, delete the `workspaces:` line to use the default
directory, or set `workset.workspaces` to the directory you want. To keep the `null` in a named
working set, connect a directory outside it instead. A workspace that v1.8.0-rc2 created while the `null`
was set is still under `<workset>/workspaces/`; to start its box again, delete the `workspaces:` line.

### A box under a repointed `workset.workspaces` directory is part of its working set

**Read this if a working set's `workset.workspaces` points outside its root, or a
`workspaces/<name>` entry is a symlink.**

**What changed.** If `workset.workspaces` points outside the working set's root, boxes there count
as members, the same as boxes under `<root>/workspaces`. Moving one to another working set now
needs `--move`, and converting one to primary or standalone in place is refused.

**What to do.** Use `box convert … --move <path>`.

### A destination inside a workset must be the box's own `workspaces/<name>`

**Read this if a `box move`, `box convert --move <path>`, or `box remap` now stops with
`Refusing to record <path> for a workset member`.**

**What changed.** Inside the workset the box joins, the only path it can live at is
`workspaces/<name>` (under `workset.workspaces` if you repointed it). The refusal names the path you
gave and that path, and tells you the command to run.

**What to do.** To move the box into the workset, run `box convert <box> --workset <ws> --move`
(bare) or `box move <box> <ws>/workspaces/<name> --workset <ws>`. To keep the files where you named,
choose a path outside the workset. If you moved the files by hand, put them at `workspaces/<name>`
and `remap` there. `--force` does not override this. If the box already lives at `workspaces/<name>`, the
refusal says so; to record it on another leaf, re-run the move with `--name <name>`. If another member holds
the name, the printed command uses the box's own name instead, or asks for a free one with `--name`.

### `box convert --move` of an external-connected box is refused

**Read this if a `box convert --move` stops with `'<name>' is an external-connected project`.**

**What changed.** A box connected from outside its workset keeps its files in your own directory, so
`--move` would record a path holding nothing. A locked box reports the lock first (exit 2).

**What to do.** Use `box convert` without `--move` to change ownership only, or
`box remap <old> <new>` to record a directory you moved yourself.

### A leftover directory of the box's name in the target workset is refused

**Read this if `box move` or `box convert` stops with
`Refusing to land '<name>' … already exists and this operation did not create it`.**

**What changed.** The directory it names (`workspaces/<name>`, `boxes/<name>`, or a vault directory)
belongs to no registered box and used to be merged into. A box's own directories, and `box remap`,
are not affected. `box duplicate --to named` does not print this refusal; see the next entry.

**What to do.** Move it aside or choose another `--name`.

### An in-place `box convert --standalone` refuses a vault at your project root

**Read this if `box convert --standalone` stops with
`Refusing to convert '<name>' to standalone: <path> already exists and this operation did not create it`.**

**What changed.** A standalone box's vault IS the root's own `workset.vault_ro` /
`workset.vault_rw` arm — there is no per-box leaf under it. Your own `vault/rw` used to be
taken for that arm: the convert merged the box's store into it, and a later `box rm --purge`
deleted the directory with your files in it. The convert now refuses before it writes
anything, and `--force` does not override this. The vault the box already owns, and an empty
`vault/` arm, are not affected; neither is `box move`, nor a convert with a destination.

**What to do.** Move the directory aside, or move your files out of it. Naming that same
directory as the vault in the root's `workset.yaml` does not protect it — that makes it the
box's own arm, which `box rm --purge` deletes.

### A leftover directory at `box duplicate --to named` needs `--force`; a registered name is refused

**Read this if `box duplicate --to named --workset <ws> --name <name>` stops with
`destination already exists: <path>` or `project '<name>' already exists in workset '<ws>'`.**

**What changed.** These are two refusals, and only the first yields to `--force`. A leftover
`workspaces/<name>` (under `workset.workspaces` if you repointed it) or `boxes/<name>` belongs to no
registered box; `--force` merges the copy into it, and a file of the same name is overwritten by the
source's. With `--bare` the workspace directory is adopted on purpose and not checked, but
`boxes/<name>` still is. A name already registered in that workset is refused outright, compared
without regard to case; `--force` does not override it, and nothing is written. `box move` and
`box convert` refuse a leftover directory either way.

**What to do.** For a leftover directory, move it aside, or check what is in it and pass `--force`.
For a registered name, choose another `--name`.

### An existing directory at `box duplicate --to standalone` needs `--force`

**Read this if `box duplicate --to standalone`, or `box duplicate` of a standalone box, stops with
`destination already exists: <dst>`.**

**What changed.** A standalone duplicate used to merge into an existing `<dst>`. Now any existing
`<dst>`, even an empty one, is refused before the prompt, and nothing is written. This matches the
duplicate into a primary or named box. With `--force` the copy merges into `<dst>` as before.
`--bare` skips the check. A `<dst>/box_data/box.yaml` whose `box:` is not a table still refuses a
`--bare` duplicate, now before anything is written.

**What to do.** Give a path that does not exist yet, or check what is in `<dst>` and pass `--force`.

### A box and a workset may share a name; `--force` is gone from register

**Read this if `box register` or `kanibako register` now fails with `unrecognized arguments:
--force`, if you passed `--force` to `create` to reuse a workset's name, or if you pass `--force`
to `workset create`.**

**What changed.** Box and workset names are separate namespaces, and only a name the same kind
already holds is refused. Creating, registering, or renaming a box with a workset's name, or
creating a workset with a primary box's name, now succeeds without `--force`, and that `--force`
was removed from `box register` and `kanibako register` because bypassing this refusal was its
only job. On `box create` and `kanibako create`, `--force` now has one meaning: accept a workspace
nested in another box's tree (see *`create` on another box's path is refused*).
`workset create --force` no longer bypasses it either: its single meaning is now to accept a
`workset.logs` directory shared with another working set (see *Two working sets on one
`workset.logs` directory are refused without `--force`*). A bare name held by both still
resolves to the box, with no warning; `kanibako workset <cmd> <name>` reaches the workset. An
auto-named box no longer skips a workset's name: a new box beside a workset `solo` is named `solo`,
where it used to be `solo2`.

**What to do.** Drop `--force` from the two register commands, from `create` unless you mean to
nest a workspace in another box's tree, and from `workset create` unless you mean to accept a
shared `workset.logs` directory.

### A `null` workset vault, canon, template, or channel root means no directory

**Read this if a `<workset>/workset.yaml` sets `workset.vault_ro`, `workset.vault_rw`,
`workset.canon`, `workset.template`, or `workset.channelroot` to `null`.** That covers the primary
workset's file, a named workset's, and a standalone box's root file; a `null` written by `--null`
counts.

**What changed.** In v1.8.0-rc2 such a `null` was read as if the key were not set, and the default
directory answered. It now names no directory:

- A null vault arm gets no directory and no mount, and `box move` or `box convert` into it leaves
  the box's current vault where it is, printing `Note: left the vault at <path> in place —
  workset.vault_<arm> is null at the destination, so nothing received its contents.`
- A null `canon` or `template` skips that layer.
- A null `channelroot` leaves out the three `~/channels/workset/*` binds, and each launch warns
  once, naming `workset.channelroot` and its file (see *One of kanibako's own binds warns when only
  its entry or only its source is `null`*).

A standalone box whose root file nulls a vault arm after data was stored under it no longer owns
that data: `<root>/vault/rw` (or `ro`) is no arm of the box. `box move`, `box convert`,
`box rm --purge`, and `box purge` keep the `<root>/vault/` folder whenever it holds anything
besides the box's own arms and its `.gitignore`, and name each entry they kept, files included,
on stderr: `Note: left the vault at <path> in place — it is not a vault arm of this box and is
yours to remove.` A named box's arm nulled after data was stored under it leaves that data at the
key's default location, `<workset>/vault/rw/<box>` (or `ro`); every `box move` and `box convert`
that relocates the box keeps it and names it: `Note: left the vault at <path> in place —
workset.vault_rw is null, so it no longer names this store and it is yours to remove.`

**What to do.** To get the directory back, delete the line or give it a path. To keep the `null`
with no warning, also set the three channel bind entries to `null`. Move or delete a vault
directory a relocation or a purge left behind yourself; kanibako does not remove it.

### A relocation refuses to leave a disabled vault's data behind

**Read this if a box sets `box.enable_vault: false` while its vault directories still hold data,
and you run `box move`, `box convert`, or `box remap` on it — by hand or from a script.**

**What changed.** In v1.8.0-rc2 the relocation made no vault for such a box and then deleted the
old vault directories with whatever they held, and exited 0. It now refuses, exits 1, and writes
nothing: `Refusing: box.enable_vault is false for '<box>', but its vault still holds data at
<path>[, <path>]. The box carries no vault, so this would leave that data behind. Move it out
first, or pass --force to proceed and leave it in place.` An empty disabled vault, and a
relocation that keeps the box's own vault in place, proceed as before.

**What to do.** Move the data out first, or add `--force`. With `--force` the data stays where it
is, each directory is named — `Note: left the vault at <path> in place — box.enable_vault is false,
so nothing received its contents.` — and you remove it yourself. `--force` on these verbs also
skips the confirmation prompt, as it always did.

### A primary box keeps its name when it moves

**Read this if you run `box move` or `box remap` on a primary box without `--name`, or a script
reads the name these commands print.**

**What changed.** These commands renamed the box to the destination's basename without saying so:
`box move beta ~/elsewhere/gamma` printed `Moved 'gamma'`, and `box move beta ~/elsewhere/beta`
printed `Moved 'beta2'`. The box now keeps its name and its vault. A move or remap onto a path
where another primary box is registered, for example one whose directory you deleted, is now
refused with exit 1, naming that box; before, one of the two boxes lost its registration.

**What to do.** To rename a box as it moves, run `box move <box> <new-path> --name <new>`. If the
refusal names another box, remove it with `box rm <other>` or choose another path.

### `box remap` onto another box's path is refused

**Read this if a `box remap` or `box convert --standalone` now stops with `Cannot remap '<box>' onto
'<path>': it is …` or `Cannot convert '<box>' to standalone in place: …`.**

**What changed.** In v1.7.x a remap onto another box's path recorded the box there, and either
dropped the other box's registry row or left two boxes at one path. It now exits 1 before writing
anything, and names the other box.

Refused even with `--force`:

- onto another box's workspace (a primary box's, a workset member's, or a standalone box's
  `workspace/`), or onto a standalone box's root or a link to it:
  `Error: Cannot remap 'beta' onto '/w/alpha': it is the workspace of primary box 'alpha'. A remap
  is not a takeover, and no flag overrides this. First delete that box (`kanibako box rm alpha
  --purge`, which deletes that box's own data, its vault included, but not its workspace), then
  run the remap again.` For a member, the cure is `kanibako workset disconnect <workset> <box>
  --force`, which deletes no files;
- a standalone box remapped into its own root or store;
- a standalone box remapped onto a copy of its root (a root carrying its `workset.kuid`) while the
  old root still holds its `workset.kuid` or store: `… it is a standalone root carrying this box's
  id, and the box is still at <root>.` Move the original away and run the remap again, or delete it
  (`kanibako box rm <box> --purge`) and register the copy (`kanibako box register <copy>`). A root
  you moved with `mv` is the box itself, and the remap records it there, even with an empty folder
  or a dangling link left at the old path;
- a standalone box remapped onto a directory holding another box's workspace, root, or store, or a
  workset root. Its layout moves what sits at its new root into `workspace/`, which would break
  that box. A box already under that `workspace/` does not move, so it needs only `--force`, and a
  symlink moves as a link, so a link to another box's tree is not refused;
- `box convert --standalone` in place, when the workspace holds another box's workspace, root,
  store, or workset root, for the same reason;
- a destination kanibako cannot read: `… <path> cannot be read (Permission denied), and nothing
  has moved.`

Refused unless `--force`, which records the path and keeps both boxes: a path inside another box's
workspace, standalone root, or store (a primary box's `boxes/<name>`, its own included, or a
standalone box's `box_data`, directly or through a link), or a directory holding another box's
workspace or standalone root.

A remap records the path as given: onto a symlink to another box's workspace, it records the link,
and both boxes keep their rows and share the files.

**What to do.** Choose another path, or remove the other box first (`box rm <box> --purge`, or
`workset disconnect` for a member). To share a directory inside another box's tree on purpose, add
`--force`.

### `create` on another box's path is refused

**Read this if `box create` or `kanibako create` now stops with `Cannot create a box at '<path>':
it is …`.**

**What changed.** In v1.7.x `create` made a box whose workspace sat inside another box's
workspace, or held one, and said nothing; a standalone root whose `workspace/` was another box's
workspace became a second box on that workspace. `create` now runs the check `box remap` runs and
exits 1 before writing anything, naming the other box.

Refused unless `--force`, which creates the box and keeps both: a workspace (a standalone box's
root) inside another box's workspace, standalone root, or store, or a directory holding another
box's workspace or standalone root. A named member is checked by its `workspaces/<name>`.

Refused even with `--force`: another box's workspace or standalone root, or a standalone root whose
`workspace/` is another box's workspace or standalone root:
`Error: Cannot create a box at '/w/S2': it is the root of an unregistered standalone box. A create is
not a takeover, and no flag overrides this. First delete that box (`kanibako box rm /w/S2 --purge`,
which deletes that box's own data, its vault included, but not its workspace), then run the create
again.`

**What to do.** Choose another path, or add `--force` to share the other box's tree on purpose.

### `move`, `convert`, `duplicate`, `workset create`, and `workset connect` on another box's path are refused

**Read this if `box move`, `box convert`, `box duplicate`, `workset create`, or `workset connect` now
stops with `Cannot <verb> …` and names another box.**

**What changed.** These verbs now run the check `create` and `box remap` run (see *`create` on
another box's path is refused*), and exit 1 before writing anything. In v1.7.x they passed, and
some lost data.

Refused unless `--force`, which shares the tree and keeps both boxes:

- `box move`, `box convert --move`, and `box duplicate` to a path inside another box's
  workspace, standalone root, or store (a store repointed outside its root included), or to a
  directory holding another box's workspace or root: `… Both boxes would claim it: pass --force
  to share it, or choose another path.`
- `workset create` with a root inside another box's workspace, standalone root, or store, and
  `workset connect` of a directory inside a primary or standalone box's tree or a store, or holding
  another box's workspace or root: `Cannot create working set '<ws>' at …` or `Cannot connect a box
  at …`, ending as above. A `workset create` root that does not exist but is still recorded as
  another box's workspace or standalone root is refused the same way: `… Nothing is there yet, so
  nothing would be overwritten: pass --force to share it, or choose another path.` For `workset
  create`, the same `--force` also accepts a shared `workset.logs` directory.
- `create --standalone`, `box remap`, or any of these verbs placing a standalone root whose
  `workset.workspaces` names a directory in another box's store: `… it is a standalone root whose
  workspace (<dir>) is inside the store of …`, ending as above. Likewise `box remap` of a member into
  its own external directory when another member's external directory holds it.
- `box move` of a primary box into its own store: `… it is inside its own store (<store>). A box's
  store is not its workspace: pass --force to use it anyway, or choose another path.`
- an in-place `box convert --workset` whose workspace sits inside another box's workspace, root,
  or store, holds another box's workspace, or is another standalone box's root (`… Re-run with
  --force to absorb it anyway, or choose another workspace.`).

Refused even with `--force`:

- `box move` or `box convert --move` of a box whose workspace, or the store it retires, holds
  another box's workspace, root, or store, or a workset root, which v1.7.x carried away: `… The
  move would carry it away and break that box, so no flag overrides this. Move that box out first,
  or choose another box to relocate.`
- a `move` or `convert --move` into the box's own store when it moves or retires that store, which
  lost the workspace: `… The move moves or retires that store, so the workspace would be copied
  into it or deleted with it, and no flag overrides this. Choose another path.` Likewise a
  standalone `duplicate` into its source's store.
- `box duplicate --force` onto another box's workspace, a standalone root, or a link to one, which
  overwrote that box's files or took its identity; the message names the cure, as for `create`.
  A duplicate landing in a workset it does not join is refused too: add `--workset <ws>`.
- `workset connect` of a standalone box's own workspace, a `workset.yaml` planted there included,
  which was registered as a second box on that workspace: `… it is the workspace of standalone
  box '<box>'. Identical workspaces are refused, and no flag overrides this. Choose another path.`
- `box remap` of a standalone box, `create --standalone`, or `box convert --standalone --move`, onto a
  root whose `workspace/` is another standalone box's root: `… it is a standalone root whose workspace
  (<dir>) is the root of standalone box '<box>'. A remap is not a takeover, and no flag overrides
  this.` (`A create …`, `A convert …` for those verbs), with the cure `create` names.

Newly allowed with `--force`: `workset connect` and `box convert --workset --move` inside another
member's workspace, which v1.7.x refused whatever the flag. The member's own path is still
refused: `… it is already connected as project '<box>' in workset '<ws>'. Disconnect it first.`

**What to do.** Choose another path, or add `--force` to share the other box's tree on purpose.

### A `box purge` that cannot remove everything exits 1 and parks the box

**Read this if a script runs `kanibako box purge` and reads its exit status, or a purge ends with
`Purge incomplete`.**

**What changed.** In v1.7.x a purge skipped a vault it could not delete, removed the box's record,
and exited 0; a log it could not delete stopped it with a traceback. Now anything the purge cannot
remove, a log included, is named with a warning and left; the box's metadata is kept, the box is
parked as deregistered, and the purge exits 1:
`Purge incomplete: something was kept, so the box is parked — re-run the purge to finish.`

**What to do.** Fix what the warning names, then finish with `kanibako box rm <box> --purge` or
`kanibako box purge <path>`; `box purge` does not find a parked box by its name.

### `box purge` and `box rm --purge` refuse a running box

**Read this if a purge now stops with `Warning: this box may be running` and `Aborted.`**

**What changed.** In v1.7.x a purge went ahead on a running box. Now, when the
container runtime reports the box's container running, or a kanibako session holds its lock file,
both purges exit 1 and delete nothing:
`Warning: this box may be running: its container is running (kb-primary-eps: kanibako-rig:latest).
Purging this box would delete its vaults and canon while writes are in flight. Stop the box first:
kanibako stop eps, or pass --force.` A lock file with no runtime to ask counts too.

**What to do.** Run the printed `kanibako stop <box>` first, or add `--force`, which also skips the
confirmation prompt.

### `start` no longer looks for tmux on the host

**Read this if your host has no tmux, or you relied on `start` falling back to the foreground.**

**What changed.** The bootstrap program (`tmux` by default) runs inside the box, and reattach runs it
there too. In v1.7.x `start` still looked for it on the host: without it, a plain `start` ran in the
foreground with `Note: 'tmux' not found on this host`, and `start --persistent` exited 1. Now neither
looks at the host: a plain `start` is persistent whenever a bootstrap program is set, and
`--persistent` works on a host without tmux.

**What to do.** Nothing, unless you want foreground mode: pass `--ephemeral`, or set the agent's
`bootstrap` key to `none`.

### 2.95 The `agent` verbs refuse an agent file with an undeclared key, as the launch does

**Read this if an agent's settings file (`<data>/agents/<agent>/agent.yaml`) has a line under
`self:` that is not a key of that agent** — a typo, or a key another agent's plugin declares. (A
`name:` line from an older kanibako refuses too, but v1.8.0-rc2 accepted it everywhere as the file's
name; see *"An agent's description is a settings key, and the agent file's `name:` is gone"*.)
This covers a persona agent's file (`<data>/agents/nav+claude/agent.yaml`) too, judged against its
harness's keys.

**What changed.** In v1.8.0-rc2 such a file was refused only where kanibako resolved a box's settings — starting a box,
or `box show --effective`. `kanibako agent show`,
`info`, `list`, and `get` read it and displayed the line: on `self: {model: opus, zippity: 1}`,
`agent show claude` listed `zippity = 1` with exit 0. Every settings file is now checked for
unknown keys as it is read, so each of those verbs stops with exit 1 and the error the launch gives:

```
Error: the agent settings file for 'claude' carries 'zippity', which is not a settings key: …
  Fix: remove `self.zippity` from <data>/agents/claude/agent.yaml (or correct the spelling), or clear every override with 'kanibako agent reset claude --all'.
```

`agent list` (without `-q`, which reads no file) stops at the first such file instead of listing
the others. It also stops on a folder under `<data>/agents/` whose name is not a legal agent name —
a `claude.bak` backup, say — which v1.8.0-rc2 listed; the error names the folder, and the cure is
to rename it or move it out of `<data>/agents/`. When these verbs refuse a table nested under `self:`, the
error now names the agent (`agent.claude.<table>`) where v1.8.0-rc2 printed
`agent.<agent>.<table>`.

**What to do.** Delete the line the error names, or correct its spelling. `kanibako agent reset
<agent> --all` also works on such a file, but it clears every other setting in the file too.

### 2.96 A config file that writes the same key twice is refused instead of keeping the last

**Read this if a command stops with `the config file <path> sets '<key>' twice (line N and line
M)`.** kanibako never writes such a file, so it only reaches you through a hand edit — often a
table pasted in a second time.

**What changed.** v1.7.2 and v1.8.0-rc2 read a key written twice in one file as its LAST spelling
and dropped the first without a word, so

```yaml
# a box settings file
box:
  image: mine
box:
  env: {A: "1"}
```

read as `box: {env: {A: "1"}}` — the image setting was gone. The same held at any depth
(`box.env.A` twice) and under `self:` in an agent file. It is now refused, naming the file, the
key's dotted path, and both lines. A key beside a YAML merge (`<<: *base`) still overrides the
merged one; that is YAML's own rule, not a repeat.

**What to do.** Open the named file, keep the one spelling you meant (merging the two tables if
both held settings you need), and delete the other.

This now also covers the image-baseline overlays, `/etc/kanibako/image-baseline.yaml` and
`<config.data>/global/image-baseline.yaml`, which `kanibako start` and `kanibako rig diagnose` read.
An overlay that is a list or a single value is refused too (`the config file <path> is a list, not
a mapping of keys`, or `… is a single value, not a mapping of keys`), where v1.8.0-rc2 read it as
empty and added nothing. Rewrite it as a mapping from package to its executables. A missing or
empty overlay is still fine.

### 2.97 An entry at the destination of one of kanibako's internal binds is refused

**Read this if a command stops with `… is at the destination of an internal kanibako bind (spec
§2c), not repointable; remove the entry.`, `… would remove the internal kanibako bind at <dest>
(spec §2c), which is not suppressible; mask a narrower path.`, or — from `kanibako workset share
add` — `… cannot be added to <file>: its destination is that of an internal kanibako bind (spec
§2c), which is not repointable.`**

**What changed.** kanibako delivers some binds for itself: the in-box `kanibako` command
(`/opt/kanibako/kanibako` and `~/.local/bin/kanibako`), the secrets profile snippet
(`/etc/profile.d/kanibako-secrets.sh`), the kickoff file (`~/.config/kanibako/kickoff.md`), the
packaged charter under `~/canon/` and, with image sharing, the generated
`~/.config/containers/storage.conf`. They are not settings keys and cannot be repointed.
v1.8.0-rc2 accepted an entry at one of these destinations in a settings file (its packaged canon
sat under `~/canon/bible/`, not `~/canon/charter/`), and a `box.bindings.ro` entry at
`/opt/kanibako/kanibako` replaced kanibako's own bind — the box ran whatever you mounted as its
`kanibako` command. Such an entry is now refused, in any of `bindings.ro`, `bindings.rw`,
`masks`, `caches`, `common`, `seeded`, and `synced`, whether its value is a source or `null`. The
message names each entry and the file that holds it. The `workset share add` message below names
the entry you asked to write instead, and says nothing was written. A `box.masks` entry on a directory ABOVE one
of these destinations (for example `/opt/kanibako` or `~/canon`) hid kanibako's bind in v1.8.0-rc2
with no message. A mask above one of these destinations, at any scope, is now refused, naming the
bind it would remove. A `null` mask entry there (an
unmask) is still accepted, and so is a bind or copy entry at a parent directory: kanibako's bind is
mounted on top of it. `kanibako workset share add` at one of these destinations, which answered
`Added` in v1.8.0-rc2, now stops and writes nothing. It refuses the same set, by the same rule, but
in its own words: the first message above tells you to remove an entry from a file, and `share add`
has not written the entry, in a file that may not exist yet. Its message says nothing was written and asks you to
choose another destination.

**What to do.** Delete the named entry. To mount something of your own, give it a destination of
its own. To hide a directory that contains one of these binds, mask narrower paths beside it. If
the refusal came from `kanibako workset share add`, nothing was written and there is no entry to
delete — run it again with another destination.

### 2.98 A `set` refuses to write under a section the file holds as a value instead of replacing it

**Read this if a `set` stops with `the config file <path> holds <value> at '<section>', where a
table of keys belongs`.** Such a value usually comes from a hand edit.

**What changed.** v1.7.2 and v1.8.0-rc2 wrote a key under its section even when the file held that
section as a single value, a list, or an empty line (`box:` with nothing under it): the value was
replaced by a table holding the new key, and the command reported success. In v1.8.0-rc2, with
`system: /x` in the system settings file, `kanibako system set system.agent=shell` answered `Set`
and left `system: {agent: shell}`, and `/x` was gone without a word. The write now stops and
leaves the file as it was. An empty section line is refused too: the section is a namespace, and
a value there, an empty one included, is not a setting kanibako accepts, so writing a table over it
would silently discard an invalid entry.

**What to do.** Open the named file and fix or delete the named section, then run the `set` again.
No `reset` reaches it: `reset --all` leaves it in place.

### A value where a category's map goes is refused

**Read this if a launch stops with `'<key>' holds a scalar (<value>) where a TABLE goes`.** Such a
value usually comes from a hand edit.

**What changed.** A category (`bindings.ro`, `bindings.rw`, `caches`, `seeded`, `common`, `synced`,
`masks`) and the table-valued `transform_settings` take a map. A single value there, such as
`caches: 5` or `transform_settings: 5`, used to be ignored, or refused late without naming the
file. It is now refused when the file is read, in every settings file, the agent file included,
and the message names the key and the file. A `null` there is still accepted: it leaves the whole
category out.

**What to do.** Give the key its map (`caches: {"/opt/x": ["/src/a"]}`, `masks: {"~/secret":
true}`) or delete the line. `kanibako agent info` still opens a broken agent file and shows the
warning.

### 2.99 A plain-shell box writes the canon to `~/AGENTS.md`

**Read this if you keep your own `~/AGENTS.md` in a box home, or if your `box.shell` or an
`--entrypoint` you pass is one word that carries arguments.**

**What changed.** Every `shell` launch (`--agent shell`, `kanibako shell`, `--entrypoint`) now
renders the canon into `~/AGENTS.md`, as a real agent renders it into its own instruction file. A
`~/AGENTS.md` already in the box home is OVERWRITTEN. The file is named by the new key
`agent.shell.env.KANIBAKO_DIRECTIVE_FINAL`, default `~/AGENTS.md`.

On any persistent shell launch (`kanibako shell`, `--agent shell`, or `--entrypoint`), a
`box.shell` with arguments, or an `--entrypoint` given as one word with arguments, now fails; an
ephemeral launch never accepted one, because podman's `--entrypoint` takes one program. The
render step runs that value as ONE program word (`exec "$@"`), where tmux used to run a single
argument through `sh -c`, so a `box.shell` of `bash -l` or `--entrypoint "bash -l"` finds no
program by that name.

**What to do.** To keep your own `~/AGENTS.md`, move it, or point
`agent.shell.env.KANIBAKO_DIRECTIVE_FINAL` elsewhere. Set `box.shell` to a program path
(`/bin/bash`); a login shell is what the image's shell already is. Give `--entrypoint` a program
path and pass its arguments after `--`: `kanibako start --entrypoint /bin/bash -- -l`.

### 2.100 `kanibako shell -- <cmd>` runs your box's login shell, and `--agent shell -- <cmd>` runs the command

**Read this if you run `kanibako shell -- <cmd>`, or `kanibako start --agent shell -- <cmd>`.**

**What changed.** `kanibako shell -- <words>` used to run `/bin/sh -c "<words joined by spaces>"`,
and `--agent shell -- <words>` dropped the words silently. Both now run the box's shell (`box.shell`,
else the image's login shell, else `sh`) as `<shell> -lc S`. `S` is a single word as given, or
several words quoted as `shlex.join` quotes them. Nothing is stored.

- **Shell syntax must be one quoted word.** `kanibako shell -- ls '|' wc` passes `|` to `ls`; write
  `kanibako shell -- 'ls | wc'`.
- **It is a login shell.** Your profiles and the secrets snippet are sourced first, so secrets reach
  the command and any profile output prints before it.
- **It is your box's shell.** csh and tcsh reject `-lc`; set `box.shell: /bin/sh` for such a box.
- **`kanibako start --agent shell -- <cmd>` is persistent**, as `--agent shell` always is. The tmux
  pane closes when the command ends, and the launch exits 0 whatever the command returned: a
  persistent box does not report the command's exit status. For a one-off whose status or output
  matters, use `kanibako shell -- <cmd>`, which is ephemeral and returns the command's status.
- **`kanibako start --agent shell --detach -- <cmd>` runs the command as the keep-alive**, so the
  box stops when the command ends, where a bare `--detach` box stays up.

`--entrypoint X -- <words>` is unchanged: the words are `X`'s arguments.

### 2.101 `$KANIBAKO_SHELL` is no longer read; set `box.shell` instead

**Read this if you set `KANIBAKO_SHELL` in your host environment to choose the shell for
`kanibako shell` or a `--agent shell` box.**

**What changed.** The shell for a launch that runs no agent program was `box.shell`, else
`$KANIBAKO_SHELL`, else the image's recorded login shell, else `sh`. It is now `box.shell`, else
the image's recorded login shell, else `sh`. A `KANIBAKO_SHELL` still set on the host is ignored
without a warning, and `kanibako diagnose` no longer reports it as a source of the shell.

**What to do.** Set `box.shell` at the scope that matches where you set the variable: `kanibako
system set box.shell=/usr/bin/fish` for every box, `kanibako workset set <workset>
box.shell=/usr/bin/fish` for a working set's boxes, or `kanibako box set box.shell=/usr/bin/fish`
for one box. Give a program path with no arguments (see *A plain-shell box writes the canon to
`~/AGENTS.md`*). Then remove `KANIBAKO_SHELL` from your shell profile.

### 2.102 `kanibako box rm <name>` no longer removes a workset

**Read this if you remove worksets with `kanibako box rm`.**

**What changed.** `box rm <name>` used to resolve a workset's name too: it unregistered the
workset and, with `--purge`, deleted the data of a box that had the same name. It now acts only on
boxes. A name that is only a workset is refused as not a registered box, rc 1, and nothing changes:

```
Error: 'foo' is not a registered box.
```

When a box and a workset share the name, `box rm` removes the box and leaves the workset alone.

**What to do.** Remove a workset with `kanibako workset rm <name>`.

### 2.103 A `TargetSetting` built in Python with no `default` inherits `agent.default`

**What changed.** `TargetSetting.default` now defaults to `UNSET`
(`kanibako.settings.settings_resolve.UNSET`) instead of `""`. In 1.8.0-rc2 a row a plugin built in
Python without naming a `default` floored its key at `""` at `agent.<agent>.<key>`, which answers
before a user's `agent.default.<key>`, so the user's value was shadowed by an empty string. Such a
row now follows the rule a defaults-file row already follows: for a key `agent.default` declares
(`model`, `endpoint`, `transform`, `label`, and the rest) it sets no floor, and the key inherits
`agent.default.<key>`. An explicit `default=""` is still a floor you wrote, and still wins.

**What you see.** Nothing, for a row that names its `default`. A row that names none for a key
`agent.default` does not declare, such as goose's `provider`, is refused by name when a box launches:

```
Error: behavior entry 'provider' declares no 'default', and 'agent.default' declares no
'provider' for it to inherit. Write the value, or 'default: null' if the key deliberately has
none (goose pins no provider so its own config.yaml keeps owning it).
```

Built in Python, the message names the key only; read from a defaults file, it also names the file
(`'provider' (goose-defaults.yaml)`). `kanibako agent info` and `kanibako agent show` do not refuse
either form: they skip the plugin's rows and show core's `agent.default.label`.

**What this does not cover.** A key with no `agent.default` counterpart has nothing to inherit, so
this change gives it no floor. Such a row must carry an explicit default, a string or `None`
(`null` in a defaults file), and a row that omits it is refused by name, whether it was written in
a defaults file or built in Python.

### 2.104 `set --null` at a path key is refused at the door

**Read this if you run `set --null` at a `system.*` path key, or at `workset.boxes`.**

**What changed.** In v1.8.0-rc2 `set --null` at one of these keys answered `Set <key>=null`, wrote
the null, and every later command refused the file it had written. It now exits 1 and writes
nothing. This covers every `system.*` path key, and `workset.boxes` at any scope.

**What you see.**

```
Error: the launch refuses a null at these path keys, so this set is refused too:
  system.canon
kanibako gives a null path key no meaning. Nothing was written: to use system.canon's default, run 'reset system.canon', or set the path you mean.
```

**What to do.** Run `reset <key>` to take the default, or set the path you mean.

### 2.105 `create` refuses an interrupted create; finish it with `--recover`

**Read this if a `create` of yours was interrupted, or if `create` refuses over a box directory.**

**What changed.** A bare `kanibako create` on a path carrying a pending create entry now refuses
and names the box, the workspace, and when the attempt started, where it used to complete the
create in silence. A bare primary `create` over a box home that no registration claims also
refuses, instead of minting `<name>2`, and its message no longer advises `rm -rf`.

**What to do.**

- If a `create` of yours stopped working, or a half-finished `create` was completed in silence on
  a re-run, re-run it as `kanibako create --recover <path>` (`kanibako create --standalone --recover
  <root>` for a standalone box). A bare re-run now refuses and tells you what it found, and refuses
  any flag that would initialize box state: the pending entry records what attempt one was told
  (`--private`, `-i`/`--image`, `--agent`, `--no-vault`, a standalone root's `.gitignore`
  entry, and a standalone create's `--register` with its `--name`), and `--recover` applies exactly
  that, however early the attempt was interrupted. To
  change a refused flag afterwards, use the `box set` key the refusal prints
  (`--no-vault` → `box.enable_vault=false`).
- **If you have a `std.boxes/<name>` directory that no registration claims**, a `create` for that
  name now refuses instead of advising `rm -rf`. The registry is a rebuildable index, so that
  directory may be a complete box whose registration was lost, with your work under its `home/`.
  Read it before removing anything: `kanibako box list` shows what the index holds, `ls` the
  directory. To get the box back, restore the registry that indexed it — a backup, or the machine
  it was made on; no command re-registers a primary box by name. To leave it alone, pass a
  different `--name`. Nothing is removed for you either way.
- **If you relied on the old advice to delete such a directory by hand**, that advice was never
  safe to follow blindly and this release stops printing it. A box deleted this way is not
  recoverable from the registry, because the registry was never its source of truth.

### 2.106 `workset connect` refuses a source that is not an existing directory

**Read this if a script of yours runs `kanibako workset connect`.**

**What changed.** `kanibako workset connect <workset> <source>` exits **1** instead of **0** when
`<source>` is not an existing directory — a missing path, a regular file, or a dangling symlink — and
writes nothing. `--force` does not bypass it.

**What to do.** A script that connected a path it had not created yet now fails at the connect step.
Create the project directory first, then connect it.

---

### `workset connect` no longer creates a project

**Read this if a script of yours runs `kanibako workset connect` on a directory inside a working set.**

**What changed.** `kanibako workset connect <workset> <source>` exits **1** instead of **0** when
`<source>` lies inside the working set root or inside its `workset.workspaces` directory and is not
that directory's existing `<name>` leaf. In 1.8.0-rc2 such a source was registered under its
basename and an empty `workspaces/<basename>` was created for it, so the working set gained a project
that contained none of the source's files, and a script that connected the wrong path read as
success. `connect` registers; it does not create. It also exits **1** for a directory that is
already a primary box's workspace, inside the working set or outside it; in 1.8.0-rc2 that connect
succeeded and left two boxes on one workspace. `--force` bypasses neither refusal.

**What to do.** Point `connect` at the directory that holds the project, and give it the
directory's own name. To add a new member, create its directory under the working set's
`workset.workspaces` directory (by default `<workset>/workspaces`) and connect it:

```
mkdir -p <workspaces-dir>/<project>
kanibako workset connect <workset> <workspaces-dir>/<project>
```

Or duplicate a box that is not already a member of the working set into it, which creates
`<workspaces-dir>/<project>` and registers it:

```
kanibako box duplicate <existing-project-dir> <workspaces-dir>/<project> --to named --workset <workset> --name <project> --force
```

A directory outside the working set still connects, and an existing `<workspaces-dir>/<name>`
directory is still adopted with its files, including when `workset.workspaces` points outside the
working set root. To make a primary box outside the working set a member, run `kanibako box convert
<box> --workset <workset>` instead of `connect`.

**Unaffected.** The first launch of a connected box still materializes it: `connect` still
registers the box and creates its box store, and still never seeds, so the existing first-launch
note stays correct. `kanibako create` and `kanibako box duplicate --to named` are unchanged.

---

### 2.107 A designation that cannot be a box name is a path

**Read this if you name a box by a value that starts or ends with `.` or contains a space.**

**What changed.** Wherever a command takes a box (`box info`, `start`, `stop`, `box rm`, `box
register`, `box remap`, `box convert`, and the rest), a value that is a valid box name may be a box
name or a relative path. A value that is
not a valid box name, such as one that starts or ends with `.` or contains a space, is resolved only
as a path. A value with a `/` is a qualified `<workset>/<box>` name only when both parts are valid
box names; `./gone` or `a/b/c` is a path.

**What you see.** A missing path now fails as a path, not as an unknown name:

```
Error: Project path '/home/you/work/.hidden' does not exist.
```

and at launch:

```
Error: no box at /home/you/work/.hidden. To create a new box, run:  kanibako create .hidden
```

**What to do.** If you named a box by such a value before 1.8.0, address it by its path, or run the
command from inside its workspace, and rename it.

### A `null` at a box scalar with a value default is refused, not defaulted

**What changed.** Keyspec §2h keeps a present `None` on a scalar leaf for the consumer and
never substitutes the key's default. `box.image`, `box.share_images`, and `box.enable_vault`
declare a value default and no `<None>`, so a `null` there has no consumer to mean anything to:
`box.image` would be the string `"None"` and a bool would read `False`. The launch now refuses
and names the key, the file, and the cure, and `box set --null` refuses the same write.

**What you must do.** Nothing, unless any settings file (system, agent, workset, or box) already
stores one of these three as `null`. That is the one case that now stops a launch, and
`kanibako image`, `baseline verify`, and `setup`:

```yaml
box:
  image: null      # ← refused; delete this line
```

The error names the file, so you can find it without hunting. Delete the line to get the
default, or set the value you meant. Nothing is written and nothing is migrated for you.

**What is NOT covered.** A key your file never mentions is untouched — it still resolves to its
declared default. `box.shell` is untouched: its `<None>` is auto-detect, so `--null box.shell`
remains a legal write. A `""` remains a real value, distinct from both. A `null` overridden by a
higher tier or the CLI is not refused: the override wins.

### A `null` at an agent key with a default is refused

**What changed.** Six agent keys have a default and no meaning for `null`: `access`,
`allow_helpers`, `continue_mode`, `bootstrap`, `transform`, and `label`. A `null` at
`agent.<agent>.<key>` or `agent.default.<key>` in any settings file, or at a box or workset
`pref.agent.<agent>.<key>`, used to read as unset or as "none": `access` ran at `full`, the two
bools took their default, `bootstrap` ran no program, `transform` ran none, and `label` showed
the declared one. Now:

- `start` exits 1 before it prepares the image or creates the box, naming the file and the key.
  A refused `--restart` leaves the running box alone. `agent info` and `agent show` refuse a
  `null` label the same way.
- `system set`, `workset set`, `box set`, and `agent set` refuse `--null` at these keys and write
  nothing.

```
Error: /home/me/.local/share/kanibako/primary_workset/boxes/mybox/box.yaml sets this agent key to null:
  pref.agent.claude.access
A null has no meaning for this key. Set it to one of restricted | editing | full, or delete the
line to use the default. -S or -A overrides it for one launch.
```

**What you must do.** Nothing, unless a settings file stores one of these keys as `null`. Delete
the line to get the default, or set the value you meant: a tier for `access`; `true` or `false`
for `allow_helpers` and `continue_mode`; `none` for no bootstrap program; `""` for no transform.

**What is NOT covered.** A file that never mentions the key still gets its default. A `null`
overridden by a higher tier or by a typed flag is not refused: the override wins. The flags are
`-S` or `-A` for `access`, and `-N`, `-C`, or `-R` for `continue_mode`. A reattach to a running
box skips `access`, `allow_helpers`, `continue_mode`, and `transform`; `bootstrap` is read on
every start, since it decides whether the launch reattaches. A key whose default is `null` is
untouched: `model`, `endpoint`, and `run_args`, and `transform` for every agent but `claude` and
its personas, whose default is `tweakcc`.

### `workset.boxes` is refused at the door at a value the launch refuses

**Read this if you script `kanibako workset set <ws> workset.boxes=<value>`, or read `workset.boxes`
out of a settings file you did not write.** The closest precedent is *`set --null` at a path
key is refused at the door*.

**What changed.** In v1.8.0-rc2 `set` at `workset.boxes` accepted a value the launch cannot use and
wrote it. The empty string and a value ending in `/` are both refused by the launch's box-root check,
which continues past a value only when it is a non-empty string that does not end in a separator. `set`
now exits 1 and writes nothing, at every scope that may write the key. The launch's test now lives in
one place, read by both the launch and the set door, so a change to one cannot leave the other behind.

**What you see.**

```
$ kanibako workset set ws1 workset.boxes=
Error: the launch refuses this value at the box store key, so this set is refused too:
  workset.boxes
the box root 'meta.box.path' derives from '{workset.boxes}', so a settings file that sets workset.boxes to null / "" — or removes it — leaves every key rooted at the box root pointing somewhere at the filesystem root. Nothing was written: to use workset.boxes's default, run 'reset workset.boxes', or set the path you mean.
```

**What to do.** Run `reset workset.boxes` to take the default, or set the path you mean. `set --null
workset.boxes` is unchanged. **A script that passed an empty string, or a variable that happened to be
empty, now fails where it used to succeed** — check the value before you pass it. A value ending in
`/` is refused the same way.

### A system path value referencing outside its tier is refused at `set`

**Read this if you `set` a `system.*` path key to a reference.**

**What changed.** The system path keys resolve only against `{config.*}` keys and the other system
path keys. In v1.8.0-rc2 `set` stored a reference outside them — `system set
system.template=@box.image/x`, or `@system.agent/x` — and every later command that reads the path
tier then failed `Unknown @-reference`. `set` now exits 1 and writes nothing.

**What you see.**

```
$ kanibako system set system.template={box.image}/x
Error: system.template is set to '{box.image}/x', which points at '{box.image}' — outside the system path tier. A system path value may reference only {config.*} keys and the system path keys, so it cannot be read back at that stage — it is resolved before every other key. Reference one of those keys instead, or set the path you mean.
```

**What to do.** Reference a `{config.*}` key or a system path key, or set the literal path. A value
already stored by hand is read as before, and still fails `Unknown reference` until you change it.

### A `set` whose reference names a later key set is refused

**Read this if a scripted `set` now fails citing system-design "Ordering rule", or a working set
directory key's `set` fails with "this value could not be read back".**

**What changed.** A value may reference only keys of its own set or of a set resolved earlier, so
`{box.*}` and `{meta.box.*}` are refused inside `workset.*`, and `{workset.*}` inside `agent.*` or
`system.*`. At `workset set` and `system set`, a working set directory key takes an absolute path,
`~`, `{$XDG_*}`, `{meta.workset.path}`, `{meta.workset.name}`, a system path key, or another working set
directory key.

**What you see.**

```
$ kanibako system set workset.template={meta.box.path}/t2
Error: workset.template is set to '{meta.box.path}/t2', which points at '{meta.box.path}' — a meta.box key, which resolves after the workset keys this one belongs to. A key may reference only keys of its own set or of a set resolved before it (system-design "Ordering rule"). Reference one of those keys instead, or set the value you mean.
```

**What to do.** Reference an earlier set, or set the literal path. A value already stored is read as
before.

### `set` refuses while a settings file it reads stores an entry that is not a key

**Read this if a `set` you have scripted now fails with *"stores entries that are not keys"*, or if
you pass `--force` to a scope's `set`.**

**What changed.** `set` at the `system`, `workset`, `box`, and `agent` scopes reads every settings
file the command resolves, and a bad entry in any of them refuses the write unless `--force`. An
entry the edited value's own reference chain depends on is refused even with `--force`. `get` warns on the
same entries and reads on. `show` may print one extra `(dropped — …)` line per noun; it is new
output, not a new fault, and names a table the launch already ignored. `--force` after `set` now
means the rule above; it previously meant nothing on that verb, so no working script changes
behavior, but a `--force` you relied on being ignored is not ignored any more.

**What you see.**

```
$ kanibako workset set ws1 box.shell=bash
Error: /home/you/ws1/workset.yaml stores entries that are not keys (spec §0):
  workset.bogus = /tmp
Nothing was written. Remove those entries by editing the file, or rerun with --force to set anyway.

$ kanibako workset set --force ws1 workset.canon={workset.bogus}/x
Error: the edited value's own upstream chain reaches workset.bogus, a bad entry, so this set is refused too (spec §2a):
  /home/you/ws1/workset.yaml stores:
    workset.bogus = /tmp
Name another upstream, or fix that entry by editing the file. --force does not set a value whose own chain is broken.
```

**What to do.**

- That file really does hold a line the keyspace does not declare. Read the file, delete the named
  line by hand, and rerun; `set` will not remove it for you and there is no flag that does. To write
  anyway, pass `--force`: it warns, writes, and leaves the entry in place.
- If the entry the message names is one your new value points at through a reference,
  `--force` will not help — the chain would resolve through a name that is not a key. Repoint the
  value at a real key first.

### Two spellings of one destination in one map are refused

`/opt/x` and `/opt//x/`, or `~/w` and `/home/agent/w`, in the same `bindings`, `masks`, `caches`,
`common`, `seeded`, or `synced` map used to resolve to whichever came last. Any settings file holding
both now refuses, naming both spellings; keep one.

### `create` inside a named workset's path space

On v1.7.x, `kanibako create <name>` (or `create <path>`, or a bare `create`) run inside a workset's
tree silently made a PRIMARY box at `<cwd>/<name>`. In v1.8.0 the current directory decides the path
space. Under a named workset's root, `create <name>` makes a named box of that workset (its
workspace is `<root>/workspaces/<name>`), and a path, a bare `create`, or `--standalone` is refused
with a message naming the workset. To make a primary or standalone box, run `create` from a
directory outside every named workset's root, with a target outside it. Existing primary boxes that
v1.7.x made inside a workset's tree are not moved.

### `create` in a directory connected to a workset is refused

Earlier builds let `create` make a box in a directory connected to a named workset from outside it,
or in a subdirectory of one. That box could not be reached from its path, because the directory
resolves to the named box. `create` now refuses there, with or without `--standalone`. A primary
box made this way appears in `kanibako box list` under the default workset; remove it with
`kanibako box rm <name>` (add `--purge` to delete its box directory as well). Neither form touches
the directory's files, and the named box is unaffected.

### An endpoint is text: remove a `\` you wrote to escape a character in it

**Read this if an `endpoint` in a settings file, or in a `set` you have scripted, contains a `\`.**

**What changed.** `agent.default.endpoint` and every `agent.<node>.endpoint` are text: kanibako reads
them exactly as written in every settings file and stores them exactly as typed at `set`. Earlier
builds read an endpoint as a settings expression, where `@` began a reference, `$` and `~` expanded,
and `\` escaped the next character, so `https://user:key@host/v1` had to be written
`https://user:key\@host/v1`, and `set` refused the unescaped form as a dangling reference. That
`\` is now part of the endpoint and is delivered to the agent.

**What to do.** Remove each `\` you wrote as an escape: `https://user:key\@host/v1` becomes
`https://user:key@host/v1`. An endpoint that referred to another key or variable (`@…`, `$…`, `~`)
must be written out in full.

### `system set agent.<node>.*` writes the system settings file

**Read this if you have run `kanibako system set` or `system reset` on an `agent.<node>.…` key.**

**What changed.** `kanibako system set agent.<node>.<key>=…` used to write the agent's own
`agents/<node>/agent.yaml`, and `system get` read that file first. The `system` verbs now work on the
system settings file alone (`<data>/global/settings.yaml`, under `agent: <node>:`): `set` writes
there, `reset` clears there, and `get` reports only what that file stores. The agent's own file
belongs to `kanibako agent set`, `agent get`, and `agent reset`, which have not changed. The
launch reads both files, and the agent's own file outranks the system file for the same key.

**What to do.** Nothing moves by itself. A value an earlier `system set` wrote is still in
`agents/<node>/agent.yaml` and still applies; read it with `kanibako agent get <node> <key>`, and
clear it with `kanibako agent reset <node> <key>`. `kanibako system get agent.<node>.<key>` now
answers `(not set)` for it. To keep a value at the system scope instead, `system set` it again and
`agent reset` the old copy, since the agent's own file wins while both hold the key.

### Containers are renamed `kb-<workset>-<box>`; a pre-1.8.0 container is invisible

**Read this if any box is running when you upgrade, or if you address a box's container by name.**

**What changed.** A box's container name is rendered from its workset and its box name as
`kb-<workset>-<box>`. A primary box's workset part
is `primary` and a standalone box's is `standalone`, so `primary` and `standalone` are now reserved
workset names. Helper containers and the helper socket are named from the same two parts.

| Box | v1.7.x | v1.8.0 |
|---|---|---|
| primary box `demo` | `kanibako-demo` | `kb-primary-demo` |
| primary box `a_b` | `kanibako-a_b` | `kb-primary-a_b` |
| box `api` in workset `team` | `kanibako-api` | `kb-team-api` |
| standalone box `mybox` | `kanibako-ronin-<escaped root>` | `kb-standalone-mybox` |

There is no alias for the old names. A container v1.7.x started keeps its old name, and the commands
that list running containers see only `kb-` names:

| Command | What it does with a pre-1.8.0 container that is still running |
|---|---|
| `kanibako stop --all` | does not see it: prints `No kanibako containers found.` and exits 0 |
| `kanibako box list` | shows its box as `stopped` |
| `kanibako box ps` | leaves its box out |
| `kanibako stop <box>` | finds no container under the new name; the old one keeps running |
| `kanibako start <box>` | refuses, naming the old container and the command that stops it |

`start` refuses because a launch under the new name would leave two containers running for one
box. Its message names the old container and the container runtime in use, as kanibako found it
(a path, unless `KANIBAKO_DOCKER_CMD` names it otherwise), for example:

```
Error: box 'demo' is still running as 'kanibako-demo', the name it had before the container naming change. Starting it again would leave two boxes running, so this is refused. Stop it, then start it again:
  /usr/bin/podman stop kanibako-demo
```

A box with no recorded name had a container named `kanibako-<first 8 characters of its project
hash>`; `start` refuses such a box before this check, so stop that container by hand with the command above.

A box or workset name that is empty or that the name rule no longer allows (see *Names are ASCII
letters, digits, and `_`*) renders no container name at all. `start` and `stop` refuse such a box and print the command that gives it a
valid name; `box list` lists it as not running; `stop --all` names it once as skipped and continues.

**What to do.** Before or right after upgrading, list the containers that still carry an old name and
stop each one with your container runtime, then start the box again; it comes up under its new name.

```
podman ps --filter name=kanibako-        # or: docker ps --filter name=kanibako-
podman stop kanibako-<box name>          # or kanibako-ronin-<escaped root> for a standalone box
kanibako start <box>
```

`kanibako stop` cannot do this for you: it addresses only the new names.

### `stop --all` removes stopped containers and reports both counts

**Read this if a script reads the output of `kanibako stop --all`.**

`stop --all` now also removes stopped `kb-` containers, so its output lines changed:

| v1.7.x | v1.8.0 |
|---|---|
| `Stopped <n> container(s).` | `Stopped <n> container(s); removed <m> stopped container(s).` |
| `No running kanibako containers found.` | `No kanibako containers found.` |
| `This will stop <n> running container(s):` | `This will stop <n> running container(s) and remove <m> stopped container(s):` |

Each container in the prompt is followed by `(running)` or `(stopped)`.

`stop --all` now exits 1 when any stop or removal fails, after handling every other container and
printing the summary line; v1.7.x exited 0.

### `workset.*` directory keys set with `system set` now reach every reader

**Read this if your system settings file (`<data>/global/settings.yaml`) sets a `workset.*` directory
key such as `workset.boxes`.**

**What changed.** Only the launch used to read these keys from the system settings file; `create`,
`workset connect`, `workset create`, `box list`, and box detection used the default directory. Now
every reader uses the system value, and a working set's own `<workset root>/workset.yaml` still
wins, a `null` there included. A directory key may reference another one (`{workset.boxes}/logs`); a
cycle is refused, naming the chain. A standalone box's `workset.logs` default is now
`{workset.boxes}`, which is the same directory as before, `<root>/box_data/`. A value the system file
holds must also name its working set: see *A working set directory value in the system settings
file must name its working set*.

**What you see.** New boxes go under the directory the system value names. A box an earlier release
created under the default directory is looked for under the system value: `box list` may leave it
out, and `start` reports its box directory gone. Because `workset.boxes` is not at its default,
`start` prints the move instead of a rebuild:

```
Error: box 'proj1' is registered, but its box directory is gone (/srv/kb/…/proj1).
  A launch will not rebuild it — rebuilding a box is a repair, and a repair has to be asked for by name.
  workset.boxes is not at its default, so this box's store need not be where this launch looks for it.
  Its store is still at /home/you/.local/share/kanibako/primary_workset/boxes/proj1.
  Move it, with the box stopped:  mkdir -p /srv/kb/… && mv /home/you/.local/share/kanibako/primary_workset/boxes/proj1 /srv/kb/…/proj1
```

When the old store is not at the default place, the line reads `OLD_STORE`; replace it with the
directory `workset.boxes` used to name. No move is printed onto a path that already exists.

**What to do.** Run the printed move for each box, with the box stopped, or set the key in each
working set's own `workset.yaml` instead and leave the system file without it. A standalone box
cannot be moved this way yet: its launch still looks for the store only at `<root>/box_data`, so
after the move it still refuses, though nothing is lost.

### A working set directory value in the system settings file must name its working set

**Read this if your system settings file sets a `workset.*` directory key to a plain path, or a
command now exits 1 with "does not reach working-set identity".**

**What changed.** Keyspec §0 "Per-owner resources": a directory every working set inherits must spell
the working set into its path, or every working set shares one directory, and same-named boxes in
different working sets share one store. Every working set directory key but `workset.template` is
checked.

- `system set workset.boxes=/srv/kb` exits 1 and writes nothing. A working set's own file may still
  hold a plain path (`workset set <workset> workset.boxes=/srv/kb`).
- A value the system file already holds is refused by every reader that reads it, naming the file.
  A plain `workset.boxes`, `workset.logs`, `workset.vault_ro`, or `workset.vault_rw` is
  read by almost
  every command, `box list`, `create`, and `stop <box>` included; the other keys refuse where they are
  read.
- `box rm --purge`, `box purge`, `box move`, `box convert`, `box extract`, `box duplicate --force`,
  `workset rm --purge`, and `workset disconnect --remove-files` check each working set they touch
  before their first change, and delete nothing when they refuse.
- `start` refuses a per-owner key or bind entry that a settings file of a wider scope holds without
  its owner's identity, naming the file and the entry. An undeclared bind entry's refusal names the
  `system.bindings.*` key to move it to if you mean to share it. Undeclared `agent.<agent>.*` entries
  are not checked.

**What you see.**

```
$ kanibako box list
Error: workset.boxes is set to '/srv/kb' in /home/you/.local/share/kanibako/global/settings.yaml, which would give every working set one shared path, because the value does not reach working-set identity. Same-named boxes in different working sets, and every standalone box, would share it. Nothing was changed. Spell the identity into the value: kanibako system set 'workset.boxes=/srv/kb/{meta.workset.path}'; or run kanibako system reset workset.boxes, then kanibako workset set <workset> 'workset.boxes=…' in each working set. To stop running boxes meanwhile: kanibako stop --all stops every running box even when a settings file is refused; it lists them and asks first. On a first run (no kanibako.cfg yet), these commands refuse too: edit the system settings file by hand.
```

**What to do.** Run `system set` with the spelling the message prints, or run `system reset <key>`
and then `workset set` in each working set. Until then, `stop <box>` refuses and stops nothing;
`kanibako stop --all` lists every running box, asks, and stops them all, and it writes back no
in-box login. It warns once and goes on when a settings file is refused, so it may not name a box
whose name renders no container. To stop one box alone, use the container runtime (`podman stop
kb-<workset>-<box>`).

**On a first run** (no `~/.config/kanibako.cfg` yet), `system set`, `system reset`, `stop --all`, and
`kanibako setup` refuse too, and setup writes nothing. Edit the system settings file by hand: delete
the line or spell the working set into its value.

### 2.108 Binary transforms are selected by the `transform` key

Which binary transform runs for an agent is now chosen by the
`agent.<agent>.transform` key. The claude plugin declares `transform: tweakcc`,
so **claude boxes are unaffected** — the patcher runs exactly as before.

Previously the patcher was gated only on `transform_settings` being non-empty,
so **any** agent with that table set had claude's tweakcc patcher run against
its binary. It now runs only when `transform` names `tweakcc`.

| If you have                                                   | What changes                                                                    | What to do                                                                                    |
|-----------------------------------------------------------------|----------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------|
| A claude box (with or without `transform_settings`)              | Nothing                                                                           | Nothing                                                                                           |
| A goose or codex box with a `transform_settings` table            | claude's patcher no longer runs against that agent's binary, and kanibako warns | Remove the `transform_settings` table from that agent's settings, or set `agent.<agent>.transform` if a transform exists for it |

Running claude's binary patcher against a non-claude binary was never intended;
the key makes the choice explicit rather than inferred.

### 2.109 The flattened directives file: no generated headings, a new link form

Kanibako assembles your directive tree — the kickoff plus everything it imports —
into the single file it hands the agent. The **sources you edit are unchanged**;
what changed is the shape of the assembled artifact.

#### What changed

Each imported chapter used to be emitted under a machine-generated heading
(`## canon_bible_general_directives_ROM_GENERAL_md`), and every reference to it
became a link to that anchor. Chapters are now emitted under **their own**
headings, so the assembled file reads as one outline rather than a list of
slugs.

A new import form both includes a file **and** links to it:

```markdown
1.1 [Identity & Environment](@general/directives/IDENTITY.md)
```

which produces the heading `## 1.1 Identity & Environment` and a link that
resolves to it. Outside a numbered list the display text is used on its own
(`[Release Notes](@notes.md)` → `## Release Notes`). Heading depth is the level
of the heading enclosing the list, plus how deeply the row is nested within it,
so an included chapter always sits **beneath** the section that included it.

Two kinds of file now contribute **no section**: one that is only comments and
whitespace, and an index that is nothing but imports. Their imports are still
followed. When a chapter that a numbered row points at is left out, **the row is
dropped and the rows after it renumber**, so a reader never sees a number
pointing at a section that is not in the file.

#### What you need to do

| If you have | What changes | What to do |
|---|---|---|
| Directive sources using plain `@path` imports | Nothing — `@path` still includes the file exactly as before; it produces no link and no heading | Nothing |
| A hand-written link to a generated anchor, e.g. `[see](#canon_handbook_general_directives_rules_CANON_md)` | That anchor no longer exists, so the link goes nowhere | Point it at the heading the chapter itself generates — that heading's slug, lower-cased with spaces turned into hyphens, which is what `kanibako.scripts.import-directives.gfm_anchor` computes for every emitted heading. A chapter a numbered row pulls in emits its heading with the row's number on it, and the number's dots are dropped with the spaces: a `1.1 Identity & Environment` chapter emits `## 1.1 Identity & Environment`, so its anchor is `#11-identity--environment`. Or convert the import to `[Display Text](@path)` and let the assembler write the link for you |
| A stub chapter that is only comments (the stock `ROM_AGENT.md` / `SYS_AGENT.md` placeholders) | It no longer contributes an empty section, and a numbered row pointing at it is dropped | Nothing, unless you want the section: give the file real content and it reappears on the next reload |
| A numbered index whose rows you refer to by number elsewhere | Numbers can shift when an empty chapter's row is dropped | Refer to chapters by name rather than by number, or give the empty chapter content |

Nothing here requires an edit to a working directive tree. The one case that
breaks silently is a hand-written `#canon_*_md` fragment link, because the
anchor it names is no longer generated.

#### Why

The generated headings were an artifact of assembly, not something an author
chose: they named files rather than subject matter, they nested by accident of
path depth rather than by meaning, and a placeholder chapter produced a heading
with nothing under it. Letting each chapter carry its own heading, and leaving
out what has no content, makes the assembled file say what is actually in it.

### A working set named primary or standalone must be registered again

**Read this if `kanibako workset list` shows a working set named `primary` or `standalone`, in any
letter case, or a case variant of `__PRIMARY__` or `__STANDALONE__` such as `__primary__`.**

**What changed.** These names belong to the primary and standalone partitions (see *Containers are
renamed `kb-<workset>-<box>`; a pre-1.8.0 container is invisible*): a working set called `primary`
would render its boxes' containers as `kb-primary-<box>`, the names primary boxes use. `workset
create` refuses them, and a working set v1.7.x registered under one now refuses at every command
that loads it. `workset list` still shows it, with 0 projects, and `workset rm` still removes it.

**What you see.**

```
Error: Working set 'primary' is registered under a reserved name. … Register the working set again under its directory name; its files stay where they are:
  kanibako workset rm primary --force
  mv /home/you/ws/primary /home/you/ws/<new name>
  cd /home/you/ws/<new name>/workspaces/api && kanibako box remap --force
The first 'box remap --force' imports the working set under its directory name; each one re-points that box at its new path. …
```

**What to do.** Pick the new name and run the printed lines in order. `workset rm` without `--purge`
only unregisters; the tree, its boxes, and their data stay. The `mv` appears only when the directory
itself has a reserved name, since an import takes the directory's name; then the message prints one
`box remap --force` per box whose workspace is inside the tree, which records its moved path. When
the directory keeps its name, each of those lines is `box info` instead. A working set with no box
inside its tree ends with `cd <root> && kanibako box info`, which imports it and then exits 1 saying
you are not inside a project; that is expected. Each box keeps its name and data; its container
becomes `kb-<new name>-<box>`.

### A working set named default must be registered again

**Read this if `kanibako workset list` shows a working set named `default` or `__default__` in any
letter case, such as `Default` or `__DEFAULT__`.**

**What changed.** `default` and `__default__` are the `workset` verbs' name for the primary working
set, so no working set may take one, in any case. `workset create` and the import already refused
them; a working set a pre-1.8.0 release registered under one kept loading, and its boxes' containers
took `kb-Default-<box>`. It now refuses at every command that loads it.

**What to do.** Pick the new name and run the printed lines in order (`mv` the directory, then one
`box remap --force` per in-tree box; a working set with no box inside ends with `cd <root> && kanibako
box info`). `workset rm Default` reads the name as the primary working set, so the message prints no
`workset rm` line.

**What remains.** Nothing to clean up by hand. Since `workset rm` cannot reach the old entry,
kanibako removes it: the first command that reads the registry after the `mv` finds its directory
gone, drops the entry, and prints a note naming it and its path. An entry under one of these names
that points at the primary working set itself is dropped the same way, with no refusal and nothing to
move. Only the registry entry is removed; no file under that path is touched.

---

### 2.109a Standalone boxes: a relocated store is read where it is, and never deleted for you

**Read this if you have ever set `workset.boxes` in the root workset file of a standalone box.**

**What changed.** `workset.boxes` is a repointable workset key, and its standalone value is the
`{meta.workset.path}/box_data` *default* — so `box_data` named a standalone box's store only
while the key was unset. Home, the box-scope settings file, both standalone teardowns, and the
`box rm` purge composed the leaf directly, so a hand-repointed store was read from a directory
the box did not use. All of them now resolve the key.

Two things follow that are worth stating plainly.

**A teardown no longer deletes a store that does not sit strictly below the box root.** The
resolved store is compared with the root as *resolved paths*, so a `workset.boxes` that spells
its way out of the tree — a `..` segment, or a parent component that is a symlink elsewhere —
counts as outside, and so does the root itself. Where the store lies outside the root it is a
directory you nominated, so `box rm --purge`, `kanibako box purge`, and the `box move`/`convert`
source teardown leave it and name it on screen.

That is the same line a relocated `vault_ro`/`vault_rw` arm already took; both Notes are written
out under **Housekeeping: renames you almost certainly don't carry**. Before, a relocated store
survived but silently, and the leftover `<root>/box_data` was deleted instead — a directory the
box had stopped using. A store lying strictly *below* the root is still removed, relocated or
not.

**What each door leaves behind differs, so read the one you use.**

| Door | Store not strictly below the box root |
|---|---|
| `box rm --purge` | the box's root settings file is kept, and the box is left whole |
| `kanibako box purge` | the box's root settings file is kept, and the box is left whole |
| `box move` / `box convert` | that file is removed — the box has left; the store stays where it is and is named |

A store removed by any of them takes that root file with it: with the store gone the root is no
longer a box, and the file carries the repoint. Remove it by hand only if you are removing the
whole box.

**Detection changed in the same release, and it no longer looks for `<root>/box_data`.** A standalone
root is the root whose own `<root>/registry.yaml` holds the standalone mark. `<root>/box_data`
is the default leaf of the `workset.boxes` key, not a marker, so a box whose store was relocated is
discovered whether or not `<root>/box_data` still exists.

**What to do.** For a box you already relocated, nothing must change: move the data to the path
`workset.boxes` names. `<root>/box_data` is then an ordinary leftover directory — yours to keep or
to remove, and removing it does not un-detect the box. If you want the relocated store gone,
remove it yourself with the path from the Note. A box with no `workset.boxes` entry is
unaffected — its resolved store is `<root>/box_data`, exactly as before.

---

### 2.110 File-drop plugin directories are no longer a discovery route

**Read this if you ever wrote an agent plugin as a `.py` file dropped into a `plugins/` directory.**

**What changed.** Plugins load only from installed packages: the `kanibako.agents` entry-point
group, plus the `kanibako.plugins.*` namespace scan. Neither of these directories is read anymore:

| where a dropped `.py` used to load | now |
|---|---|
| `{config.data}/plugins/` (by default `~/.local/share/kanibako/plugins/`) | never imported |
| a box store's `plugins/`: `<workspace>/box_data/plugins/` for a primary or named box, the store's own `plugins/` for a standalone box | never imported |

**Why.** A plugin is host code. Those directories ran it on most commands with no install step.

**What you must do.** Nothing if your agents came from `pip`. Otherwise package the plugin and
install it (`pip install .`), then delete the `.py` files from those directories; nothing reads them
and nothing warns. A minimal `pyproject.toml`:

```toml
[project]
name = "my-kanibako-agent"
version = "0.1.0"
dependencies = ["kanibako-cli"]

[project.entry-points."kanibako.agents"]
myagent = "my_agent:MyAgentTarget"
```

See *Packaging* in [docs/writing-targets.md](docs/writing-targets.md).

### Two working sets on one `workset.logs` directory are refused without `--force`

**Read this if two working sets write their box logs into one directory**, through their own
`workset.logs` values or through one value in the system settings file such as
`{meta.workset.path}/../logs`.

**What changed.** `workset set`, `system set`, `workset reset`, `system reset`, and `workset create`
refuse (exit 1) a change that would land two working sets, the default one included, on one logs
directory, and name the working sets. Values are compared as the directories they resolve to, so two different
spellings of one directory collide. A `null` `workset.logs` names no directory (see *A
`workset.logs` of `null` means no logs*), so it never collides. A share that already exists is
not refused until a write moves one of its working sets.

**What to do.** Give each working set a logs directory of its own. To keep a deliberate share,
add `--force` to the command; `workset create --force` means only that. Under a forced share,
`box purge`, `box rm --purge`, and `workset disconnect --remove-files` keep a log file that a
same-named box in another working set also writes, and print its path; delete it yourself if it
is yours.

---

### 2.111 A duplicate or convert keeps a symlinked workspace or vault as a link

**`box duplicate --to standalone` of a workset box.** The workspace is now at `<dst>/workspace/`, not `<dst>/`.
If that workspace's root is a symlink, the new box's `<dst>/workspace/` is a link to the same target, so both boxes
write the same files; copy the target yourself if you need an independent copy.

**`box duplicate --to primary` of a box whose workspace root is a symlink.** The destination is now a link to the
same target instead of a copy of its contents. The new box keeps its own name, store, home, and journal entry; only
the workspace files are shared.

**A box is identified by its path, not the path's resolved target.** `box info <path>`, a launch, and every registry
lookup compare the path as given, so two boxes linking one target answer for themselves. With no box argument the
current directory is the one the shell reports (`$PWD`), and a relative path such as `.` is taken from it. A
directory reached through a different symlink than the one the box is registered under is not that box: from
`~/alias/project`, where `~/alias` links the parent of a box registered as `/data/project`, kanibako reports no box
and a launch does not create one. Name the box, or run from its registered path (`cd -P` drops the link from the
shell's path).

Boxes, working sets, and connected directories registered before this release were stored under the resolved path,
even when they were created through a link; `box list` and `workset list` show the stored path. Working from a link
to one of them now finds no box. For a primary box, `box create` there makes a second box that shares the files;
inside a working set's tree it is refused. Run from the stored
path, or name the box. New registrations store the path as given, including a working set kanibako imports when it
finds one and a member connected inside a working set's tree. `workset connect` with no `--name` names the box after
the path's last component, not its link target's.

A standalone box follows the same rule: its identity is the path it was created or registered at, as given. One
registered through a link before this release holds the resolved path, and from any other link kanibako refuses to
import it a second time and names the path to work from. Work from the resolved path, or register it again at the link:
`kanibako box rm <name>`, then `kanibako box register <link>`. Nothing falls back to the resolved spelling.

**`box convert` of a box whose vault directory is a symlink.** The converted box's vault is now a link, either to the
same target or to its landed place when the target moved with the box. Before, it was a copy of the target's
contents. Deleting the original target now affects the converted box. A target inside a tree the convert deletes is
still copied, with a warning.

### A box named after its directory must have a valid box name

Through v1.7.x a box named after its directory took the directory name as it was, so `my project`, `2048`, or
`q$(touch x)` made a box whose name breaks the box-name rule. Now kanibako writes `_` for each `-` and `.` in the
directory name (a directory named `kanibako-cli` gives the box `kanibako_cli`), and a name that still breaks the rule is refused
with the rule it breaks, before anything is written, by:

- `create`, `workset connect`, `box duplicate --to named`, `box extract`, `box move`, and `box convert --default`
  with no `--name`. Each prints its own command ending in `--name` and the name's `_` spelling, or
  `--name <new-name>` when it has none, for example `kanibako create ~/my\ project --name my_project`.
- `box duplicate` to a primary box (the default, or `--to primary`), which asks for a destination directory whose
  name is a valid box name. `--name` does not name a primary duplicate.
- `fork` inside a box, which puts the fork in the directory `<directory>.<fork name>` and names its box
  `<directory>_<fork name>`. A bad fork name asks for another; a box whose directory name breaks the rule prints
  the `box move` command that moves it to a new directory.

`create --name` takes the same rule as before; `workset connect --name` and `box duplicate --to named --name` now
take it too. An older box with such a name keeps it until you rename it with
`box convert <path> --default --name <new>`, or `box move <path> <new-path> --name <new>` in a workset tree.

### A box name is ASCII-only

A box name is 1–64 characters, each an ASCII letter, digit, or `_`, and does not start with a digit (see *Names
are ASCII letters, digits, and `_`*). Through v1.7.x any Unicode letter or digit passed (`café`, `日本語`), and the
box then failed at `start`: its container name `kb-<workset>-<box>` must match podman's
`[a-zA-Z0-9][a-zA-Z0-9_.-]*`. Now `create --name café` is refused with the character it breaks on,
and a box named after a directory named `café` is refused like any other directory name that breaks the rule
(see *A box named after its directory must have a valid box name*). The refusal offers the ASCII spelling as a
command to run: Latin letters lose their accents and kana are written in Hepburn, so `café` gives `--name cafe`
and `かに` gives `--name kani`. Kanji has no spelling, so a name holding it asks for a new one.

A box created under such a name before this release keeps working: each command that resolves it warns that the
name does not meet the naming rules, and the box is found by its path, not its name. Rename it as
the section above shows.

A standalone box's name follows its directory, so one in a non-ASCII directory changes its name as if the
directory were renamed: `café` goes from `<kuid>_caf_` to `<kuid>_cafe`, `かに` gives `<kuid>_kani`, and `東京` is
refused until the directory gets an ASCII name; stop such boxes before upgrading,
and move their channel folders as *A standalone box's name keeps its project directory's case* shows.

### Names are ASCII letters, digits, and `_`

**Read this if a box, workset, agent, persona, or harness name holds `-` or `.`, or starts with a digit.**

**What changed.** A box, workset, agent, persona, or harness name is 1–64 characters, each an ASCII letter, digit,
or `_`, and does not start with a digit. Through v1.7.x a box name could hold `-` and `.`, a workset name had no
rule at all, and a persona or harness name could hold `-` and any Unicode letter.

- **A name you type** with any other character is refused, and the refusal offers its `_` spelling:
  `create --name my-box` offers `--name my_box`, `workset create --name my.set` offers `--name my_set`, and
  `--agent kimi-k3+claude` offers `kimi_k3`. A non-ASCII name is offered its ASCII spelling, as before.
- **A name kanibako derives** writes `_` for each `-` and `.`: a box or workset named after its directory
  (a directory named `kanibako-cli` gives `kanibako_cli`), a fork box (`<dir>_<name>`), and a standalone box's directory part. The
  directory keeps its own spelling.
- **A plugin** whose harness name breaks the rule is skipped with a warning naming its `_` spelling, like a
  plugin with a reserved name.

**What a v1.7.x name does now.** A box or workset whose stored name holds `-` or `.` is a legacy name. A command
that resolves the box warns that the name does not meet the naming rules and finds it by its path only. Typed as a
name (`my-box`, `ws.1/mem-1`), it reaches no box: each command that looks a box up names the box's path and the
command that gives it a valid name. `start` and `stop` refuse it, because it renders no container name, for example:

```
Error: box 'my-box' has no container name: box name must not contain '-'; names are 1 to 64 ASCII letters,
digits, or '_', and do not start with a digit. Give the box a valid name, then try again:
  kanibako box convert /home/you/my-box --default --name my_box
```

A box in a legacy workset is refused the same way, naming the workset and the commands that move the box into a
workset with a valid name. A standalone box in a directory named `my-proj` re-derives its name as `<kuid>_my_proj`.
If it is registered, its registry entry keeps the old name `<kuid>_my-proj`, which no longer reaches it: `box list`
shows the old name, and `box info <kuid>_my-proj` names the box's path. Stop such boxes before upgrading, then
register each one again and move its channel folders as *A standalone box's name keeps its project directory's case*
shows:

```
kanibako box rm <path>
kanibako box register <path>
```

A persona whose name holds `-` makes `kanibako agent list` fail as a whole, with a refusal that names it, until you
rename its folder to the `_` spelling; its settings stay:

```
mv <data>/agents/my-p+claude <data>/agents/my_p+claude
```

**What to do.** Rename each such box with the command its refusal prints, and recreate a workset whose name holds
`-` or `.` under its `_` spelling, then move its boxes into it with `kanibako box convert <path> --workset
<new name>`.

### 2.112 A standalone box is named by its directory; `--name` is refused

A standalone box's name is `{workset.kuid}_{leaf of its directory}`, and that string is
also its registry key — one carrier, not two. Before, `--name` fed the key while the box's
own name was recomputed from the directory, so `box list` and `box info` could disagree on
one box: a box in `~/proj` created with `--name sabox` listed as `kh3vv_sabox` and reported
as `kh3vv_proj`.

**`--name` is now refused on every standalone door**, not silently dropped — a flag you typed
that does nothing gets an answer, not silence:

```
Error: a standalone box is named 'kh3vv_proj' after its directory; rename the directory to rename the box
```

Refused on `create --standalone`, `box create --standalone`, `box move`, `box convert
--standalone`, `box duplicate --to standalone`, and `box extract`. Two spellings pass as
no-ops because they ask for what the box gets anyway: the bare directory name (`--name proj`)
and, where the box already has a kuid, the full `kh3vv_proj`. To rename a standalone box,
rename the directory.

**If your box is already registered under a `kuid_<other>` key**, the cure is to register it
again. This is verified end to end — after it, `box list` and `box info` agree and the old
key is gone:

```
kanibako box rm <old key>
kanibako box register <path>
```

`box rm` without `--purge` keeps your files and the box's metadata; it only unregisters.

⚑ **`box register <old key>` works too** — you can paste the cure `box rm` printed verbatim.
Registering a standalone box by NAME re-composes the key from the box's own stored
`workset.kuid` and its directory leaf, so `box register kh3vv_sabox` lands `kh3vv_proj`, not
the stale name you typed. Both doors produce the same key; neither trusts the spelling you gave.

Until you run it, each reader behaves like this with a divergent key — none of them lose the
box, because every one of them addresses it BY key:

| What you run | What it does with the old key |
|---|---|
| `box list` | prints the old key as the name — the disagreement you came here about |
| `box info <path>` | shows the recomposed name; it never read the key |
| `start <name>` | key-addressed: the old key starts the box, the recomposed name does not resolve |
| `stop --all` | stops it correctly through the key, reporting the old spelling |
| `clean`, `box rm`, `workset disconnect` | reverse-resolve root → key and retire that key; correct |
| `box register <path>` | writes the composed key — this is the cure above |
| `box register <old key>` | also writes the composed key; the typed key is only a lookup, never the stored one |

**A moved root.** `box move` re-keys the entry, so the name follows the directory and the
registry agrees. The **kuid is carried**, not re-minted: a box that was `kh3vv_proj` and is
moved to `~/elsewhere` becomes `kh3vv_elsewhere` — same prefix, new leaf — where before it got
a fresh prefix and became an unrelated identity. A move that keeps the leaf keeps the whole name.
If you moved the directory yourself with `mv`, `box list` shows the old entry
as `missing` rather than a wrong name, and `box info <new path>` picks the box up under its new
composed name — but `box remap <old name> <new path>` does NOT work here (it resolves the old
name to the dead path), so use `box rm <old key>` and `box register <new path>`.

---

### 2.113 Vault snapshots are per-box; a restore keeps a copy of what it replaces

**What changed.** Vault snapshots used to be named by UTC timestamp alone and filed in a `.versions`
directory beside the box's own `vault/rw` — that is, `<vault base>/vault/rw/.versions` for a primary or
named box, and `<project>/vault/.versions` for a standalone one. Every primary and named box's `rw` is a
direct child of the same vault base, so all primary boxes shared one store, and so did all named members
of one workset; only a standalone box was isolated, because its store sits inside its own project tree.
Measured before the fix: `box vault list` on one box listed another box's snapshots, `box vault restore`
on one box installed another box's data and destroyed the first box's own files at exit code 0 with no
warning, and `box vault prune` on one box deleted another box's snapshots. Two boxes snapshotted inside
the same second also landed on the same name and merged into one directory holding both boxes' files.

Snapshots now live in a per-box store, `.versions/<box-name>/<timestamp>`. `list`, `prune`, and
`restore` traverse only the addressed box's own store, and `restore` refuses a snapshot that belongs to
a different box, naming the owner.

**The base remembers its layout.** The first time kanibako converts a `.versions` base it writes a
`.versions/.layout` marker in it, and once that marker is present the old flat-name detection never runs
again. This matters because a box name can itself look like a timestamp — `20200101T000000Z` is a legal
box name — and a box can be called `unsorted`. The bucket for unattributable data is therefore named
`.unsorted`, which no box name can reach, and the marker retires the name match after the one conversion
it is for, so a timestamp-named box's store can never be swept into the bucket by some other box's pass.

**What you must do.** Nothing for new snapshots. If you have snapshots taken before this change, they
are split automatically the first time you run `box vault list`, `prune`, or `restore`:

| Your situation | What happens |
|---|---|
| Standalone box | Its legacy snapshots are provably its own (the store is inside its project tree) and move into its box store. They stay listed and restorable by name. |
| Primary or named box | The old store never recorded which box wrote a snapshot, so the owner cannot be proven. Those entries move to `.versions/.unsorted`. |

`.versions/.unsorted` is **listed** by `box vault list` under a heading of its own, is **never deleted**
by `prune` — not even `--keep 0` — and is **not restorable by name**, because its owner is unknown. The
refusal prints the on-disk path so you can recover a file from it by hand. If you know which box a
legacy snapshot belonged to, move that directory into the box's own store and it becomes a normal
snapshot.

**A rename carries the store.** A box's snapshots are keyed on the box, so `box move` and `box convert`
move `.versions/<old-name>` to `.versions/<new-name>` with the box, across bases when the convert moves
the vault. A standalone box's store lives inside its own tree, so renaming that directory by hand carries
the store but not its key; the box adopts it on the next vault command, matching on the kuid, which is
the half of the name that survives a rename. Nothing is adopted when the tree holds more than one store
carrying that kuid, and nothing is overwritten where the destination name is already taken — the entries
merge under a suffixed name instead.

**A restore is now undoable.** `box vault restore` snapshots the current contents into your box's store
before replacing them, so the copy it displaces is no longer the only copy; restoring that safety
snapshot puts the displaced work back. If the safety copy cannot be made, the restore does not run and
says so instead of failing with a traceback. The confirmation prompt no longer says the operation cannot
be undone. ⚑ Note that the safety snapshot counts toward the retention limit, and a box launch takes an
automatic snapshot that prunes to five: a safety snapshot you make today is therefore gone after five
starts of that box. Keep one more than you think you need if you want the undo to outlive that.

A snapshot taken in the same second as one that already exists gets a `-2`, `-3`, … suffix so the two
copies stay separate. Those names do not parse as timestamps, so `box vault list` shows the raw name in
the time column rather than a formatted one.

### Your image-baseline overlay moved to `<config.data>/global/`

Your own image-baseline overlay is read from `<config.data>/global/image-baseline.yaml`
(`~/.local/share/kanibako/global/image-baseline.yaml` by default) and follows a `config.data`
repoint. `~/.config/kanibako/image-baseline.yaml` is no longer read, so the packages it adds drop out
of `kanibako baseline` and `kanibako start`'s baseline check. `/etc/kanibako/image-baseline.yaml`
is unchanged.

Move the file:

```bash
mkdir -p ~/.local/share/kanibako/global
mv ~/.config/kanibako/image-baseline.yaml ~/.local/share/kanibako/global/
```

If you repointed `config.data`, move it under that directory's `global/` instead.
`kanibako rig diagnose` names a file left at the old path and the path to move it to.

### Helper peer links are gone; helpers talk through the hub

**Read this if a helper script or prompt reads or writes `~/peers/`.**

**What changed.** A helper no longer gets `~/peers/`, and the parent no longer creates
`~/helpers/channels/`. The links in `~/peers/` pointed at paths that were not mounted into the helper,
so nothing written there ever reached a sibling. `kanibako box helper list` no longer has a `PEERS`
column, `box helper spawn` no longer prints `peers:`, and a helper's `state.json` no longer has a
`peers` entry.

**What to do.** Send a sibling a message through the hub: `kanibako box helper send N "..."`. To
share files with every helper, use the broadcast directory, `~/all/` in a helper. A
`~/helpers/<N>/peers/` left by an older spawn goes when `box helper cleanup N` removes that helper's own
tree. Cleanup does not touch `~/helpers/channels/`; delete a leftover one by hand.

### A new claude box turns off the session-link trailer

This version ships `"sessionUrl": false` in the claude box seed `~/.claude/settings.json`, beside the
empty `commit` and `pr`, so a commit or PR made from a Remote Control session carries no
`Claude-Session` trailer or link.

**Upgrading does not change your existing copies.** A new box seeds from the host copy,
`~/.local/share/kanibako/agents/claude/template/box/home/.claude/settings.json` (unless you
repointed `config.data` or `config.agents`). The installer treats that file as yours and
writes it create-if-absent, so an upgrade keeps the old one, and so does
`kanibako setup --refresh-templates`. Each box's own file is seeded once, at create, and kept after.

**To take the change,** add the line to the `attribution` block of the host copy (for new boxes) and
of each existing box's `~/.claude/settings.json`:

```json
"attribution": {
  "commit": "",
  "pr": "",
  "sessionUrl": false
}
```

Or delete the host copy and run `kanibako setup --refresh-templates`, which lays the new file because
it is then absent. That discards your edits to the file, and the refresh also replaces edits to other
shipped templates. Plain `kanibako setup` re-lays it without asking only when it would update no
shipped file; otherwise it prompts, and a headless run skips (see
"A store set up by `1.8.0rc2` has a broken comms hook, and upgrading does not replace it").

### A login shell in an older box cannot find `claude`

**Read this if `bash -lc claude` or `sh -lc claude` in a box says `claude: not found`.**

**What changed.** A login shell's `/etc/profile` resets `PATH`, dropping `~/.local/bin`, where the agent
binary is bound. A new box's `~/.profile` now puts it back. That file is seeded once, at create, so a box
created by v1.7.2 or an earlier 1.8.0 build keeps its old `~/.profile`, and upgrading does not change it.

**What you must do.** In each such box, run once:

```sh
echo 'case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) PATH="$HOME/.local/bin:$PATH"; export PATH ;; esac' >> ~/.profile
```

### Credential writeback checks the box's file and keeps a backup

**Read this if a box's credential file is a symlink, or if you keep files named `*.bak` beside your
credential store.**

**What changed.** When a session ends, a box's credential file (claude `.credentials.json`, codex
`auth.json`, goose `secrets.yaml`) replaces the store copy only if it parses as that agent's format: JSON
with a `claudeAiOauth` object for claude, a non-empty JSON object for codex, a non-empty YAML mapping for
goose. A box file that is a symlink, or sits under one, is refused. A refusal keeps the store copy and
logs a warning naming the box file. Any synced file a writeback changes keeps its previous content as
`<file>.bak` (0600), overwriting the last one.

**What to do.** Nothing, unless you linked a credential file inside a box home: make it a regular file,
or the store stops receiving that box's logins. To undo a bad writeback, copy `<file>.bak` over the file.

### A box in a workset that does not sync globally syncs with the global store

**Read this if a workset sets `workset.auth.global_sync: false`, or if `system.auth.share_allowed`
is false while a workset allows sharing.**

**What changed.** A box in a workset with `global_sync: false` that may also sync globally
(`system.auth.share_allowed` and `box.auth.global_enabled` true, the defaults) now syncs its
credentials with the global store (the host home), as the spec's `meta.box.auth.workset_active`
says. Before, it synced with the workset store. A box with `box.auth.global_enabled: false` still
syncs with the workset store. Separately, a workset store no longer syncs with the host when
`system.auth.share_allowed` is false.

**What happens to an existing box.** If the host login is newer, the next start replaces the box's
login with it, with no backup in the box; the box's old login survives only in
`{workset.auth.path}/<agent>/`, which the box no longer reads, so recover it from there. If the
box's login is newer, its next stop writes it over the host login; the host's old login is kept as
`<file>.bak`.

**What you must do.** To keep a box on the workset store, set `box.auth.global_enabled: false` for
it before you upgrade or start it.

### The tweakcc cache mounts at `~/.kanibako/cache/tweakcc` in the box

**Read this if you use tweakcc and a script in a helper box reads the patched-binary cache, or if you
want the old cache's disk space back.**

**What changed.** In v1.7.2 only helper boxes saw the tweakcc cache, read-only at its host path
(by default `$XDG_CACHE_HOME/kanibako/tweakcc`). The cache is now the claude plugin's
`agent.claude.caches` entry: the box and its helpers mount it read-write at
`~/.kanibako/cache/tweakcc`, and the host directory is `agents/claude/caches/tweakcc` under your agent store. The patched agent binary's own
mount is unchanged.

**What happens on the first start.** The new host directory starts empty, so kanibako patches the
binary once more and caches it there.

**What you must do.**
- A helper script that read the old path should read `~/.kanibako/cache/tweakcc`.
- The old `$XDG_CACHE_HOME/kanibako/tweakcc` is no longer read; delete it if you want the space back.

### The VS Code panel uses the box's own permission setting

**What changed.** A start no longer writes the box's `access` tier into the agent's own config file:

| Agent | File | Key | How the launched agent gets the tier |
|---|---|---|---|
| goose | `~/.config/goose/config.yaml` | `GOOSE_MODE` | the `GOOSE_MODE` environment variable |
| claude | `~/.claude/settings.json` | `permissions.defaultMode` | a flag: `--dangerously-skip-permissions`, `--permission-mode acceptEdits`, or `--permission-mode default` |
| codex | `~/.codex/config.toml` | `approval_policy` | flags: `--dangerously-bypass-approvals-and-sandbox`, `-c approval_policy="on-request" -s workspace-write`, or `-c approval_policy="on-request" -s read-only` |

The variable and the flags override the file. A panel is started by VS Code without them, so it uses the file's
value, or the agent's default if there is none. goose's default is `auto`, which runs tools without asking, so the
panel of a `restricted` goose box whose file has no `GOOSE_MODE` runs at `auto`. A new claude box's file comes
from the seed template, which sets `bypassPermissions`, so its panel runs without prompts at every tier. codex's
`restricted` was `approval_policy = "untrusted"`, which codex 0.158 no longer accepts; it is now `on-request` with
a read-only sandbox. kanibako still forces codex's `sandbox_mode = "danger-full-access"` in the file, because a
nested sandbox hangs the panel.

**What you must do.** To set a panel's mode, set the key in the file. For goose, set `GOOSE_MODE` in the box's
`~/.config/goose/config.yaml` (*goose's `config.yaml` stays in the box, and `custom_providers/` is not synced*). For claude, edit the box's
`~/.claude/settings.json`. For codex, set `approval_policy` in the box's `~/.codex/config.toml`. A box started
under an earlier release keeps the value kanibako last wrote there. For a codex box started at `restricted`, that
value is `approval_policy = "untrusted"`, and codex 0.158 refuses it in the panel ("no longer supported"). Change
the line to `on-request` or delete it. The CLI is unaffected, because its flag overrides the file.

### Removing a running box is refused, and `--force` does not override it

**Read this if a script removes boxes or working sets with `--force`.**

**What changed.** `box rm <box>`, `workset disconnect <workset> <box>`, and `workset rm <workset>` used to
deregister a running box, whose container then ran on with no box name to stop it by. They now ask the
runtime first and refuse a box that runs or holds its lock, naming its `kanibako stop` command; `workset rm`
names every running member. `--force` skips only the question; it no longer removes a running box. The
per-box purges keep their override: `box rm --purge --force`, `box purge --force`, and
`workset disconnect --remove-files --force` still go ahead with a warning. `workset rm --purge --force`
refuses a running member.

**What you must do.** Stop the box first (`kanibako stop <box>`, or `kanibako stop --all`), then remove it.

### Every command reads an agent settings file's own values

**Read this if an agent settings file (`agents/<agent>/agent.yaml`) sets a value directly under `self:`, such as
`model` or `allow_helpers`.**

**What changed.** Some commands read such a file's categories (`env`, `bindings`, and the rest) but not the values
set under `self:`. They now read the whole file, as an agent launch does:

- `kanibako shell` and `start --entrypoint` honor `agents/shell/agent.yaml`: `allow_helpers: false` there turns
  helpers off, and a `{agent.shell.<key>}` reference resolves to the file's value.
- Image sharing, the helper hub, and the spawn budget see the file's values, so a `{agent.<agent>.<key>}`
  reference in their settings agrees with the launch.
- `config reset` names an agent-file value, with its tier `agent`, as the value now in effect.
- On a plain-shell box, the launch's early decisions read the shell file's `endpoint` and `model`.

A value an agent launch already refuses (an undeclared key, a bare relative `canon` or `template`, a reference
that does not resolve) now stops `kanibako shell` and `box info`, naming the key and the file. `config reset`
still resets, then reports only the clear; `agent info` warns and shows the built-in label; `stop` warns and skips
the credential writeback, and creds-watch exits with that warning. An agent launch with an undeclared key reports
it in the settings engine's wording, which also names the key and the file. A reserved name inside
`transform_settings` (`items`, `get`, `update`, …) is still refused, now naming the file.

The file's values are read as written. A `run_args` written as a string, such as `run_args: --a --b`, shows as
written in `box show --effective`, and an `{agent.<agent>.run_args}` reference in a value you set (for example with
`kanibako system set`) yields that string, not a list of words. A bare `run_args:` is no longer shown as an empty
value. The read-back `meta.box.agent.run_args` follows the same rule: the string as written, and `null` for a bare
`run_args:`, where it read `[]`. The agent's command line is unchanged in every case.

**What you must do.** Fix or remove the value the error names, in the file it names.

### 2.114 A launch that creates a box saves its flags

**What changed.** Only on a launch that creates the box, the shadowing flags you pass now become
the box's stored settings, all alike: `--agent` (as `pref.system.agent`), `-M` (as
`pref.agent.<agent>.model`), `-N`/`-C`/`-R` (`continue_mode`), `-S`/`-A` (`access`), `--image`/`--rig`,
and `--share-images`. `create --agent` and `create -i` already did; `start` and `shell` now do too when
they create the box (a workset member's first launch after `workset connect`). `-e VAR=value` is saved
as `box.env.VAR`, unless another scope's `env` key or any `secret_path.VAR` key already sets `VAR`: that
launch now stops, naming the key (the box is already created and registered with its other flags saved,
and no `-e` value is saved), because a second key naming one variable refuses every later launch.

On a box that already exists nothing changes: every flag applies to that one launch, and the box's
settings file is not touched.

**What you must do.** Nothing, unless you relied on a creating launch's flags being one-off. To undo a
saved value, `kanibako box reset <key>` in the box. For a refused `-e`, drop it, or set the `env` key the
error names (for a `secret_path` key, change the file it points at, or remove it and set `box.env.VAR`).

### 2.115 `workset connect --force` removes a standalone box's marker

**Read this if you connect standalone boxes into a working set with `--force`.**

**What changed.** A box is in one working set only. `workset connect --force` on a standalone box
already moved its `standalone:` registration into the working set; it now also deletes the box's
root `registry.yaml` mark. Only that file goes: `workset.yaml`, its `workset.kuid`, your settings,
and every directory stay. If kanibako cannot delete the file (it is a symlink, or read-only), it
warns, keeps it, and connects the box anyway; it is the working set's box all the same.

`workset disconnect` writes nothing back. The box ends like any disconnected member: unregistered,
its files where they are, and the printed `kanibako workset connect` cure re-adopts it without
`--force`. Before, it stayed a standalone box, unregistered.

**What you must do.** Nothing. After a disconnect the directory is not a box, and nothing makes it
the old standalone box again. To make a new standalone box there, move `box_data/` out of it first
(`box create --standalone` refuses while it is there); then `kanibako box create --standalone <path>`
seeds a new home.

### The workset registry is a fixed file, and a standalone box is marked in it

**Read this if you set `workset.registry`, or a 1.8.0 development build made one of your standalone
boxes.**

**What changed.** `workset.registry` is no longer a setting. A working set's box registry is the
read-only `meta.workset.registry`, fixed at `<workset root>/registry.yaml`. A standalone box is
marked by that file holding only `__STANDALONE__` (any case, surrounding whitespace ignored), which
`create --standalone` writes. A `registry: null` line under `workset:` marks nothing any more.

**What happens if you do nothing.** A stored `workset.registry` stops the command with exit 1, naming
the file and the cure; a box settings file drops it with a warning. kanibako converts nothing:

```
'workset.registry' is RETIRED and is still set in the workset settings file <root>/workset.yaml (as `workset: registry:`). The workset registry is now meta.workset.registry, fixed at <workset root>/registry.yaml, and no file sets it.
  Fix, by hand: that null marked a standalone box, which <root>/registry.yaml now marks by holding only __STANDALONE__: write that file, then remove the line. See MIGRATION.md § "The workset registry is a fixed file, and a standalone box is marked in it".
```

**What you must do.**

- A standalone box: write the mark, then delete the `registry: null` line from `<root>/workset.yaml`:
  ```bash
  printf '__STANDALONE__\n' > <root>/registry.yaml
  ```
- A working set that pointed `workset.registry` at another file: move that file to
  `<workset root>/registry.yaml`, then delete the `registry:` line.
- Anywhere else, the system settings file included: delete the line.

### An unregistered directory in a working set is not a member

**Read this if a working set holds a project directory you never connected or created.**

**What changed.** Membership is the working set's `registry.yaml` alone. A directory under
`workset.workspaces` that it does not list is no member: its bare name inside the working set and
`<workset>/<name>` no longer reach it; a bare name falls through to the rest of the lookup. A
`workset.workspaces` outside the working set's root is in the working set only where a member's
workspace holds the directory; elsewhere kanibako finds it as if outside the working set.

**What to do.** Connect it: `kanibako workset connect <workset> <workspaces-dir>/<name>`.

### 2.116 `-e` beats a `secret_path` key

**Read this if you pass `-e VAR=value` for a variable a `secret_path.VAR` key also delivers** — a
persona's token pointer included.

**What changed.** The box used to get the secret file's value: the box exported it at agent start,
after the `-e` value was set, so the file won. Now the `-e` value wins for that launch, as `-e`
beats every other key. kanibako does not mount the secret file for that variable on that launch.
The `secret_path` key is unchanged, and the next launch without `-e` mounts it again. The persona
check before a launch reads the same value: a persona token given only by `-e` is accepted, and the
endpoint check sends the `-e` value, not the file's. An empty `-e` value does not count as a token.

A launch that creates the box still stops on such a `-e` (see *A launch that creates a box saves its
flags*).

**What you must do.** Nothing, unless you passed a `-e` for a variable that a secret also set and
relied on the secret winning. Drop that `-e`.

### 2.117 References are braced: `{a.b.c}` names a key and `{$NAME}` a variable

**Read this if a value you wrote in a config or settings file holds `@`, `$`, `{`, `}`, or `\`.**

**What changed.** A reference is written in braces. `{a.b.c}` is the value of the key `a.b.c`, and
`{$NAME}` is the value of the variable `NAME` (`AGENT`, `WORKSET`, `TERM`, `COLORTERM`, or an
`XDG_*` name). The braces end the name, so text can follow it: `{meta.box.name}.jsonl`.

- **An old spelling stops the command, for this release only.** A bare `@a.b.c` that names a
  declared key or starts with one (`@meta.box.name.jsonl`), and a bare `$NAME` that names a known
  variable, are refused by name, and the message gives the braced spelling. So are `@{a.b.c}` and
  `${NAME}`: `@{a.b.c}x` used to mean the value of `a.b.c` followed by `x`. Once the guard is gone,
  a bare `@a.b.c` or `$NAME` is plain text, `@{a.b.c}x` is a literal `@`, the value, and `x`, and
  `${NAME}` is a literal `$` followed by a reference to the key `NAME`. The guard reads only
  settings values; a path kanibako is given, such as a project directory named `q@box.image`, and a
  persona's values are kept as written.
- **`@` and `$` are ordinary characters.** Any other text holding them is kept as written:
  `user@host`, `https://user:key@host/v1`, `$HOME/bin`. `HOME` is not a kanibako variable, so the
  box gets those characters and its own shell may expand them.
- **A literal brace is doubled.** `{{` is a literal `{` and `}}` a literal `}`. If `a.b` is `x_x`,
  `{{ {a.b} }}` resolves to `{ x_x }`. A lone `{` or `}` is refused by name, and the message gives the
  doubled spelling. An empty or malformed reference, such as `{}` or `{bad name}`, is refused by name.
- **Only `\\` and `\~` escape.** `\\` is a literal `\` and `\~` a literal `~`; a `\` before any other
  character is refused by name, and a `\` that ends the value stays as written. Respell the old
  escapes: write `\@` as `@`, `\$` as `$`, `\{` as `{{`, and `\/` as `/`. For this release, an
  escaped old spelling such as `\@meta.box.name` or `\$TERM` has no literal spelling: without the
  `\` it is refused like any old spelling, so write the braced reference (`{meta.box.name}`) if you
  meant the value, and the literal text has to wait until the guard is removed. A backslash meant for
  another program is doubled: the shell prompt `\u@\h:\w` is written `\\u@\\h:\\w`.

**What you see.** A refusal prints the braced spelling of what it names:

| Before | Now |
|---|---|
| `Unknown variable: $HOME` | `Unknown variable: {$HOME}` |
| `Unknown @-reference: box.image` | `Unknown reference: {box.image}` |
| `Unknown @config-reference: config.nope` | `Unknown config reference: {config.nope}` |
| `dangling @-reference '@box.nope' (…)` | `dangling reference '{box.nope}' (…)` |

**What you must do.** Find each `@`, `$`, `{`, `}`, and `\` in the files you wrote:

```bash
grep -nE '[@${}\\]' ~/.config/kanibako.cfg /etc/kanibako/base.cfg <data>/global/settings.yaml \
  <data>/agents/*/agent.yaml <workset-root>/workset.yaml <box-dir>/box.yaml
```

Put each reference in braces (`@config.data/x` → `{config.data}/x`, `$XDG_DATA_HOME/x` →
`{$XDG_DATA_HOME}/x`, `@{meta.box.name}.jsonl` → `{meta.box.name}.jsonl`), double each literal
brace, and respell each escape as above.

### 2.118 A persistent box has helpers, and the helper socket moved into `~/.kanibako/state/hub/`

**Read this if you use `kanibako box helper` or `kanibako fork`, or you set the helper-socket bind.**

**What changed.** v1.7.x turned helpers off whenever a box was persistent, which is the default
shape of a `start`. Now `allow_helpers` and `--no-helpers` decide in every mode. The helper hub runs
in its own host process and keeps running after `kanibako start` returns; it exits when the box
stops, and stops the box's helpers when it does. Its warnings go to `<box>.helper-hub.log` beside
the box's helper message log.

The box binds the hub socket's directory instead of the socket file, so a hub that binds its socket
again reaches a box that is already running:

| | v1.8.0 release candidates | Now |
|---|---|---|
| socket inside the box | `~/.kanibako/state/helper.sock` | `~/.kanibako/state/hub/helper.sock` |
| bind key | `box.bindings.rw[~/.kanibako/state/helper.sock]` | `box.bindings.rw[~/.kanibako/state/hub]` |
| socket on the host | `$XDG_RUNTIME_DIR/kanibako/<box>-<workset>.sock` | `$XDG_RUNTIME_DIR/kanibako/<box>-<workset>/helper.sock` |

The host directory is named `<box>-<workset>` while the socket's path is under 104 UTF-8 bytes;
otherwise it is the first 16 hex characters of SHA-256 over `<box>-<workset>`.

**What you must do.** To keep a persistent box without helpers, set `allow_helpers: false` or start
it with `--no-helpers`. If you set `box.bindings.rw[~/.kanibako/state/helper.sock]`, it is now an
ordinary bind at that path; set `box.bindings.rw[~/.kanibako/state/hub]` instead, with a directory as
its source. A script that reads the socket in the box reads the new path.

### `--browser` refuses a `BROWSER_WS_ENDPOINT` you set yourself

**Read this if you set `BROWSER_WS_ENDPOINT` in a settings file or with `-e` and also pass
`--browser`.**

**What changed.** `--browser` gives the box the sidecar's endpoint in `BROWSER_WS_ENDPOINT`. It used
to replace your value without a word. Now the launch stops before anything starts, and the error
names your key (or the `-e`) and `--browser`.

**What you must do.** Drop one. Launch without `--browser` to keep your value, or remove your key
and any `-e BROWSER_WS_ENDPOINT` to use the sidecar. Without `--browser`, your value reaches the box
as before.

### 2.119 An empty `model` now passes the empty model

**Read this if a settings file of yours sets `model: ""`** (`agent.<agent>.model` or
`agent.default.model`).

**What changed.** A `""` `model` used to pass nothing. Now kanibako passes `--model ""` (claude,
codex), root `model = ""` in codex's `config.toml`, or `GOOSE_MODEL=` (goose), so the request names no
model, unless the harness plugin declares `empty: omit`. For goose this also means `model` now drives
`GOOSE_MODEL`, so a hand-set `env.GOOSE_MODEL` or `secret_path.GOOSE_MODEL` beside it refuses (see
*Realized variables are settings entries, and setting one by hand now refuses*).

**What you must do.** To pass no model, write `null` instead of `""`.

### A persona's `null` model means its own default, and `""` means no model

**Read this if a persona store config writes `"model": null` or `"model": ""` (codex: `model = ""`).**

**What changed.** The store reader used to read both as "names no model", so the persona inherited
`agent.default.model`. Each is now a set value: it beats `agent.default.model`, and an
`agent.<agent>.model` in a settings file still overrides it.

| store `model` | before | now |
|---|---|---|
| absent | inherits `agent.default.model` | unchanged |
| `null` (claude; TOML has no null) | inherits `agent.default.model` | the persona's default: kanibako passes no model |
| `""` | inherits `agent.default.model` | no model: the empty model, unless the harness plugin declares `empty: omit` |

**What you must do.** If such a persona relied on `agent.default.model`, remove the store's `model`
line or set `agent.<agent>.model`.

### goose's `config.yaml` stays in the box, and `custom_providers/` is not synced

**Read this if you use goose.**

**What changed.** kanibako syncs only goose's `secrets.yaml` now. A box's `~/.config/goose/config.yaml`
starts as the template and stays in that box; `~/.config/goose/custom_providers/` is not synced. Your
host `config.yaml`, its `GOOSE_MODE` included, no longer reaches a box, and nothing is written back to it.
The start check reads the box: it wants a login (a non-empty `secrets.yaml` in the box or on the host,
or a provider key variable such as `ANTHROPIC_API_KEY` delivered) and a provider (`agent.goose.provider`,
or one the box's `config.yaml` names). Without both, the start runs `goose configure` in the box, once.
`kanibako agent reauth` for goose syncs the box first and prints "authenticated (synced)" when that is
enough.

**What you lose.** A provider chosen with `goose configure` in one box no longer reaches the next box.

**What you must do.** Set the provider once, and bind your custom providers if you have any:

```yaml
# agents/goose/agent.yaml
self:
  provider: anthropic
  bindings:
    ro:
      ~/.config/goose/custom_providers: ["~/.config/goose/custom_providers"]
```

Without `provider`, each new box asks once.

### A bare `None` is `null`, in a settings file and in `set`

**What changed.** A plain `None` in any settings file now reads as `null`; it used to be the
four-letter string. `set <key>=None` at every scope writes a `null`, as `--null` does, and is
refused where `--null` is (see *A `null` at a box scalar with a value default is refused, not
defaulted*).

**What you must do.** Nothing, unless a file holds a plain `None` you meant as text. Quote it:

```yaml
box:
  shell: 'None'    # the string; a plain None is now null
```

A `None` you meant as "unset" now works as you meant, or is refused by name where a `null`
has no meaning (such as `box.enable_vault`, which used to read a plain `None` as true). A
mapping key YAML reads as something other than text (`None:`, `~:`, `true:`, `1:`) is refused by
name; quote it (a home destination is `'~':`).

**What is NOT covered.** Only `None` exactly: `none` and `NONE` stay strings. `set <key>=null`
still stores the string `null`. The CLI has no spelling for the string `None`; write it in the
file, quoted. goose's own `secrets.yaml` and `config.yaml` are read as goose reads them.

---

## 3. For plugin authors

A plugin must return a `PluginDescriptor` from `descriptor` and a program from
`default_entrypoint`. A plugin that returns `None` for either is skipped at discovery with a
warning; implement both.

⚑ **THE PERSONA SURFACES ON `Target` CHANGED SHAPE in 1.8.0 — a plugin built against 1.7.x needs
updating, and one of them fails at IMPORT time:**

- **`probe_verdict` is REMOVED** from `kanibako.targets.base`, replaced by `probe_outcome`. It was
  public in released 1.7.2 and the published `kanibako-agent-claude` 1.7.2 imports it at module
  scope, so an OLD plugin wheel fails to import on the NEW base: kanibako skips that agent with a
  named warning (`Warning: '<plugin>' failed to load and is being SKIPPED`) and the agent is
  unavailable — persona or not. This is why the publish ORDER below matters; upgrade the plugins
  with the base.
- **`Target.read_persona_settings`** returns `PersonaReadOutcome` (a tri-state: usable config ·
  present-but-unusable with a named cause · this harness has no persona reader) instead of
  `PersonaSettings | None`.
- **`Target.verify_persona`** returns `PersonaProbeOutcome` (PASS · REJECTED · INCONCLUSIVE ·
  NOT_APPLICABLE, each carrying a reason where one is meaningful) instead of `bool | None`, and
  takes a new keyword-only **`env`** — the persona-grata **store entry's own** environment block,
  less the endpoint and token variables. Add it to your signature (`*, env=None, timeout=5.0`) or
  the call raises `TypeError`, which the callers treat as a probe bug.
  🛑 **Read what "a probe bug" costs: the gate is lost, not the launch.** A raise is caught and
  read as `INCONCLUSIVE`, so every `start` prints `could not verify the endpoint (<url>) — the
  probe itself failed; launching unverified` and proceeds, and every `box create` prints the
  matching warning and creates. The launch does not fail, the traceback goes to the debug log at
  either door, the message never names your plugin — and the persona verification your users
  believe they have is gone, on every launch, for as long as the old signature ships.
  ⚑ Build the probe request WITHOUT a `model` key when the persona names no model, rather than
  declining to probe or substituting a default id: some endpoints do not require one, and a server
  with a hardwired model can reject an id it does not serve.
  ⚑ **If your harness's runtime rewrites the model from an environment variable before the wire,
  apply that rewrite in the probe too** — otherwise you ask the provider a question your box never
  asks, and a valid persona is refused on the answer. Claude does this for its tier aliases
  (`sonnet` → `$ANTHROPIC_DEFAULT_SONNET_MODEL`); codex sends its configured id verbatim and ignores
  `env`. Resolving a mapping the *user* wrote is not the substitution the rule above forbids.
  🛑 **`env` is NOT the whole set of variables the box will receive, and the gap is a known open
  defect.** The box's variables are the arbitrated `<scope>.env.<VAR>` slots, and they are folded
  only by the whole-box resolve, which runs after the pre-flight that probes. So a mapping set with
  `kanibako agent set <agent> env.<VAR>=…`, or at the workset or box scope, or on a persona
  configured entirely through the keyspace with no store entry, does **not** appear in `env`: your
  probe sends the unrewritten id, and a `REJECTED` on it hard-errors a launch that would have
  worked unless the model-free request verified the credential (below). Until that is closed, a
  tier-alias mapping has to live in the persona store entry for the probe to see it.
- **The probe can test the credential without a model.** `http_probe` sends a GET when `body` is
  `None` (no body, no `Content-Type`; redirect refusal, read cap, and scrub unchanged).
  `probe_general_access` GETs the model list with the credential you pass separately, then without
  it; `probe_model_access` sends the model request. Each returns an `AxisResult`, and
  `access_outcome(AccessReport(general, model), model_exact=…)` turns the pair into a
  `PersonaProbeOutcome`: the one place the verdict table lives. Pass `model_exact=False` when the
  model you sent may not be the id the box uses (an alias, or none); a credential verified without
  a model then warns on a model refusal instead of refusing the launch. `PersonaProbeOutcome` gains
  a last field, `access` (default `None`); `evidence` stays the deciding request's, so
  `refusal_phrase` keeps working, and `probe_outcome` / `probe_outcome_no_model` remain. A probe
  that keeps one request still works and renders as before.

- **The probe helpers now take a response, not a bare status.** `kanibako.targets.base.http_probe`
  replaces `http_probe_status` and returns a `ProbeResponse(status, body)`, where `body` is the
  provider's error text — capped, and scrubbed of every header value your request carried, not just
  the bearer token. ⚑ **Read `ProbeResponse`'s own docstring — `help(ProbeResponse)` shows it —
  before you print `body` anywhere: scrubbed is not proven clean.** kanibako redacts what it can
  match and withholds the whole line when it detects a leftover; a reply it could not decode at all
  is withheld too, and says which of the two happened. But a provider that re-encodes a credential
  in a spelling the scrub cannot see will still have it printed. Treat `body` as an error message
  for a human, not as a value proven free of secrets. `probe_outcome` and
  `probe_outcome_no_model` take `(response, sent)`, where `sent` is a `ProbeEvidence` describing the
  request you made (endpoint, the model you actually sent, the token path); they fill in the answer
  half, so a refusal message can name what was refused. `PersonaProbeOutcome.rejected(evidence)`
  now requires that evidence — a refusal a user cannot see the inputs of is what sent people to
  replace tokens that were never wrong.
- **`PersonaSpec.host_dir_adopt` is removed** along with the legacy claude host-dir path (see
  *Housekeeping: renames you almost certainly don't carry*, and its sibling entry in the CHANGELOG).
  A `persona:` block that still declares it keeps loading — the key is accepted and ignored,
  deliberately, so a version-skewed wheel does not break.
- **`PersonaSpec.model_required` is removed**, and `persona.model_required` is no longer read: no
  harness can require a model, and a persona with none launches with none. A descriptor that still
  declares it keeps loading, because the persona block is read field by field and refuses no unknown
  field. A `PersonaSpec` built in Python must drop the argument, or it raises `TypeError`.
- **`PersonaSettings.model` has four states:** `None` (the config names no model, as before),
  `kanibako.targets.base.PERSONA_DEFAULT_MODEL` (it writes null; the marker is falsy), `""` (it
  writes `""`), or an ID. A reader that returns `None` for all three keeps today's behavior. Take the
  marker with `getattr(kanibako.targets.base, "PERSONA_DEFAULT_MODEL", None)`: on a core that
  predates it, a plain import fails and discovery skips the plugin.

⚑ **`AgentConfig` HAS NO `name` FIELD — `generate_agent_config()` must stop passing one, and a
plugin that still does raises `TypeError` the first time kanibako generates your agent's file.**
The per-agent settings file holds user intent only, so the default your plugin returns is empty:

```python
def generate_agent_config(self) -> AgentConfig:
    return AgentConfig(state={})     # was: AgentConfig(name=self.display_name, state={})
```

Declare your agent's description as a `label` row in your defaults file's `behavior:` section
instead. It is the declared key `agent.<agent>.label` (§2d) — it cascades like every other agent
key, a user can override it, and it is what `kanibako agent info` prints:

```yaml
behavior:
  - key: label
    description: "Human-readable description of this agent"
    default: "My Agent"
```

Declare nothing and your agent reads `agent.default.label`, whose shipped value is the agent's
own name (`meta.agent.<agent>.name`). `Target.display_name` is unchanged
and still yours; it is the harness's own name, not a settings value. **Users of your plugin are
affected too** — see *An agent's description is a settings key, and the agent file's `name:` is
gone* above for the one-line edit they owe each agent file.

A `behavior:` row's `default:` sits at `agent.<agent>.<key>`, which answers before a user's
`agent.default.<key>` (see *An agent plugin's own default beats `agent.default`*), so write one
only for a value your harness really needs. For a key core's `agent.default` declares (`model`,
`endpoint`, `transform`, and the rest), omit `default:` and the key inherits `agent.default.<key>`,
as the shipped plugins do for `model` and `endpoint`. `default: null` on such a key is refused
when `agent.default` already declares `<None>` for it, naming your defaults file and the key. A key
only your plugin declares must carry its own `default:`, a string or `null` (`<None>`), as goose's
`provider` does; a row that omits it is refused by name, naming the key and your defaults file. In
Python, `TargetSetting.default` is `str | None | UNSET` and defaults to `UNSET`
(`kanibako.settings.settings_resolve.UNSET`), meaning no default.
`kanibako.targets.base.descriptor_floor()` reads the floor: it leaves out an `UNSET` row for a key
`agent.default` declares, and refuses one for any other key with the same message, naming the key
only. A plugin that builds its rows in Python and gives `model` any default (a string, `""`, or
`None`) shadows a user's `agent.default.model` with it; leave `default` out, or write
`default=UNSET`, to let the user's value through.

The three agent plugins (`kanibako-agent-claude`, `-codex`, `-goose`) version and publish
independently of the base and depend on **`kanibako-cli`** — with **no version pin** through
v1.7.2, and pinned to `kanibako-cli>=1.8.0.dev0,<2.0` from v1.8.0; only the `kanibako` meta
package moves the set together. That makes ordering load-bearing:

1. **At the v1.8.0 (canon) release: publish the three plugins FIRST, then the base.** A new
   base cannot load most old published plugins (see *Core module paths moved (package-ification)
   — the flat compatibility shims are DELETED*): kanibako skips that agent with a named warning
   (`Warning: '<plugin>' failed to load and is being SKIPPED`) and the agent is unavailable.
   Publishing plugins first makes that combination unreachable for anyone tracking releases.
2. **v1.8.0-era plugins keep shipping their kickoff** (`data/KICKOFF.md`, carrying the one
   canon import `@~/canon/COLLECTION.md`) and the `managed_pointer` binding. The base's new
   kickoff bind **yields** whenever the resolved target declares a delivery at that destination
   (keyed on the destination, not the key name), so the overlap cannot collide.
3. **The deletion release — the release after v1.8.0:** delete `data/KICKOFF.md` +
   `managed_pointer` from the plugin. The pin this needs **already shipped** with v1.8.0: each
   plugin's `pyproject.toml` declares `dependencies = ["kanibako-cli>=1.8.0.dev0,<2.0"]` (goose
   adds `"PyYAML>=6.0"`). The pin is not optional: without it, a plugin-only upgrade against an
   older base ships **no kickoff at all** — total, silent directive loss. With the pin, the worst
   case is a loud pip resolution failure. Only after those releases
   are *published* may the base's transition gate (and the `data/template` fallback arm, item
   4) be removed.
4. **Data layout in the plugin packages (shipped):** the payload dir is now `data/base/`
   — it stamps the whole agent STORE root, of which the template is one entry:
   `data/base/template/box/home/<files>` (was `data/template/<files>`) and
   `data/base/canon/handbook/SYS_AGENT.md` (was `…/canon/handbook/directives/SYS_AGENT.md`) —
   the plugin's handbook chapter. The charter chapter ships at `data/rom/ROM_AGENT.md` (was
   `data/rom/directives/ROM_AGENT.md`), bound at `~/canon/charter/agent`.
   ⚑ **Both chapter files moved UP out of `directives/`, and a plugin that keeps them there ships
   a chapter nobody reads — silently, and by two different routes.** The charter chapter is gated
   on `ROM_AGENT.md` sitting at the `data/rom` ROOT: miss it and core emits **no
   `~/canon/charter/agent` bind at all**, so the chapter is never delivered and nothing says so.
   The handbook chapter is copied into the agent store from wherever it sits, so a nested one is
   stamped normally — but `SYS_CONTENTS.md` names `agent/SYS_AGENT.md` and names nothing under
   `directives/`, so it is written and never named. Neither failure prints anything, at build time
   or at launch. Move both files up one level and republish. ⚑ Inside a chapter you *did* ship,
   though, an `__IMPORT__` or `__IMPORTSECTION__` call that names a file within that chapter you did
   not ship is now warned at every flatten, on stderr, naming the file, the line, and the missing
   target, so a chapter that loads incomplete is no longer silent — while an import that points
   outside the chapter stays silent.
   There is **no** transition arm: `templates._packaged_agent_store` reads `data/base` only, so
   a plugin still shipping `data/template` contributes NOTHING — silently, with no error.
   Republish against `data/base`. The `synced` credential destinations becoming host-side paths is
   still open plugin-package work. ⚑ **Correction: the base-side applier does not branch on a
   `dest_space` field** — there is no such field, and its absence is deliberate
   (`settings/settings_categories.py:CategoryEntry`: "THERE IS NO `dest_space` FIELD, AND ITS
   ABSENCE IS THE DESIGN"). The real mechanism is longest-prefix cover over the final bind map
   (`commands/start.py`, `_synced_host_dest`): a `synced` guest dest resolves to a host
   path by finding the bind that covers it, not by consulting a separate namespace field.
5. **Build hygiene:** `rm -rf build/ packages/*/build` before any local wheel build — stale
   `build/lib/` trees ship deleted files (CI builds clean; local builds do not).
6. **`Binding.key`'s user override is now settings-file-only — the type is UNCHANGED.**
   `kanibako.targets.base.Binding` keeps its shape, its fields, and its place in the plugin API;
   nothing to port. What changed is the *documentation you give your users*: the override key
   `agent.<name>.bindings.{ro,rw}.<key>` is no longer settable with `kanibako system set` (see *Bind
   entries are edited in the settings file, not from the CLI*). It is still a real key — still
   declared, still beating your descriptor's own source at launch, still readable with
   `kanibako agent get <name> bindings.<ro|rw>.<key>` — so the mechanism your `Binding` relies on is
   intact. ⚑ If your plugin's README or error strings tell a user to run
   `kanibako system set agent.<you>.bindings…`, that instruction now fails; point them at
   `agents/<node>/agent.yaml` instead. There is no CLI verb to substitute, so do not invent one.
7. **BREAKING: `Target.default_category_binds()`, `default_common()`, and `default_seeds()` declare
   EVERY category keyed by DESTINATION.** **Before** — one key per entry, carrying the
   entry NAME:

   ```python
   def default_category_binds(self) -> dict[str, BindDefault]:
       return {
           f"agent.{self.name}.bindings.ro.launcher":
               ("@system.cache/launcher", "~/.local/bin/launcher", "ro"),
       }
   ```

   **After** — the category is a TERMINAL key whose whole value is a map keyed by the box
   destination. `agent.<agent>.bindings.{ro,rw}` for an armed category, and plain
   `agent.<agent>.{caches,seeded,common,synced}` for the rest:

   ```python
   from kanibako.settings.settings_resolve import normalize_bind_dest
   from kanibako.targets.base import CategoryBindDefaults

   def default_category_binds(self) -> CategoryBindDefaults:
       return {
           f"agent.{self.name}.bindings.ro": {
               normalize_bind_dest("~/.local/bin/launcher"):
                   ("{system.cache}/launcher", "ro"),
           },
       }
   ```

   Four things to carry across:

   - **The entry name is gone**, and all entries of one category live under **one** key — so build
     the map, don't emit a key apiece. A destination is data, not a key segment.
   - **Normalize every destination** with `normalize_bind_dest` (it is idempotent, and it is for
     destinations *only* — never call it on a `host_src`). This is not cosmetic. The arm key is
     matched as a **string** when tables merge, but it is resolved to a real path later, so an
     unnormalized `~/x` is a different key from `/home/agent/x` and the same destination. Two
     consequences: an override written at the canonical spelling — by a user, or by another scope —
     does **not** replace your entry, it becomes a *second* one; and both then resolve to one
     destination at launch, where bindings are act-once and two of them is a hard
     `CategoryCollisionError` ("Two bindings target the same box destination"). You get a named
     launch failure, not a silent double mount — but you get it from the user's machine, not yours.
   - **`common`, `caches`, `seeded`, and `synced` moved the same way**, one segment shallower —
     `agent.<agent>.common` → `{box_dest: (host_src[, options])}`. The `BindDefault` type alias
     (the old `(host_src, box_dest[, options])` tuple) is **gone**; `CategoryBindDefaults` is now a
     uniform `dict[str, BindArm]` and `default_common()` / `default_seeds()` return the same shape.
     ⚑ `seeded` and `synced` are still COPIES — the shared shape is about how an entry is written
     down, never about what is done with it.
   - **`kanibako.settings.core_defaults.add_bind` builds the map for you**, for all six: it
     normalizes the destination and refuses a second entry at one destination. Use it rather than
     hand-rolling a dict.
   - **A user now overrides one of your entries by its DESTINATION**, since that is the key. If
     your docs tell users how to repoint a bind you declare, the spelling changed.

   **If you do nothing:** the old dotted key is **refused by name** when the launch floor is
   assembled — it is not silently ignored, and there is no shim. ⚑ You will hit it at *import* time
   first: `BindDefault` no longer exists in `kanibako.targets.base`, so an override still annotated
   `dict[str, BindDefault]` fails to import **even if it declares no binds at all**. Change the
   annotation to `CategoryBindDefaults` (or `dict[str, BindArm]`).

   **If you declare binds in your `<agent>-defaults.yaml` `category_binds:` section** (what all
   three first-party plugins do, via `kanibako.settings.agent_defaults.load_category_binds`), you
   get the map shape for free — with one edit: **delete every `key:` line**, from `category_binds:`
   rows and from `common:` rows alike. A `key:` is now refused, naming the file, the category key,
   and the destination. It is refused rather than dropped on purpose: ignoring it would let a plugin
   written against the retired contract keep loading while producing a different key than it
   declared. ⚑ A `common:` row's `host_src` keeps its old meaning — the store leaf that gets rooted
   under `{meta.agent.<agent>.path}/common/` — and it is now also what tells kanibako which store dir
   a persona shares with its harness, a job the retired `key:` used to do.

8. **BREAKING: `container_env:` moves out of `descriptor:` and becomes the file's top-level `env:`
   section.** A plugin's environment variables are settings keys now
   (`agent.<agent>.env.<VAR>`, *An agent's own environment variables are settings now, and you can
   override them*), not a private channel into the container — so they are declared where the rest
   of your agent-scope keys are declared, and a user can override one by name.

   **Before** — under `descriptor:`, where nothing in the keyspace could reach it:

   ```yaml
   descriptor:
     container_env:
       MY_AGENT_NO_UPDATE: "1"
   ```

   **After** — a top-level section, beside `common:` and `category_binds:`:

   ```yaml
   env:
     MY_AGENT_NO_UPDATE: "1"
   ```

   ⚑ **A `container_env:` left under `descriptor:` is REFUSED by name**, naming the file and the
   replacement — the same treatment the other retired descriptor key, `safe_bypass:`, gets below,
   and for the same reason: left unread it would load your plugin as an agent whose required
   variables are silently absent, which is a box that misbehaves rather than one that fails.

   **Values must be STRINGS** — quote `"1"` and `"true"`. An unquoted `1` or `true` is refused
   rather than coerced, because YAML would hand you an int or a bool whose `str()` is not what you
   wrote (`True`). `{$GUEST_HOME}` is expanded by the loader exactly as it is in a `box_dest`.

   **If you build your descriptor by hand** rather than from a defaults file, implement the new
   `Target.default_envs()` — it returns `{"agent.<agent>.env.<VAR>": "value"}`, DISCRIMINATED under
   your own name, the same shape rule `default_common()` follows. A plugin that ships a defaults
   file gets it from `kanibako.settings.agent_defaults.load_envs`, which validates each key against
   the closed keyspace and refuses an illegal variable name by name.

   ⚑ **`PluginDescriptor` has no `container_env` field any more**, so
   `PluginDescriptor(..., container_env={...})` is a `TypeError` rather than a value that quietly
   goes nowhere. `default_envs()` is the only route a plugin has into the box environment; the
   descriptor's `settings` and `access_realization` still realize RESOLVED values onto the env
   channel, which is a different job.

9. **BREAKING: the descriptor's `safe_bypass:` block is now `access_realization:`, and its body
   changed shape with it.** It is still the one place a plugin declares how its harness realizes the
   permission axis. What changed is the axis: the boolean `auto_approve` became the three-valued
   `access` tier (`restricted` | `editing` | `full`) — the **Settings keys renamed or retired**
   section covers the user-facing half — so a two-polarity safe/unsafe toggle no longer describes
   it. The name moved with the shape, because nothing here is a bypass: `restricted` is the opposite
   of one.

   **Before** — v1.7.2, one emission per polarity, redeeming `auto_approve`:

   ```yaml
   descriptor:
     safe_bypass:
       channel: env
       env_var: GOOSE_MODE
       env_value: auto             # safe-mode OFF (-A)
       secure_env_value: approve   # safe-mode ON  (-S)
       setting_key: auto_approve
   ```

   **After** — one row per tier this harness can render:

   ```yaml
   descriptor:
     access_realization:
       channel: env
       env_var: GOOSE_MODE
       setting_key: access
       tiers:
         restricted: {env_value: approve}
         full: {env_value: auto}
   ```

   Three things to carry across, and only the first of them is the rename:

   - **The key and the field are renamed, with no alias.** `PluginDescriptor.safe_bypass` is
     `PluginDescriptor.access_realization`, and the class `SafeBypass` is `AccessRealization`;
     neither old name survives in `kanibako.targets.base`.
   - **The polarity pair becomes `tiers:` rows.** `flag:`/`secure_flag:` and
     `env_value:`/`secure_env_value:` no longer exist on the block — each emission moves into a row
     under `tiers.<tier>`, carrying `flag:` (FLAG channel) or `env_value:` (ENV channel). The block
     itself now carries only `channel`, `env_var`, `tiers`, and `setting_key`, and any other field is
     refused by name at load.
   - **`setting_key: auto_approve` becomes `setting_key: access`** — and this is the one that fails
     QUIETLY if you miss it. The launch redeems `setting_key` against the resolved agent state; a
     key that is no longer in the keyspace resolves to nothing there, which reads as *unset*, and an
     unset tier takes its declared default of `full`. The box would run fully permissive whatever
     the user stored.

   ⚑ **A tier you OMIT is one your harness CANNOT render**, and the launch refuses that tier by
   name rather than substituting a neighbor — goose declares no `editing` row, so asking goose for
   `editing` is an error naming the tiers it does render. An EMPTY row means something else: *emit
   nothing, deliberately*, which is the correct realization on the FLAG channel for a harness whose
   own default already prompts (claude's `restricted: {}`). On the ENV channel an empty row is
   refused at load, because there an unset variable is the harness's own default and that default
   is the permissive one.

   **If you do nothing:** a defaults file still spelling `safe_bypass:` is **refused by name** at
   descriptor load, naming the file and the replacement. Descriptor keys are read one at a time, so
   an unread `safe_bypass:` would have loaded your plugin with no permission realization at all and
   launched it with nothing emitted — which on the ENV channel *is* the bypass. ⚑ A realization
   carrying no rows is **not** caught there: an `access_realization:` block with a missing or empty
   `tiers:` table loads cleanly, and so does an `AccessRealization` you build in Python by hand.
   Either reaches the launch, which names it as a **defect in the plugin** — not a limit of your
   agent — and asks you to upgrade the `kanibako-agent-*` packages to match the base first, then to
   report it to the plugin's author if that does not cure it.

### 3.1 Core module paths moved (package-ification) — the flat compatibility shims are DELETED

v1.8.0 promotes the flat `src/kanibako/*.py` modules into coarse domain subpackages
(`kanibako.settings`, `kanibako.launch`, `kanibako.runtime`, `kanibako.vscode`,
`kanibako.channels`). **The plugin-facing surface — `kanibako.targets.base`, the
`kanibako.agents` entry-point group, and the `kanibako.plugins.*` namespace scan — did not
move**, so a plugin written against the documented interface (`docs/writing-targets.md`) is
unaffected.

Four core modules that the first-party plugins import *did* move, **and the old flat paths are
gone in this release**:

| Legacy path (REMOVED) | New path | Imported by |
|---|---|---|
| `kanibako.vscode_config` | `kanibako.vscode.vscode_config` | claude, codex, goose |
| `kanibako.settings_resolve` | `kanibako.settings.settings_resolve` | claude, codex (`GUEST_HOME`) |
| `kanibako.agent_defaults` | `kanibako.settings.agent_defaults` | claude, codex, goose |
| `kanibako.agent_config` | `kanibako.settings.agent_config` | claude, codex, goose |

⚑ **There is no shim and no deprecation window.** A development build briefly carried re-export
aliases at the four old paths that warned and kept working; **they do not ship.** v1.8.0 is a
deliberate clean break, and an alias that keeps working *is* a deprecation window. Importing a
legacy path now raises `ModuleNotFoundError: No module named 'kanibako.agent_defaults'`.

**⚑ That table is the four modules the FIRST-PARTY plugins import — it is not the whole move.**
Package-ification moved most of the flat `src/kanibako/*.py` tree, so a plugin of your own that
imports any other core module by its flat path (`kanibako.paths`, `kanibako.config`,
`kanibako.settings_launch`, …) breaks the same way and is not listed above. The rule, rather than
the list: **a module that now lives in one of the new subpackages — `kanibako.settings`,
`kanibako.launch`, `kanibako.runtime`, `kanibako.vscode`, `kanibako.channels`, `kanibako.project`,
`kanibako.formats`, `kanibako.proxy` — no longer answers at `kanibako.<name>`.** Import it from its
package. (`kanibako.commands` and `kanibako.targets` were already packages in v1.7.2 and did not
move.) The plugin-facing surface named at the top of this section did not move either, so an
import you break here is one that reached past it.

**Two things went away outright — there is no new path to switch to:**

- **`kanibako.deprecation` is DELETED.** It held a deprecation registry, a `@deprecated` decorator,
  and a CI gate. Its registry has been empty since the pre-public clean break, so it had nothing to
  track; a plugin that imports it gets `ModuleNotFoundError: No module named
  'kanibako.deprecation'` and fails to load by name. **Delete the import** — there is no
  replacement, and under v1.8.0's clean-break policy there is nothing for one to do.
- **`StandardPaths.share_ro` / `.share_rw` no longer exist as attributes.** In v1.7.2 they were
  properties that raised `NotImplementedError` naming their replacement; now they raise a plain
  `AttributeError`, so the cure is no longer in the traceback. It is unchanged: the vault
  (`{workset.vault_ro}` / `{workset.vault_rw}`) and the `common` category — the latter being what the
  `shared` → `common` rename in *Settings keys renamed or retired* produced.

#### This bites USERS, not just plugin authors

Every plugin published **before v1.8.0** declares `dependencies = ["kanibako-cli"]` with **no upper
bound**. So *old plugin beside new core* is not an exotic combination — it is what you get by default
if you upgrade `kanibako-cli` (or install a plugin) without pinning.

**v1.8.0 closes this going forward, not retroactively.** The v1.8.0 plugins declare
`kanibako-cli>=1.8.0.dev0,<2.0`, so a resolver refuses an incompatible pair at install time rather
than producing one you find out about from a skipped-agent warning. It cannot help you on the way
*into* v1.8.0, because the wheel doing the resolving is the old one — which is why the upgrade
advice above still stands for this migration.

**Which published plugins load on v1.8.0** — determined by resolving every published wheel's
import-time `kanibako.*` imports against the v1.8.0 tree, and by installing goose `0.4.0` and
`0.5.0` on it, so these are the whole released sets, not a sample:

| Plugin | Published versions that FAIL to load | Published versions that LOAD |
|---|---|---|
| `kanibako-agent-claude` | **every one**, `1.1.0` through `1.8.0rc2` | none |
| `kanibako-agent-codex` | **every one**, `0.1.0` through `0.5.0` | none |
| `kanibako-agent-goose` | **every one**, `0.1.0` through `0.5.0` | none |

Goose `0.4.0` and `0.5.0` clear every import, but their `goose-defaults.yaml` spells
`$GUEST_HOME` bare, and loading it is refused: `Old reference spelling '$GUEST_HOME' … write
'{$GUEST_HOME}'`. No plugin wheel published before this release works with it; the cure for all
of them is the v1.8.0 train described below.

**Which removed import a given version hits — and *when*.** All four raise
`ModuleNotFoundError`, but not at the same moment. Only `kanibako.agent_defaults` is imported at
module scope, so it alone fails the plugin at **load**. The other three are imported inside method
bodies: a version in those rows imports fine and raises later, when the method runs — during a
launch or a box seed.

| Removed module | Imported at | `kanibako-agent-claude` | `kanibako-agent-codex` | `kanibako-agent-goose` |
|---|---|---|---|---|
| `kanibako.agent_defaults` | module scope — fails to **load** | `1.6.0.dev36` → `1.7.2`, and `1.8.0rc1` | `0.2.1`–`0.3.0` | `0.2.1`, `0.3.0` |
| `kanibako.agent_config` | method body — raises on **use** | `1.6.0.dev24` → `1.7.2`, and `1.8.0rc1` | `0.2.0`–`0.3.0` | `0.2.0`–`0.3.0` |
| `kanibako.settings_resolve` | method body — raises on **use** | `1.7.2rc3`–`rc5`, `1.7.2`, `1.8.0rc1` | `0.2.3`–`0.3.0` | — |
| `kanibako.vscode_config` | method body — raises on **use** | `1.7.2rc3`–`rc5`, `1.7.2`, `1.8.0rc1` | `0.2.3`–`0.3.0` | `0.3.0` |

⚑ Two reading traps in that table. `1.8.0.dev95` and `1.8.0.dev98` sort *below* `1.8.0rc1` yet
import none of these, which is why the claude ranges stop at `1.7.2` and pick `1.8.0rc1` back up
separately. And grepping a wheel will show `agent_config` and `vscode_config` at the *top* of a
file too — those are `if TYPE_CHECKING:` imports, which never execute, so they break nothing.

⚑ **A removed module is not the only way a plugin fails, so absence from that table is not a
clean bill of health.** `kanibako.targets.base` kept its path but lost **symbols**, and importing
one of those fails just as hard, with `ImportError` instead: `http_probe_status` and
`probe_verdict` (now `http_probe` and `probe_outcome`), `BindDefault` (now
`CategoryBindDefaults`), `SafeBypass`, `ResourceMapping`, and `ResourceScope`. Unlike three of the
four rows above, these imports are at **module scope**, so they fail the plugin at load.

That is not an edge case — it is both ends of the published range. Every `kanibako-agent-claude`
from `1.1.0` through `1.6.0.dev31`, and `kanibako-agent-codex` and `-goose` `0.1.0` and `0.2.0`,
fails on `ResourceMapping` / `ResourceScope` / `SafeBypass`. At the other end, the newest
pre-v1.8.0 wheels — `kanibako-agent-claude` `1.8.0.dev95`, `1.8.0.dev98`, and `1.8.0rc2`,
`kanibako-agent-codex` `0.4.0` and `0.5.0` — had already moved to the new module paths and fail
on `http_probe_status`. Only a middle band touches a removed module at module scope at all. **So
the table above answers *which removed module*; the first table answers *does my install work?*.**

**What you see.** kanibako does not die — a plugin that cannot import is skipped by name and
every other agent, plus `kanibako setup`, keeps working:

> `Warning: 'kanibako-agent-goose' failed to load and is being SKIPPED: ModuleNotFoundError: No
> module named 'kanibako.agent_defaults'`
> `  The 'goose' agent is unavailable; every other agent, and 'kanibako setup', still work.
> This usually means the package was built against a different kanibako-cli — upgrade it, or
> uninstall it if you do not use it. Installing the 'kanibako' meta package pins a compatible
> set; see MIGRATION.md for the plugin versions this release breaks.`

**The cure — upgrade the plugin:**

```bash
pip install --upgrade kanibako-agent-claude   # or -codex / -goose, whichever was named
```

or install the **`kanibako` meta package**, which pins a compatible set of all of them:

```bash
pip install --upgrade kanibako
```

A plugin you do not actually use can simply be uninstalled — that clears the warning too.

#### Plugin authors

**Switch to the new paths** — a one-line edit per import site — and in the same release pin
`kanibako-cli >= 1.8.0`, exactly as item 3 requires for the KICKOFF deletion. There is nothing
to be compatible *with*: no version of kanibako-cli offers both spellings, so a floor pin is the
only honest way to say which core your wheel needs.
`tests/test_plugin_import_compat.py` pins this contract (the legacy paths raise, the new paths
import and stay silent, and a stale plugin degrades to the named warning above rather than a
traceback).

**Version numbers.** This release ships as `kanibako-cli` **1.8.0**, `kanibako` (meta)
**1.8.0**, `kanibako-agent-claude` **1.8.0**, `kanibako-agent-codex` **0.6.0**, and
`kanibako-agent-goose` **0.6.0**. The plugins version independently and do not adopt the
base's number (codex and goose never have). The KICKOFF-deletion follow-up (item 3) is **the
release after v1.8.0** for each plugin, and must carry the `kanibako-cli >= 1.8.0` floor
pin.

9. **`Target.apply_state()` is REMOVED.** A target used to translate its agent-state values into
   `(cli_args, env_vars)`: claude's turned `model` into `--model <value>`, goose's turned
   `provider` and `model` into `GOOSE_PROVIDER` and `GOOSE_MODEL`. The descriptor does that job —
   a state key reaches the box as the `SettingArg` you declare for it — and core stopped
   dispatching the hook before v1.8.0, leaving a concrete method that returned `[], {}` and that
   nothing called.

   **Nothing breaks at import, and an override is not an error.** Python does not object to a
   method that overrides nothing, so a plugin defining `apply_state` keeps loading and keeps
   working exactly as it does today. ⚑ **That is the hazard, not the reassurance:** if you
   implemented it, your translation has not been reaching the box for some time — silently, with
   no warning and no failed launch — and this removal does not change that. It stops the ABC
   advertising a seam that goes nowhere. The one case that does break is calling
   `super().apply_state(...)`, now an `AttributeError`.

   **Declare the route instead.** In your `<agent>-defaults.yaml`, a `descriptor:` `settings:` row
   names the state key and the channel it travels on:

   ```yaml
   descriptor:
     settings:
       - setting_key: model
         channel: env
         env_var: MY_AGENT_MODEL     # env channel: an empty value emits only under `empty: emit`, the default for `model`
       - setting_key: provider
         channel: flag
         flag: ["--provider"]        # flag channel: contributes an argv token
   ```

   The two channels are the whole vocabulary (`Channel.FLAG`, `Channel.ENV`), and the value that
   reaches a row is the RESOLVED one off the settings cascade — so a user can override it by key.
   That is why the translation moved out of plugin code: a value computed inside your target was
   one nothing in the keyspace could name, and therefore one nobody could change.

   **`empty:` decides whether a `""` value reaches the harness** (`SettingArg.emit_empty`). A row may
   declare `empty: emit` or `empty: omit`; undeclared, it is `emit` for `model` and `omit` for every
   other key. It is legal on any row. A non-empty value always emits, and an unset one never does.

---

### 3.2 `default` and `shell` are reserved names a plugin may not take

**Read this if your plugin's `name` — or its `kanibako.agents` entry-point name — is `default` or
`shell`.** Nothing kanibako ships uses either, so a stock install with the published
`kanibako-agent-claude`, `-codex`, or `-goose` is unaffected.

**What changed.** Those two names belong to the keyspace's **pseudo-agents**: `default` is the
all-agents fallback tier (`agent.default.*`), and `shell` is the plain-shell box. Each already owns
an `agent.<name>.*` cascade slot and a store directory under `<data>/agents/`. The rule that they
are reserved is not new — nothing enforced it, so a plugin could register one and quietly take over
a tier the settings system reads for every agent. v1.8.0 refuses the name instead.

**What you see.** Discovery **skips** the plugin and says so once, on stderr; the CLI and every
other agent keep working:

```
Warning: 'shell' is a RESERVED pseudo-agent name (spec §2d, 'Pseudo-agent(s)'); it may not name an
agent, a persona, or a harness. The agent plugin registering it (an installed entry point) is being
SKIPPED; every other agent, and 'kanibako setup', still work. The plugin's author must give it a
name of its own.
```

A user who types `default` as an agent gets the same sentence as a hard error, at rc 1:

```
Error: 'default' is a RESERVED pseudo-agent name (spec §2d, 'Pseudo-agent(s)'); it may not name an
agent, a persona, or a harness
```

The reservation covers both halves of a composite ref, so `--agent mypersona+shell` is refused for
its harness and `--agent shell+claude` for its persona. `--agent shell` on its own is not refused:
it selects the plain-shell box, the pseudo-agent that owns the name, and `kanibako agent set shell
…` configures it.

**A plugin's name is tested by its NODE, so a capital does not escape it.** What a pseudo-agent
owns is a store directory and a cascade slot, and both are spelled from the node — the name in
lowercase (see *An agent's store directory and cascade slot are its name in lowercase*). A plugin
declaring `Shell` or `Default` therefore claims exactly what `shell` and `default` claim, and is
skipped with the same warning; the message names both spellings so you can find the one you wrote.
`shellx` and `defaults` are ordinary names and still work — the rule is a whole-name match, never a
prefix.

**A name a user types folds too.** `--agent Shell` selects the plain-shell box exactly as
`--agent shell` does, and `--agent Default` is refused like `default`.

**What you must do.**

1. **Rename the plugin.** Change the `name` property on your `Target` and the entry-point name in
   your `pyproject.toml` `[project.entry-points."kanibako.agents"]` table to match. Reinstall.
2. **Rename the store directory** under `<data>/agents/` to the new name, if one was created.
   Everything inside it — the agent settings file, the shared common directory, the caches — moves
   with it and needs no edit.
3. **Rewrite the selection key wherever it names the old spelling** — `pref.system.agent` in each
   box's `<box>/box.yaml`, and `system.agent` in `<data>/global/settings.yaml`. Edit the YAML by hand.
   A value of `default` no longer parses, so no `set` verb will touch it. A value of `shell` still
   parses, but it now selects the built-in plain-shell box instead of your plugin, so rewrite it or
   that box keeps launching a plain shell.

### 3.3 `kanibako.errors.UserCancelled` is renamed `UserCanceled`

**Read this if your plugin imports `kanibako.errors.UserCancelled`.** The published
`kanibako-agent-claude`, `-codex`, and `-goose` plugins do not.

**What changed.** kanibako now uses American spelling in its own names, and this is the one public
Python name that renames. There is no alias: importing `UserCancelled` raises `ImportError`. The
class is otherwise unchanged: it is still a `KanibakoError`, and the CLI still reports it as
`Aborted.` with exit status 2.

**What you must do.** Replace the name in every import and `except` clause:
`from kanibako.errors import UserCancelled` becomes `from kanibako.errors import UserCanceled`.

### 3.4 Target discovery no longer takes `project_path`

**Read this if your plugin calls `kanibako.targets.discover_targets`, `get_target`, or
`resolve_target`.** The published `kanibako-agent-claude`, `-codex`, and `-goose` plugins call none
of them.

**What changed.** The three functions no longer take a `project_path` argument. Discovery reads only
installed packages, so the argument was already ignored. Passing it now raises `TypeError`.

**What you must do.** Drop the argument: `resolve_target(name, project_path)` becomes
`resolve_target(name)`, and `discover_targets(project_path)` becomes `discover_targets()`.

### 3.5 `refresh_credentials`, `writeback_credentials`, and `cp_if_newer` are removed

**Read this if your plugin overrides `Target.refresh_credentials` or `Target.writeback_credentials`,
or imports `kanibako.utils.cp_if_newer`.** The published plugins already do not load on 1.8.0
(see "Core module paths moved (package-ification)"); upgrade them with the core.

**What changed.** kanibako ran the two hooks only for a target with no `descriptor`, and discovery
skips every plugin without one, so no installed plugin's hooks ever ran. Both are gone from
`Target`, along with `cp_if_newer`. An override left in your plugin is never called.

**What you must do.** Declare your credential files as `cred_files` in your descriptor; the
credential-sync engine refreshes them before a launch and writes them back after the session. Put
a content transform in `transform_cred`, and a write-back beyond `cred_files` in
`writeback_extra`. Delete the overrides and any import of `cp_if_newer`; a plugin that still
needs it copies its few lines.

### 3.6 Plugin values spell references in braces: `{$GUEST_HOME}` and `{meta.agent.<agent>.path}`

**Read this if your defaults file or Python declarations hold `$GUEST_HOME` or an `@` reference.**

**What changed.** A plugin's values follow the grammar in *References are braced: `{a.b.c}` names a
key and `{$NAME}` a variable*. In a defaults file, a `box_dest` or an `env:` value starts with
`{$GUEST_HOME}`, and a `category_binds:` row's `meta_ref` is a braced key reference:

```yaml
category_binds:
  - category: caches
    box_dest: "~/.kanibako/cache/tweakcc"
    owner: agent
    meta_ref: "{meta.agent.claude.path}/caches/tweakcc"
```

A source declared in Python takes the same spelling, such as `("{system.cache}/launcher", "ro")`.

A leftover `$GUEST_HOME` or `${GUEST_HOME}` is refused, naming the defaults file and the braced
spelling. In a `bindings:` entry, read when the plugin is imported, the plugin does not load:
kanibako prints `Warning: '<plugin>' failed to load and is being SKIPPED: <file>: Old reference
spelling …`, and the agent is unavailable. In an `env:` value or a `category_binds:` or `common:`
destination, the launch stops with that message; `kanibako system defaults` also prints an `env:`
refusal.

**What you must do.** Respell `$GUEST_HOME` and each `@` reference in your defaults file and your
Python declarations. The shipped plugins already use the braced spellings.

### 3.7 `check_auth` takes `box_home` and `delivered`

**Read this if your plugin overrides `Target.check_auth`.** The shipped plugins are updated.

**What changed.** The launch gate calls `check_auth(*, box_home=..., delivered=...)`: the box's
home, and the names (never the values) of the variables the launch gives the box a non-empty
value. An override still spelled `check_auth(self)` raises `TypeError` at the gate, and the launch
fails. The default still passes. The new `box_login_present(box_home, delivered)` checks the
box: it passes when a name in the new descriptor field `login_vars` is delivered, or when your
first `cred_files` file is a non-empty regular file in the box home.

**What you must do.** Change the signature to
`check_auth(self, *, box_home=None, delivered=frozenset())`; ignoring both keywords keeps your
check as it was. To check the box, list your login variables under `login_vars:` in your
descriptor and, when `box_home` is set, call `self.box_login_present(box_home, delivered)`.

---

# Migrating to kanibako 1.6.0

> This is a **manual** runbook: 1.6.0 ships **no migration code**. You edit your
> on-disk state from the old (≤ pre-revamp) layout to the new layout *before*
> installing 1.6.0. The sections below describe each old→new change as a set of
> numbered steps with before→after tables and tree diagrams.

1.6.0 is **one breaking change set**. Read the whole document before touching
anything, take a backup of `~/.config/kanibako*` and `~/.local/share/kanibako/`,
then work top-to-bottom.

---

## 0. Quick orientation — what changed

| Area | Old (pre-1.6.0) | New (1.6.0) |
|---|---|---|
| Config files | one `kanibako.yaml` (paths + behavior mixed) | **config** files (`system.*` only) vs **settings** files (behavior), separate |
| Vocabulary | `crab` everywhere | `agent` (the tool) for config/dirs/commands; `crab` only = runtime concept |
| System paths | `system.path.*` | `system.*` (`.path` dropped), restructured |
| Modes | `ProjectMode{default,workset,standalone}` × `ProjectLayout{simple,default,robust}` | `box.mode{primary,named,standalone}`, **no layouts** |
| Primary store | scattered `boxes/`, `comms/`, `share_*/` under data root | **PRIMARY workset** is a real dir at `@system.primary_workset` (superseded in v1.8.0 → `@config.primary_workset`, "Settings keys renamed or retired" in the v1.8.0 guide) |
| Per-box meta file | `project.yaml` (mode/layout/paths/...) | per-box `settings.yaml` (`[project]` + `[resolved]` sections); all modes (see "Agent descriptors, the per-box meta file & box-side vault dest") |
| Registry | `names.yaml` + `worksets.yaml` + `connected.yaml` | one `registry.yaml` (`@system.registry`, superseded in v1.8.0 → `@config.registry`, "Settings keys renamed or retired" in the v1.8.0 guide); see "Registry consolidation" for the section list, also superseded |
| Detection | registry-driven | **on-disk authoritative**, walk-detected, drop-in importable |
| Comm system | single `~/comms/` mount (`mailbox/<box>`, `broadcast.log`) | **channels** — 5 types under `~/channels/` (`mailboxes/<ws>/<box>`, `chat/broadcast.md`) (see "Channels (the comm-system rebuild)") |
| Templates | shell-variant tree + CLAUDE.md merge + host-config import | **layered seed-once** (base→agent→workset); host-config import **removed** (see "Templates & host-config removal") |
| Per-agent YAML section | `crab:` | `agent:` (see "Agent descriptors, the per-box meta file & box-side vault dest") |
| Box-side vault dest | `~/share-ro` / `~/share-rw` | `~/vault/ro` / `~/vault/rw` (see "Box-side vault path moved: `~/share-ro` / `~/share-rw` → `~/vault/ro` / `~/vault/rw`"; "Agent descriptors, the per-box meta file & box-side vault dest") |
| Agent selection | arbitrary auto-pick among installed agents | cascade + installed-count rule; **2+ agents with no choice = error** (see "Agent selection, blanket flags & file-only `system.*`") *(superseded in v1.8.0 — no agent is ever picked implicitly; see "One installed agent is no longer picked for you" in the [v1.8.0 guide](#migrating-to-kanibako-v180))* |
| Choosing a default agent | `kanibako system config system.default_agent …` | `kanibako setup` / edit the file — `system.*` is file-only (see "Agent selection, blanket flags & file-only `system.*`") *(superseded in v1.8.0 — see the [v1.8.0 guide](#migrating-to-kanibako-v180))* |
| Targeting a non-cwd box | `refresh -p/--project` | `--box <name-or-path>` (universal); `-p/--project` removed (see "Agent selection, blanket flags & file-only `system.*`") |

---

## 1. Config vs settings split

Behavior and layout used to live in the same `kanibako.yaml` cascade. They are now
two separate file sets.

### 1.1 CONFIG files — layout only (`system.*`)

`system.*` keys (WHERE things live) are now set **only** in config files:

```
/etc/kanibako/config_base.yaml  defaults (overridable)
~/.config/kanibako.yaml         user global
```

CONFIG precedence: `config_base < ~/.config/kanibako.yaml`.

### 1.2 SETTINGS files — behavior

`agent.*`, `box.*`, `workset.*`, and the category keys (WHAT happens) are set **only**
in settings files:

```
/etc/kanibako/settings_base.yaml  defaults
<scope>/settings.yaml             per-scope (system / workset / box)
```

⚑ Since v1.8.0 each per-scope file is named for its own tier — `box.yaml`,
`workset.yaml`, `agent.yaml` — while the system tier keeps `settings.yaml` (see "Each settings file
is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`" in the v1.8.0 guide).

### 1.3 The 5-tier settings cascade (box wins)

```
settings_base  <  system  <  agent.<agent>  <  workset  <  box
```

**`box` wins** — it is the top of the cascade.

### 1.4 Migration steps

1. Split your single `~/.config/kanibako.yaml`:
   - Keep all `system.*` keys in `~/.config/kanibako.yaml` (this is now a **config**
     file). Apply the renames in "`system.*` structural reorg".
   - Move all behavior keys (`box.*`, agent settings, scoped shares/seeds, env) into
     a **settings** file at the appropriate scope. Apply the renames in "crab → agent rename" and
     the category mapping below.
2. The old `[system.path]` table and the behavior tables can no longer co-exist in
   one file. Anything that is not `system.*` must leave `~/.config/kanibako.yaml`.

### 1.5 Category keys — the unified path-delivery primitive

The old scoped shares/seeds (`<scope>.path.share_ro/share_rw/seeded.<name>`),
`shared.<name>` caches, and `env.<VAR>` collapse into one category set, available at
every scope (`system` / `agent.<agent>` / `workset` / `box`):

| Old | New category |
|---|---|
| `<scope>.path.share_ro.<name>` | `<scope>.bindings.ro.<name>` (`host_src: box_dest`) |
| `<scope>.path.share_rw.<name>` | `<scope>.bindings.rw.<name>` |
| `<scope>.path.seeded.<name>` | `<scope>.seeded.<name>` (one-time copy at init) |
| `[shared].<name>` (cache dirs) | `<scope>.caches.<name>` — **see ⚑⚑ below** |
| `env.<VAR>` (`.env` files) | `<scope>.env.<VAR>` — **see ⚑ below** |
| `resource.<path>` | **DROPPED** (subsumed by the box/workset category keys) |

Additional categories: `<scope>.masks` (list of box paths to hide via tmpfs),
`<scope>.shared` (rw across all instances in scope), `<scope>.synced` (two-way
cred sync, applied by the agent plugin).

⚑⚑ **THE `[shared]` CACHE TABLE IS RETIRED → the `caches` category.** The old
`[shared]` table carried an *implicit* scope (it meant different things depending
on which file it appeared in). The replacement makes scope **explicit in the key**:

| Old `[shared]` location | Meant | New key |
|---|---|---|
| `[shared]` in the config cascade (`kanibako.yaml` / workset `config.yaml` / `settings.yaml`) | GLOBAL cache, mounted from `shared/global/<name>` | `system.caches.<name>` |
| `[shared]` in an agent file (`agents/<agent>/settings.yaml`, formerly `agents/<agent>.yaml` / `crabs/<agent>.yaml`) | per-agent cache, mounted from `shared/<agent>/<name>` | `agent.<agent>.caches.<name>` |

Two behavioral changes you must account for when hand-migrating:

- **The host source is now SPELLED OUT, not auto-rooted.** The old `[shared]`
  value was only the *box-side* path; the host dir was implicitly
  `<shared-store>/global/<name>` (or `<shared-store>/<agent>/<name>`). A `caches`
  entry names BOTH sides explicitly (`host_src: box_dest`) — there is no longer a
  shared-store dir under which sources are auto-located. Point each cache at the
  real host directory you want mounted.
- **Lazy → guarantee-create.** The legacy `[shared]` block mounted a cache *only
  if the host dir already existed* (a missing dir was silently skipped). The
  `caches` category emitter (rw) **creates a missing source**, with a `Note:` line, before
  binding it.
  If you relied on the lazy "skip when absent" behavior, drop the key instead.

There is **no migration code** — move your `[shared]` entries to `caches` keys by
hand (and migrate any existing on-disk cache dirs yourself if you want to keep
their contents).

⚑ **Claude `plugins` + `cache` MOVED on disk (no migration code).** They were
served from the retired global shared store at `<data>/shared/<agent>/plugins`;
they are now AGENT-scope `agent.claude.shared.{plugins,cache}` entries rooted at
the per-agent store dir — host `<data>/agents/claude/{plugins,cache}`, bound rw
to `~/.claude/{plugins,cache}` in the box. The top-level `<data>/shared/` dir no
longer exists. If you want to keep installed plugins, move
`<data>/shared/<agent>/plugins` → `<data>/agents/claude/plugins` by hand (else a
fresh empty dir is created on next launch).

**Category precedence** (when two categories target the same `box_dest`, later wins):
`seed → cache → binding → shared → synced → masks`. `seed`/`synced` are file copies;
`cache`/`binding`/`shared`/`masks` are mounts. A `synced` and a `binding` naming the
same dest is a **config error** (a copy can't override a live mount).

⚑ **`.env` FILES ARE RETIRED.** Dropping a project `.env` file no longer works.
Move each var to `<scope>.env.<VAR>` in the scope's settings.yaml (superseded in v1.8.0
→ the tier's own file, `box.yaml` / `workset.yaml` / `agent.yaml`, "Each settings file is now named
for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`" in the v1.8.0 guide). Env precedence:
`system < agent < workset < box`, below CLI `-e`.

---

## 2. crab → agent rename

The tool, its config, its directories, and the config-facing commands are now
called **agent**. ("crab" survives only as the runtime concept and as internal
code symbols.) Apply every rename below to your on-disk files and your habits.

### 2.1 Keys

| Old key | New key |
|---|---|
| `box.crab` (alias `crab`) | `box.agent` (alias `agent`) |
| `crab.<agent>.<key>` | `agent.<agent>.<key>` |
| `crab.default.<key>` | `agent.default.<key>` |
| `crab.<agent>.binding.<key>` | `agent.<agent>.binding.<key>` |
| scope `crab` in `crab.path.share_*` / `crab.path.seeded.*` | scope `agent` → now `agent.<agent>.bindings.*` / `.seeded.*` (and see "Category keys — the unified path-delivery primitive") |
| settings-cascade level `crab` | level `agent.<agent>` |
| `system.path.crabs` | `system.agents` (drop `.path` and re-spell; see "`system.*` structural reorg") |

### 2.2 Directories

| Old | New |
|---|---|
| `@system.path.data/crabs/` (per-agent store) | `@system.data/agents/` (`<agent>/{plugins,cache,template,...}`) |

### 2.3 Environment / expansion variable

| Old | New |
|---|---|
| `$CRAB` (settings-reference var, = active agent name) | `$AGENT` |

### 2.4 CLI commands

The `crab` command is **CUT**. Its verbs split between `agent` (config) and `box`
(runtime):

| Old command | New command |
|---|---|
| `crab list` | `agent list` |
| `crab info` | `agent info` |
| `crab config` | `agent set` / `agent get` / `agent show` / `agent reset` |
| `crab reauth` | `agent reauth` |
| `crab helper` | `box helper` |
| `crab fork` | `box fork` |
| `crab diagnose` | `box diagnose` |

Update any scripts, aliases, or muscle memory that invoked `crab ...`.

### 2.5 Per-agent settings file moved INTO the store dir

The per-agent settings file (`name`, `run_args`, `model`, `env`, … — the
`agent.<agent>` cascade tier) now lives **inside** the per-agent store directory
as `settings.yaml`, instead of as a sibling file next to it. This makes
`agents/<agent>/` a uniform store dir (alongside `template/`, and the
`plugins/`/`cache/` stores) rather than a `<agent>.yaml` file sitting next to an
`<agent>/` directory.

⚑ **The filename is superseded in v1.8.0 — see
"Each settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`"
in the v1.8.0 guide.** The per-agent file
is now `agent.yaml`; only the leaf name changed, so the store-dir move described here is
still the right move. If you are coming to v1.8.0 from pre-1.6.0, run the loop below and
then the agent rename in "Each settings file is now named for its tier: `box.yaml`, `workset.yaml`,
`agent.yaml`" in the v1.8.0 guide — a file left as `agents/<agent>/settings.yaml` is not read at
all, and the box comes up as though you had never configured that agent.

| Old | New |
|---|---|
| `@system.data/agents/<agent>.yaml` (sibling file) | `@system.data/agents/<agent>/settings.yaml` (inside the store dir) |

This is the `agent.<agent>.meta.settings` key (= `@agent.<agent>.meta.path/settings.yaml`,
where `@agent.<agent>.meta.path` = `@system.data/agents/<agent>`).

**Manual move (no automatic migration):** for each per-agent file you already
have, move it into the matching store dir, e.g.

```sh
cd "${XDG_DATA_HOME:-$HOME/.local/share}/kanibako/agents"
for f in *.yaml; do
  [ -e "$f" ] || continue
  name="${f%.yaml}"
  mkdir -p "$name"
  mv "$f" "$name/settings.yaml"
done
```

(The default `general.yaml` is renamed too; it becomes `general/settings.yaml`.) If you
skip the move, kanibako simply regenerates a fresh default settings file in the
new location and your old `<agent>.yaml` overrides are ignored until moved.

> `agent.<agent>.meta.name` (the plugin's identifier, e.g. `claude`) is now
> REQUIRED — every agent plugin must declare a non-empty name; one that does not
> is rejected at launch rather than silently misbehaving.

---

## 3. `system.*` structural reorg

`system.path.*` becomes `system.*` (the `.path` infix is dropped) and the tree is
restructured. The PRIMARY workset (see "Worksets & modes") absorbs the old top-level box/log/vault
dirs.

### 3.1 Key renames / new / deleted

⚑ **Superseded in v1.8.0 (see
"Anything in `kanibako.cfg` that is not a declared `config.*` key stops the command"
in the v1.8.0 guide).** Five of the "New `system.*`" spellings
below moved again, to a `config.*` prefix (`config.data`, `config.agents`,
`config.registry`, `config.settings`, `config.primary_workset` —
`settings_keyspace.py` `DECLARED_CONFIG_LEAVES`); they are marked below. The rest of
this table (the `system.channelroot`/`system.channels.*`, `system.backup`,
`system.cache`, `system.runtime` rows) is still the live spelling.

| Old `system.path.*` | New `system.*` (1.6.0) | Notes |
|---|---|---|
| `system.path.data` | `system.data` → **`config.data`** | rename only |
| `system.path.crabs` | `system.agents` → **`config.agents`** | + crab→agent (see "crab → agent rename") |
| `system.path.comms` | `system.channelroot` | renamed + rebuilt (see "Channels (the comm-system rebuild)"); type roots under `system.channels.*` |
| `system.path.templates` | `system.base_template` → **`system.template`** | ⚑ **superseded in v1.8.0 — see "Template and per-agent store moves" in the v1.8.0 guide.** (1.6.0 re-pointed it to `@system.global/base_template`; the live key names a template ROOT, not that file — `@system.global` itself is also gone, see the row below.) |
| `system.path.ws_hints` | `system.registry` → **`config.registry`** | absorbed into the consolidated registry (see "Registry consolidation") |
| `system.path.boxes` | **DELETED** | → `@config.primary_workset/boxes` (see "Worksets & modes") |
| `system.path.share_ro` | **DELETED** | subsumed by `@workset.vault_ro` / category `shared` |
| `system.path.share_rw` | **DELETED** | subsumed by `@workset.vault_rw` / category `shared` |
| — | `system.backup` | NEW (`@system.data/backup`) |
| — | `system.global` | NEW (`@system.data/global`; holds `settings.yaml`, `registry.yaml`) |
| — | `system.settings` → **`config.settings`** | NEW (`@config.data/global/settings.yaml`, the "system"-tier settings file — `@system.global` does not resolve today; `global` is a literal path segment under `config.data`, not an addressable key: `settings/bootstrap.py`) |
| — | `system.primary_workset` → **`config.primary_workset`** | NEW (`@system.data/primary_workset`; the PRIMARY workset root) |
| — | `system.cache` | NEW (`$XDG_CACHE_HOME/kanibako`; **not** under data) |
| — | `system.runtime` | NEW (`$XDG_RUNTIME_DIR/kanibako`; helper sockets; **not** under data) |
| — | `system.channels.{commons,chat,broadcast,mailboxes,share}` | NEW sub-keys (detailed in "Channels (the comm-system rebuild)") |

Also **deleted from the top level** (now under the PRIMARY workset): `system.boxes`,
`system.logs`, `system.vault_ro`, `system.vault_rw`.

### 3.2 `system.default_agent` (renamed setting)

⚑ **This rename direction is BACKWARDS — superseded in v1.8.0, see
"Settings keys renamed or retired" in the v1.8.0 guide.**
The rest of this subsection describes the 1.6.0-era rename (`system.agent` →
`system.default_agent`) as if it were still live. It is not: as of v1.8.0,
**`system.default_agent` is the RETIRED spelling and `system.agent` is the live
key** — the exact reverse of the claim below. `system.default_agent` stored
anywhere is refused with a hard launch error naming
`kanibako system set system.agent=<value>` as the cure
(`settings/settings_assemble.py:77,95-97`). Do not follow the "no automatic
migration" instructions in this subsection; use the cure in "Settings keys renamed or retired" in
the v1.8.0 guide instead.

The old default-agent selector `system.agent` is renamed to **`system.default_agent`**
(to avoid the one-character clash with the `system.agents` store directory). It is a
**setting** (behavior), not config — it lives in the settings file set despite its
`system.*` name. `box.agent` falls back to it.

The system tier of these behavior settings now lives in **`global/settings.yaml`**
(`@config.settings`), separate from the `~/.config/kanibako_config.yaml` CONFIG file
(which holds only `system.*` layout/path keys). The `kanibako system get` / `system
show` commands READ / SHOW `system.*` keys (e.g. `system.agent`, `config.data`) but
— as of the W1 overhaul (see "Agent selection, blanket flags & file-only `system.*`") — `system set`
**refuses to set them**: all `system.*`-prefixed keys are file-only. Non-`system.` settings (e.g.
`model`) stay CLI-settable at the global tier and are written to `global/settings.yaml`. **No
automatic migration:** if you previously set the default agent in `kanibako_config.yaml`, choose it
with **`kanibako setup`** (which writes it for you) or move the `[agent.default]` table into
`global/settings.yaml` by hand — a stale `[agent]` table in `kanibako_config.yaml` is no longer read
by the system settings tier. See **"Agent selection, blanket flags & file-only `system.*`"** for the
full file-only rule and the new agent-resolution behavior.

### 3.2a Box-level `[paths]` keys removed

The old box-level `[paths]` config table is gone. None of its keys are settable any
more (`config set paths.* ` is rejected as unknown):

| Old key | Status | Notes |
|---|---|---|
| `paths.shell` | **DELETED** (dead) | nothing read it |
| `paths.vault` | **DELETED** | superseded by the vault bindings (`box.bindings.{ro,rw}.vault`) |
| `paths.shared` | **DELETED** | was the shared-store dir-name leaf. The top-level `<data>/shared/` store is gone entirely (see "Category keys — the unified path-delivery primitive"): per-agent plugins/caches now live under the per-agent store `agents/<agent>/{plugins,cache}` (`agent.<agent>.shared.*`). There is no shared-store dir to rename. |

Remove any `[paths]` table from your config/settings files.

### 3.3 XDG resolution

Every `$XDG_*` default resolves per the freedesktop Base Directory spec: honor the
var iff set **and absolute** (a relative value is ignored → spec default), else:
`XDG_DATA_HOME→~/.local/share`, `XDG_CONFIG_HOME→~/.config`,
`XDG_STATE_HOME→~/.local/state`, `XDG_CACHE_HOME→~/.cache`.
⚑ `XDG_RUNTIME_DIR` has **no** spec default; when unset, kanibako falls back to a
suitable dir and **warns** — it is not silently substituted.

### 3.4 New `@system.data` tree

⚑ **`@system.data` superseded in v1.8.0 — see
"Anything in `kanibako.cfg` that is not a declared `config.*` key stops the command"
in the v1.8.0 guide, now `@config.data`.**
The tree below is otherwise still the 1.6.0-era layout described in this section;
later v1.8.0 moves inside it (e.g. the template directory, "Template and per-agent
store moves" in the v1.8.0 guide, where `base_template/` is renamed; it is now
`template/`; and the per-tier settings filenames,
"Each settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`"
in the v1.8.0 guide) are not reflected in the diagram —
the two `settings.yaml` files under `primary_workset/` are now `workset.yaml` and
`box.yaml`, while `global/settings.yaml` keeps its name.

```
$XDG_DATA_HOME/kanibako/
├── global/            ├─ base_template/   ├─ settings.yaml   └─ registry.yaml
├── agents/            └─ <agent>/{plugins, cache, template/}
├── primary_workset/   ├─ settings.yaml  ├─ boxes/<box>/{home,settings.yaml}
│                       ├─ vault/{ro,rw}/<box>/   └─ logs/<box>.jsonl
├── channels/          ├─ commons   ├─ chat/   ├─ mailboxes/<ws>/<box>   └─ share/<ws>/<box>
└── backup/
# siblings OUTSIDE data:  $XDG_CACHE_HOME/kanibako   ·   $XDG_RUNTIME_DIR/kanibako
```

---

## 4. Worksets & modes

The old two-axis model (`ProjectMode` × `ProjectLayout`) becomes a single
three-mode model and **layouts are removed**.

### 4.1 Mode rename

| Old `ProjectMode` / `project.yaml mode` | New `box.mode` | `meta.workset.name` |
|---|---|---|
| `default` (synthesized `__default__` workset) | `primary` | `__PRIMARY__` |
| `workset` (a named workset) | `named` | `<your workset name>` |
| `standalone` | `standalone` | `__STANDALONE__` |

⚑ The old `project.yaml mode="default"` is **not back-read** — there is a hard break.
A pre-existing box keyed to the old vocabulary will not be recognized until you
convert it.

### 4.2 Layouts removed

`ProjectLayout{simple,default,robust}` is **gone**. Remove every `layout:` field
from your on-disk metadata. There is now one fixed per-mode path policy:

- The PRIMARY-mode "vault inside the workspace" arrangements (simple/default) and the
  robust **human-vault symlinks** are removed. Vault is **always** at
  `@workset.vault_{ro,rw}`.

### 4.3 PRIMARY workset is now a real directory

The PRIMARY (formerly "default") workset is no longer virtual. Its boxes, vault, and
logs move out of the scattered data-root locations into one tree under
`@system.primary_workset` (superseded in v1.8.0 → `@config.primary_workset`, "Key renames / new /
deleted").

**Before** (scattered under the data root):

```
$XDG_DATA_HOME/kanibako/
├── boxes/<box>/{shell, vault, ...}     # box home + maybe in-tree vault
├── comms/
└── share_ro/  share_rw/
```

**After**:

```
$XDG_DATA_HOME/kanibako/primary_workset/   ← @config.primary_workset (= @meta.workset.path)
├── settings.yaml
├── boxes/<box>/{home/ → ~/ , settings.yaml}
├── vault/{ro,rw}/<box>/                    → ~/vault/{ro,rw}
└── logs/<box>.jsonl
# the box WORKSPACE stays external: meta.box.workspace = your real project dir → ~/workspace
```

⚑ **Both `settings.yaml` files above are superseded in v1.8.0 — see
"Each settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`"
in the v1.8.0 guide:**
the workset-root file is now `workset.yaml` and the per-box file `box.yaml`.

Move each primary box's home dir to `primary_workset/boxes/<box>/home/`, its vault to
`primary_workset/vault/{ro,rw}/<box>/`, and its log to `primary_workset/logs/<box>.jsonl`.

**Per-box state-dir leaf renamed `shell` → `home`.** The on-disk per-box state
directory is now `boxes/<box>/home/` (was `boxes/<box>/shell/`) for PRIMARY and NAMED
boxes, matching STANDALONE (which already used `home`). No auto-migration: manually
`mv boxes/<box>/shell boxes/<box>/home` for each existing box. (The persisted
`box.shell` *setting* — the login shell — and the stored-path `shell` metadata key are
unchanged; only the directory leaf moved.)

### 4.4 NAMED workset layout

```
~/code/<wsname>/               ← meta.workset.path
├── registry.yaml              ← box membership ONLY (v1.8.0; see "A workset root no longer carries an identity table; an un-migrated root refuses" in the v1.8.0 guide)
├── settings.yaml              ← meta.workset.settings (OPTIONAL in v1.8.0)
├── boxes/<box>/{home/ → ~/ , settings.yaml}
├── workspaces/<box>/          → ~/workspace
├── vault/{ro,rw}/<box>/       → ~/vault/{ro,rw}
└── logs/<box>.jsonl
```

⚑ **Both `settings.yaml` files above are superseded in v1.8.0 — see
"Each settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`"
in the v1.8.0 guide:**
the workset-root file is now `workset.yaml` and the per-box file `box.yaml`.

**NAMED workset vault path order changed `vault/<box>/{ro,rw}` → `vault/{ro,rw}/<box>`.**
The ro/rw split now nests ABOVE the box name, matching PRIMARY and STANDALONE. No
auto-migration: for each named-workset box, move `vault/<box>/ro` → `vault/ro/<box>` and
`vault/<box>/rw` → `vault/rw/<box>`.

**NAMED workset name uniqueness:** a workset name is now a user-typed shared address
and must be unique. On a collision at create/import time, kanibako **refuses** (it
does not auto-suffix). The names `__PRIMARY__` and `__STANDALONE__` (and legacy
`default`) are **reserved** and cannot be used.

**Workset files consolidated `workset.yaml` + `config.yaml` → one `settings.yaml`.**
A NAMED workset previously kept its identity/marker/project-list in a
`<root>/workset.yaml` and its cascade settings (image, `agent.*`, `workset.bindings.*`,
`standalone`, `enable_vault`) in a separate `<root>/config.yaml`. Both now live in a
**single `<root>/settings.yaml`** = `@meta.workset.settings`, mirroring a box's
`settings.yaml` which carries `meta.box.*` alongside its settings:

| Old file → key | New location |
| --- | --- |
| `<root>/workset.yaml` (`name`, `created`, `group_auth`, `projects`) | `<root>/settings.yaml` under `workset.meta.*` (superseded in v1.8.0 → `<root>/registry.yaml`, "A workset root no longer carries an identity table; an un-migrated root refuses" in the v1.8.0 guide) |
| `<root>/config.yaml` (`box.*`, `agent.*`, `workset.bindings.*`, `standalone`, `enable_vault`) | `<root>/settings.yaml` (top level — unchanged key shapes) |

The identity lives under the `workset.meta` table so it never collides with the
cascade-settings tables in the same file; the settings readers ignore `workset.meta`
and the identity reader ignores everything else. **Detection** of a drop-in/unregistered
NAMED workset root now keys on `<root>/settings.yaml` carrying a `workset.meta` identity
(was: presence of `workset.yaml`). No auto-migration: for each existing NAMED workset,
fold `workset.yaml`'s keys under a `workset:`→`meta:` table in `settings.yaml` and merge
the old `config.yaml` keys in at the top level, then remove both old files. (The
default/synthesized workset is unaffected: its `group_auth` still lives in the
data-root `config.yaml` `[project]` section, which is the system/default config file,
not a NAMED-workset file.)

⚑ **`workset.meta` superseded in v1.8.0 — see "A workset root no longer carries an identity table;
an un-migrated root refuses" in the v1.8.0 guide.** The identity does not live in `settings.yaml` at
all any more; it is the `workset:` table of `<root>/registry.yaml`, and a root left on the
1.6.0/1.7.x shape **hard-refuses**. If you are coming from a `workset.yaml`, skip the fold described
above and go straight to "A workset root no longer carries an identity table; an un-migrated root
refuses" in the v1.8.0 guide: put `name` / `created` / `projects` into `registry.yaml` and merge
only the old `config.yaml` keys into `settings.yaml`.

⚑ **And that settings file is itself `workset.yaml` in v1.8.0 — see
"Each settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`"
in the v1.8.0 guide.**
It carries the same name as the retired pre-1.6.0 identity file but is a different file:
it holds the old `config.yaml` keys only, never `name` / `created` / `projects`, which go
to `registry.yaml`. A NAMED workset's per-box files become `box.yaml` at the same time.

### 4.5 STANDALONE layout & identity

Standalone metadata moves from the in-tree `.kanibako`/`kanibako` dotdir to the
project root: the box `settings.yaml` lives **at the root**, the live workspace is
a **`workspace/` subdir** (NOT the root itself), and a `box_data/` marker dir
holds the agent home + the helper log.

**Before**:

```
~/scratch/myproj/
├── .kanibako/   (or kanibako/)   ← metadata dotdir
└── ...                           ← project files mounted directly as ~/workspace
```

**After**:

```
~/scratch/myproj/             ← @meta.workset.path  (meta.workset.name: __STANDALONE__)
├── settings.yaml             ← meta.box.settings   (box metadata; AT THE ROOT)
├── workspace/                → ~/workspace          (a SUBDIR, not the root)
├── box_data/                 ├─ home/ → ~/          └─ <box.name>.jsonl   (helper log)
└── vault/{ro,rw}/            → ~/vault/{ro,rw}
```

⚑ **Every `settings.yaml` in this subsection is superseded in v1.8.0 — see "Each settings file is
now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`" in the v1.8.0 guide, and read the
standalone row there before you act on this one.** A standalone project's ROOT file is the WORKSET
tier and is now `workset.yaml`; the box file is `box_data/box.yaml`. "Each settings file is now
named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`" in the v1.8.0 guide calls the
standalone row the one people misread, because the root file and the box file were indistinguishable
while both were called `settings.yaml`.

⚑ **Two changes from earlier 1.6.0 dev builds (drift H + I):**

- **`settings.yaml` moved from `box_data/settings.yaml` to `<root>/settings.yaml`.**
  The `box_data/` directory is now ONLY the marker dir + home + helper log; the box
  metadata file is at the project root, alongside `workspace/` and `vault/`.
- **The workspace is now a `<root>/workspace/` subdir, not the project root.** The
  root holds the kanibako artifacts (`settings.yaml`, `box_data/`, `vault/`); your
  actual project files live under `workspace/` (mounted as `~/workspace`).

⚑ **The standalone walk marker is now `<root>/registry.yaml` holding only `__STANDALONE__`**
(see *The workset registry is a fixed file, and a standalone box is marked in it* in the v1.8.0 guide). Neither a `<root>/box_data/` directory nor
`<root>/workset.yaml` marks a standalone root, and removing the file makes the root read as
not standalone. The old in-tree
`.kanibako`/`kanibako` dotdir marker is gone. When hand-editing a standalone tree, keep
that file, keep `<root>/box_data/` beside it, and put your files
under `<root>/workspace/`. Drop any `layout:` or `mode` field: nothing reads a `mode` token
(see the section headed *Per-box meta file project.yaml → settings.yaml* for the full
`project:`-table correction).

⚑ **No automatic migration (pre-public):** there is no on-disk migrator. To move a
pre-existing standalone tree to the new shape by hand: move `box_data/settings.yaml`
up to `<root>/settings.yaml`, create `<root>/workspace/` and move your project files
into it (leaving `settings.yaml`, `box_data/`, and `vault/` at the root), and keep
the `<box>.jsonl` helper log inside `box_data/`.

**Standalone box identity** is now `<random24>_<leaf>` — a 24-bit random token plus a
sanitized, length-capped leaf of the project dir name (e.g. `a1b2c3_myproj`). The
random token is regenerated on a whole-name collision. Standalone boxes are now
**registered** in `registry.yaml` (a `standalone` section), where they previously
were not.

### 4.6 `project.yaml` → per-box `settings.yaml`

The old per-project `project.yaml` (mode/layout/workspace/shell/vault_ro/vault_rw/
group_auth/metadata/...) is replaced by a per-box **`settings.yaml`** in **every**
mode. Its on-disk shape (the `[project]` + `[resolved]` sections it actually carries)
is detailed in "Agent descriptors, the per-box meta file & box-side vault dest" — read that section
before hand-editing it. (Both filenames are superseded in v1.8.0, which names each settings file for
its own tier — `box.yaml` for the per-box file, `workset.yaml` for a standalone root: "Each settings
file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`" in the v1.8.0 guide.)

Drop `layout` entirely; translate `mode` per "Mode rename"; the path fields are derived from
the fixed per-mode tables, not user-edited. (Where the file lives: primary →
`@config.primary_workset/boxes/<box>/settings.yaml`; named →
`<wsroot>/boxes/<box>/settings.yaml`; standalone → `<root>/settings.yaml` (at the
project root, NOT inside `box_data/` — see "STANDALONE layout & identity").)

### 4.7 Box-side vault path moved: `~/share-ro` / `~/share-rw` → `~/vault/ro` / `~/vault/rw`

⚑ **User-visible box-layout break.** Inside the box, the vault is now mounted at
`~/vault/ro` (read-only) and `~/vault/rw` (read-write) — the keyspace §2c box dests.
Previously it was mounted at the legacy `~/share-ro` / `~/share-rw`. The host-side
vault SOURCE (`@workset.vault_{ro,rw}`) is unchanged.

⚑ The old in-workspace vault MASK (`~/workspace/vault`, an unconditional read-only
tmpfs) is **REMOVED** in 1.6.0. It existed only to hide the vault back when the vault
lived inside the workspace; now that the vault lives outside the workspace there is
nothing in `~/workspace` to mask, so no mask is applied by default. Boxes can still
declare explicit tmpfs masks via the `box.masks` (or `<scope>.masks`) category.

Any in-box scripts, aliases, or agent instructions that reference `~/share-ro` /
`~/share-rw` must be updated to `~/vault/ro` / `~/vault/rw`. (Host-side snapshot
tooling — `kanibako vault snapshot/restore` — is unaffected; it operates on the
host vault rw directory, not the box dest.)

### 4.8 Helper message log relocated: shared `data/logs/<id>/` → per-box, per-mode

The per-box helper message log (the host source of the read-only
`$XDG_STATE_HOME/kanibako/helpers.jsonl` bind inside the box) previously landed in a
SINGLE shared host location for every mode:
`@system.data/logs/<box-or-hash>/helper-messages.jsonl`. It now lives inside each
box's own workset/box tree, one file per box:

| Mode | New host helper-log path |
|---|---|
| PRIMARY | `@system.primary_workset/logs/<box>.jsonl` (superseded in v1.8.0 → `@config.primary_workset/...`, "Key renames / new / deleted") |
| NAMED | `@meta.workset.path/logs/<box>.jsonl` |
| STANDALONE | `@meta.workset.path/box_data/<box>.jsonl` |

The box-side dest is unchanged (`$XDG_STATE_HOME/kanibako/helpers.jsonl`, read-only),
and the in-box `kanibako box helper log` command is unaffected. NAMED worksets now get
a `logs/` dir created at workset-creation time (alongside `boxes/`, `workspaces/`,
`vault/`). The shared top-level `data/logs/` tree (and the `.../helper-messages.jsonl`
filename) is gone. No auto-migration: the log is regenerated on the next launch; to
preserve history, move `data/logs/<id>/helper-messages.jsonl` to the per-mode path
above (renaming it `<box>.jsonl`). The standalone log now stays inside `box_data/`,
so a moved/imported standalone tree carries its helper log with it.

---

## 5. Registry consolidation

The separate name/registry stores merge into one `registry.yaml` at
`@config.registry` (`@config.data/global/registry.yaml` today; `@system.global`
does not resolve — see "Key renames / new / deleted" in this guide, the `system.settings` row).

⚑ **Superseded in v1.8.0.** The table below reflects the 1.6.0-era merge; the
sections have moved again since. The canonical, current section list is
`("worksets", "standalone", "deregistered", "rigs", "image_shells")`
(`_SECTIONS` in `project/registry_store.py`):

- **`projects:` is RETIRED** — it is dropped from the file on the next save, not
  carried forward; that save prints its text with a warning naming the file. The
  same holds for `connected:` and any other section kanibako does not read.
  A workset's `registry.yaml` now does the same: a write keeps only `boxes:`
  and prints each dropped section with a warning.
  Default-mode ("primary") box identity now lives in the PRIMARY workset's own
  per-workset `boxes:` membership, not in a top-level registry section.
- **`connected:` is GONE.** What it tracked is now the same per-workset `boxes:`
  entry mentioned above — there is no separate top-level section for it.
- **`workset_roots` is not a separate section.** Name→root resolution folds into
  `worksets:` itself.
- The table below also omits the live **`deregistered:`** section (present in
  every current registry).

| Old file | New `registry.yaml` section (1.6.0 — see correction above for the current set) |
|---|---|
| `{data}/names.yaml` `[projects]` | `projects:` |
| `{data}/names.yaml` `[worksets]` | `worksets:` |
| `{data}/worksets.yaml` (== `ws_hints`) | `worksets:` / `workset_roots:` (name→root) |
| `{data}/connected.yaml` | `connected:` |
| (standalone boxes — previously unregistered) | `standalone:` (NEW) |
| `{data}/rigs.yaml` | `rigs:` |
| `{data}/image-shells.yaml` | `image_shells:` |

Steps:

1. Create `@config.data/global/` if it does not exist.
2. Merge the contents of the old `names.yaml`, `worksets.yaml`, `connected.yaml`,
   `rigs.yaml`, and `image-shells.yaml` into the appropriate sections of
   `@config.data/global/registry.yaml`.
3. Remove the old `names.yaml` / `worksets.yaml` / `connected.yaml` /
   `rigs.yaml` / `image-shells.yaml`.

The registry is now a **derived, rebuildable index** — losing it no longer orphans
boxes (see "Drop-in detection & import (NEW behavior)"). On purge, names are now unregistered (no
dangling entries), and a same-name convert reuses the existing name instead of auto-suffixing.

---

## 6. Drop-in detection & import (NEW behavior)

On-disk metadata is now **authoritative**; the registry is just a rebuildable index.
All three modes are **drop-in importable purely from their on-disk layout** — ⚑ but
"self-describing" overstates it for STANDALONE identity specifically: a standalone
box's on-disk `settings.yaml` no longer carries its own name (P8b deleted the stored
`project.name`, along with the rest of the `project:` table — see "Per-box meta file `project.yaml`
→ `settings.yaml`"). Its identity is instead COMPOSED at import time from the stored `workset.kuid`
plus the live directory leaf (`project/import_reconcile.py`,
`launch/box_identity.py:compose_standalone_name`), not read verbatim off disk.

What this means for you:

- **Detection is an ancestor-walk**, not a registry lookup. Standalone is detected by
  walking up for a `box_data/` dir + a root `settings.yaml` (in v1.8.0 that root file is
  `workset.yaml`) — presence only, no `mode` field is read (see "STANDALONE layout & identity");
  named by a workset root's four-directory skeleton (`boxes/`, the workspaces dir, `vault/`,
  `logs/`) — also presence only in v1.8.0, where a workset root carries no identity table at all
  (see "A workset root no longer carries an identity table; an un-migrated root refuses" in the
  v1.8.0 guide); primary by reconciling the central boxes dir against the registry. ⚑ The v1.8.0
  name is "Each settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`"
  in the v1.8.0 guide.
- **A detected workset takes its DIRECTORY's name** (v1.8.0). Nothing under the root
  records a name any more, so the import uses the root's directory basename — the same
  default `workset create` applies when you give it a path and no `--name`. Rename the
  directory before you move it if you want a different name.
- **You can move or copy a box/workset/project tree** to a new location or machine and
  kanibako re-discovers it.
- **Import is automatic with an alert, no confirmation.** When kanibako finds an
  on-disk entity that is not in the registry, it registers it, tells you it was
  imported, and proceeds.
- **Name collision = refuse.** If an import's name collides with an
  already-registered entity **of the same kind** — a workset against a workset, a box
  against a box — kanibako refuses, leaves the tree untouched, and prints a clear
  error. (A future `rename` mechanism — not in 1.6.0 — will resolve collisions.)
  ⚑ A workset name matching a primary BOX name is not a collision: box and workset
  names are separate namespaces, so the import proceeds normally.

Practical upshot for migration: after you have hand-moved trees into the new layout
("`system.*` structural reorg", "Worksets & modes", and "Registry consolidation"), you do **not**
strictly need to hand-edit the registry for every box — a correctly laid-out tree will be detected
and imported on access. The registry merge in "Registry consolidation" is still recommended so
existing names/roots are preserved and collisions are avoided.

---

## 7. Channels (the comm-system rebuild)

The single legacy `comms` mount is replaced by the **channels** system: 5 channel
types across 2 scopes (system + workset), surfaced in-box under `~/channels/` and
`~/channels/workset/`, with per-instance partitioning keyed by the workset name.

### 7.1 Key + path renames

⚑ **`system.channels.commons` superseded in v1.8.0 — see
"Channel rename: `commons` → `common`" in the v1.8.0 guide.** The
channel itself was renamed again, `commons` → `common`, on both host paths and
the settings key.

| Old `system.path.comms` | New `system.channelroot` + `system.channels.*` |
|---|---|
| `system.path.comms` (one dir) | `system.channelroot` (`@config.data/channels`) — ROOT-path leaf; sub-keys below under the `system.channels.*` branch |
| — | `system.channels.commons` (`@system.channelroot/commons`) — see the ⚑ above, now `system.channels.common` |
| — | `system.channels.chat` (`@system.channelroot/chat`; dir of `*.md` logs) |
| — | `system.channels.broadcast` (`@system.channels.chat/broadcast.md`) |
| — | `system.channels.mailboxes` (`@system.channelroot/mailboxes`; partitioned `/<ws>/<box>`) |
| — | `system.channels.share` (`@system.channelroot/share`; partitioned `/<ws>/<box>`) |

(The `system.path.comms` → `system.channelroot` rename is also listed in "Key renames / new /
deleted"; this section details the sub-keys and the in-box layout. The root leaf is `channelroot` so
the key is a scalar XOR a subtree — the type roots live under `system.channels.*`.)

### 7.2 The 5 channel types

| Type | Owner | Other-box perms\* | Where (host) |
|---|---|---|---|
| **Mailbox** | a box | write-only\* | system `mailboxes/<ws>/<box>` |
| **Share** | a box | read-only\* | system `share/<ws>/<box>` + workset `channels/share/<box>` |
| **Commons** | a scope | read-write | `commons/` (system + workset) — renamed `common/` in v1.8.0, "Channel rename: `commons` → `common`" in the v1.8.0 guide |
| **Chat** | a scope | read-append\* | `chat/*.md` (system + workset); default `general.md` |
| **Broadcast** | a scope | read-append\* | `chat/broadcast.md` (system + workset) |

\* Permissions are **by convention, not enforced** in 1.6.0 — every channel is
read-write-mounted. Any box can technically read or overwrite any other box's
mailbox/share/commons/chat. This is the deliberate single-operator box↔box trust
stance; box↔HOST isolation is unaffected. (Future helper-mediated enforcement will
tighten the write paths without moving the in-box paths.)

### 7.3 In-box layout: `~/comms/` → `~/channels/`

⚑ **`commons/` superseded in v1.8.0 — see
"Channel rename: `commons` → `common`" in the v1.8.0 guide.** Every old `commons/` path
in the diagram below (both the system and workset trees) is `common/` as of
v1.8.0.

**Before** (single mount):

```
~/comms/
├── mailbox/<box>/      ← flat, keyed by box name
└── broadcast.log       ← top-level, .log
```

**After** (the channels tree):

```
~/channels/                      ~/channels/workset/   (primary/named only; standalone OMITS)
├── commons/                     ├── commons/
├── chat/                        ├── chat/
│   ├── general.md               │   ├── general.md
│   └── broadcast.md             │   └── broadcast.md
├── share/                       └── share/
├── mailboxes/<ws>/<box>/
└── inbox/                       ← own mailbox alias (== mailboxes/<ws>/<self>)
```

⚑ Three structural breaks to migrate by hand:

1. **`~/comms/mailbox/<box>/` → `~/channels/mailboxes/<ws>/<box>/`.** Mailboxes are
   now plural (`mailboxes/`) and **partitioned by workset name** first. `<ws>` is
   the workset-name token: `__PRIMARY__` (primary mode), the workset name (named
   mode), or `__STANDALONE__` (standalone). Move each old `mailbox/<box>` dir to
   `mailboxes/<ws>/<box>` under the host channels root. (Workset-name uniqueness —
   "NAMED workset layout" — is what makes the `<ws>` partition unambiguous.)
2. **`broadcast.log` → `chat/broadcast.md`.** Both a **location** change (now inside
   the `chat/` dir) and a **format** change (`.log` → `.md`). Move the old
   `broadcast.log` content into `chat/broadcast.md`.
3. **Own inbox.** A box's own mailbox is additionally surfaced at `~/channels/inbox`
   (the same host dir as `~/channels/mailboxes/<ws>/<self>`). No migration needed —
   it is created on box launch.

The host roots live under `@system.channelroot` (system scope) and
`<wsroot>/channels` (workset scope, primary/named only). The Share type also has a
**system** publication dir (`share/<ws>/<box>`) and, for primary/named boxes, a
**workset-local** one (`channels/share/<box>`).

### 7.4 Box-side helper socket / log dest (XDG-aware)

> ⚑ **Superseded in v1.8.0 — see "New fixed box directory `~/.kanibako/`; the helper socket and log
> moved into it" in the v1.8.0 guide.** The XDG-awareness described below was reverted: both
> destinations moved to the fixed `~/.kanibako/state/`, and the XDG location is served from there by
> a symlink made after the box boots. The filename change (`helper-messages.jsonl` →
> `helpers.jsonl`) still stands. If you are upgrading past v1.8.0, do **not** follow this section's
> advice to derive the path from `$XDG_STATE_HOME` — read "New fixed box directory `~/.kanibako/`;
> the helper socket and log moved into it" in the v1.8.0 guide instead.

The in-box helper socket and message-log destinations are now XDG-aware (they
honor `$XDG_STATE_HOME` if it is set and absolute, else fall back to
`~/.local/state`):

| Old (hardcoded) | New (XDG-aware) |
|---|---|
| `/home/agent/.local/state/kanibako/helper.sock` | `$XDG_STATE_HOME/kanibako/helper.sock` |
| `/home/agent/.local/state/kanibako/helper-messages.jsonl` | `$XDG_STATE_HOME/kanibako/helpers.jsonl` |

The in-box message-log filename changed `helper-messages.jsonl` → `helpers.jsonl`.
The **host-side** log filename (`<box>.jsonl`, under the workset/box logs dir) is
unchanged. In-box tooling/scripts that referenced the old literal socket/log paths
should use the XDG-derived path. No host-side hand-migration is required — these are
recreated per box launch.

The **host-side** helper socket basename is now `<box>-<ws>.sock` (was `<box>.sock`),
where `<ws>` is the workset-name token (`__PRIMARY__` / `<named>` / `__STANDALONE__`),
so a project name reused across worksets gets a distinct socket. It lives under
`@system.runtime` and is recreated per launch — no hand-migration needed.

### 7.5 Move / convert relocates the owning box's partition (best-effort)

A box's mailbox/share partition key is the workset name, so moving a box between
worksets (or converting between modes) changes its channel address. `box move` /
`box convert` now relocate the box's **own** mailbox + system-share partition to the
new address on a **best-effort** basis. Stale cross-box references to the box's old
address may break — there is **no forwarding marker**. Scope-owned channels
(commons/chat) are not relocated; the box simply stops mounting the old workset's
local channels and starts mounting the new one's.

---

## 8. Templates & host-config removal

Three overlapping ad-hoc seeding mechanisms (the shell-variant template, the
CLAUDE.md instruction merge, and the per-agent host-config import) collapse into
**one layered seed-once** model. This is the headline behavior break in this
section: **your host agent config no longer flows into boxes.**

### 8.1 Layered seed-once template

⚑ **`@system.base_template` superseded in v1.8.0 — see
"Template and per-agent store moves" in the v1.8.0 guide.** The key
is retired; the live key is `system.template`, and it now names a template
**root** two levels up from the box-home seed (`global/template/box/home/`), not
the box-home dir directly.

On box creation, three template layers are copied into the box home `~/` in order
(later overlays earlier; absent layers are skipped), **once** — never re-seeded, so
any edits you make inside a box afterward survive:

```
1. base    @system.base_template          → ~/    (always)
2. agent   @agent.<agent>.template         → ~/    (= @system.agents/<agent>/template; if box.agent set)
3. workset @workset.template               → ~/    (= <wsroot>/template; optional, primary/named only)
```

Per-file rule: plain ordered copy, **last layer wins**, seed-once. There is **no
per-file merge of any file** (see "The instruction-merge machinery is gone"
below).

### 8.2 Content moves (a rename, not a loss)

⚑ **`@system.base_template` superseded in v1.8.0 — see
"Template and per-agent store moves" in the v1.8.0 guide.** Same
correction as "Layered seed-once template" above: the live key is `system.template`, naming the
template root, not the flat box-home dir this row implies.

| Old on-disk content | New location |
|---|---|
| `templates/<agent>/standard/*` | `@agent.<agent>.template` (= `@system.agents/<agent>/template`) |
| `templates/general/{base,standard}/*` | `@system.base_template` (flat — no `general/`, no variant subdir) |

Hand-move your existing template content accordingly. The base template is now
**flat** (no `general/base` vs `general/standard` split).

### 8.3 Shell-variant selector dropped

The template-variant selector (`crab.shell` / `template_name`, default `"standard"`)
is **gone**. There is one fixed `@agent.<agent>.template` per agent — no variant
subdirectory. `box.shell` now means **only the login shell**. (If a need for
variants reappears it can return later as a creation-time `box create --template
<variant>` flag, not a cascade setting.) Remove any `shell:`/`template_name:`
variant key from your agent config.

### 8.4 The instruction-merge machinery is gone

The section-marker merge that concatenated base / template / project layers of
`CLAUDE.md` is **deleted**, and nothing per-file replaced it: a template layer is a
plain ordered copy, last-wins, seed-once (see "Layered seed-once template"). No
template ships an agent instruction file of its own any more, so there is nothing
left for a merge to combine.

⚑ **Do not fold your content into the file your agent reads its instructions
from.** That file is an **output**. Each agent plugin names it with
`KANIBAKO_DIRECTIVE_FINAL`, and the flattener rewrites it from your directive tree
at every box start; the in-box supervisor then keeps it matching that tree for the
rest of the box's life. Anything hand-written there is overwritten without a word.

**If you relied on the merge markers, your content goes into the tree the flattener
reads, not the file it writes** — the canon. Which book takes it depends on who it
is for:

- Guidance you want **shared across boxes** belongs to a **handbook** chapter, in
  the canon contribution root of the scope it applies to — system, agent, workset,
  or box. A handbook chapter is host-side content bound read-only into the box, so
  you edit it on the host.
- Guidance that is **only ever this box's** belongs to the **notebook**, which a
  template layer may seed at creation and which the box owns from then on.

See "The canon books — where your instruction files now live" in the [v1.8.0
guide](#migrating-to-kanibako-v180) for the layout and each scope's source, and
"The flattened directives file: no generated headings, a new link form" in
the [v1.8.0 guide](#migrating-to-kanibako-v180) for what the flattener makes of them.

⚑ **Inside the canon, a template layer may seed the notebook and the workbook
only.** The charter and the handbook reach the box as read-only binds, not as
box-home seeds; a copy into either region is hidden by a bind or shown read-only
beside the books, never the box's own.

### 8.5 ⚑ Host-config IMPORT removed (the headline break)

kanibako no longer copies your **host** agent config into a fresh box. Each agent's
import is removed:

| Agent | Host source no longer imported | What replaces it |
|---|---|---|
| claude | `~/.claude.json` (the `oauthAccount` / `hasCompletedOnboarding` / `installMethod` allowlist) | a curated static `.claude.json` onboarding stub (`{"hasCompletedOnboarding": true}`) in the claude template + your synced `~/.claude/.credentials.json` |
| codex | `~/.codex/config.toml` | a curated `config.toml` in the codex template (or codex's built-in defaults) |
| goose | `~/.config/goose/config.yaml` (the provider/model/**extensions**/**instructions** allowlist) | provider/model via the `agent.goose.env.GOOSE_PROVIDER` / `GOOSE_MODEL` settings, with `model` unset or `null` (below); extensions/instructions = the **curated goose template set** |

What you must now do instead:

- **claude:** authentication flows from the **synced** `~/.claude/.credentials.json`
  (still synced every launch) plus the template's onboarding stub. Your host
  `~/.claude.json` settings (including `oauthAccount`) no longer seed the box.
- **goose:** set provider/model as settings (`agent.goose.env.GOOSE_PROVIDER`,
  `agent.goose.env.GOOSE_MODEL`) rather than relying on your host `config.yaml`, and leave `model`
  unset or `null`: a `model` that resolves to a value, `""` included, realizes `GOOSE_MODEL`
  itself, and the two refuse (*Realized variables are settings entries, and setting one by hand now refuses*).
  ⚑ **Your host goose `extensions` and `instructions` are NOT carried into boxes** —
  this is an accepted loss; boxes use the template's curated set. Place any extension
  config you want in boxes into the goose template (`@agent.goose.template`).
- **codex:** codex runs on built-in defaults; place any custom config in the codex
  template (`@agent.codex.template`).
- **any agent:** to ship custom per-agent config into boxes, put it in that agent's
  template dir (`@system.agents/<agent>/template`) — it seeds via layer 2.

**Credential SYNC** (separate from host-config import): claude `.credentials.json`,
codex `auth.json`, and goose `secrets.yaml` are two-way synced on every launch.

> **Update (1.8.0):** goose syncs only `secrets.yaml` (*goose's `config.yaml` stays in the box,
> and `custom_providers/` is not synced*).

---

## 9. Agent descriptors, the per-box meta file & box-side vault dest

The agent descriptor model is finalized in 1.6.0; most of it is internal (the
plugin contract). The user-visible pieces are three on-disk / box-layout changes.

### 9.1 Per-agent YAML section `crab:` → `agent:`

⚑ **Superseded in v1.8.0 — see *"An agent's settings file has ONE level: everything sits
directly under `self:`"*.** The top-level section token
renamed from `crab` to `agent` at 1.6.0, as shown below, but that is no longer
the file's root spelling either: v1.7.2 renamed it again, to **`self:`**
(`_ROOT` in `settings/agent_file.py`). Renaming a `crab:` section to `agent:` today still
leaves the file unrecognized — go straight to `self:`, and read that section for the
full current shape (every category flat under one `self:` level).

```yaml
# 1.6.0-era                      # superseded again in v1.8.0
crab:                            self:
  model: opus                      model: opus
```

⚑ **Hard break, no back-read.** A file with a `crab:` **or** `agent:` section is
not recognized until you rename the section to `self:`. (This is in addition to
the cascade-level and key renames in "crab → agent rename".)

### 9.2 Per-box meta file `project.yaml` → `settings.yaml`

The per-box metadata file is renamed `project.yaml` → **`settings.yaml`** in **every**
mode (primary, named, and standalone). See "`project.yaml` → per-box `settings.yaml`" for where each
mode's file lives; "STANDALONE layout & identity" for the standalone walk marker (`box_data/` dir +
`<root>/settings.yaml`). (Both filenames are superseded in v1.8.0, which names each settings file
for its own tier — `box.yaml` for the per-box file, `workset.yaml` for a standalone root: "Each
settings file is now named for its tier: `box.yaml`, `workset.yaml`, `agent.yaml`" in the v1.8.0
guide.)

⚑ **What the file actually contained at 1.6.0 (on-disk format, now superseded — see the
correction below).** At 1.6.0 the per-box `settings.yaml` stored construct-time box
metadata in two YAML sections, `project:` and `resolved:` — the *physical* on-disk
shape you would have seen if you opened the file. (The keyspace documented this
metadata as the logical `meta.box.*` / `meta.workset.*` model; the on-disk layout used
these two sections rather than nested `meta.box.*` tables.)

```yaml
project:
  mode: primary            # primary | named | standalone  (was project.mode; NO layout field)
  enable_vault: true
  group_auth: true
  name: <box name>
resolved:
  workspace: <project dir>
  shell: <login shell>
  vault_ro: <host vault ro path>
  vault_rw: <host vault rw path>
  metadata: <metadata path>
  project_hash: <hash>
```

🛑 **CORRECTION (as of 1.8.0): this shape is DEAD, not a target to "keep."** The
identity/construct-time rework since 1.6.0 (P8b/P8c) deleted the readers AND writers of
the `project:` / `resolved:` sections outright (`read_project_meta` /
`write_project_meta` no longer exist). **Nothing in the current code reads a `project:`
table, ever, for any of its four members:**

| Old field (`project:` table) | Current reality |
|---|---|
| `mode` | not read; identity comes from the registry + on-disk layout walk, never a stored mode field (`launch/box_resolve.py`) |
| `enable_vault` | **not read** — `box.enable_vault` (§2b) is sparse-written/read from a `box:` table only (`settings/config.py` `write_box_enable_vault`/`read_box_enable_vault`). **A stored `project.enable_vault: false` is silently ignored and the box launches with the vault ENABLED** — move it by hand, do not leave it under `project:`. |
| `group_auth` | not read; superseded by `box.auth.global_enabled` / `box.auth.workset_enabled` (§2b, 2026-07-01) |
| `name` | not read; a standalone box's identity is composed `<kuid>_<dir-leaf>` from the stored `workset.kuid` plus the live directory name, never from a stored `project.name` (`project/import_reconcile.py`, `launch/box_identity.py:compose_standalone_name`) |

The `resolved:` section is likewise dead — it is not written or read anywhere in current
code.

**What to actually do when migrating an old `project.yaml`:** rename the file to
`box.yaml` (see "Each settings file is now named for its tier: `box.yaml`, `workset.yaml`,
`agent.yaml`" in the v1.8.0 guide), then **discard the `project:` / `resolved:` sections entirely**
— do NOT carry that layout forward. Recover any value you still need under its current key: only a
**non-default** `enable_vault: false` needs recovering, written under a `box:` table instead:

```yaml
box:
  enable_vault: false
```

`mode`, `group_auth`, and `name` are self-deriving and need no manual carry-forward. A
moved/copied tree keeps its identity on drop-in import via the mechanism in "Drop-in detection &
import (NEW behavior)", not via a carried `name` field.

### 9.3 Box-side vault dest `~/share-ro` / `~/share-rw` → `~/vault/ro` / `~/vault/rw`

This change is detailed in **"Box-side vault path moved: `~/share-ro` / `~/share-rw` → `~/vault/ro`
/ `~/vault/rw`"** — cross-reference it, not duplicated here. In short: inside the box, the vault is
now mounted at `~/vault/ro` / `~/vault/rw` (previously `~/share-ro` / `~/share-rw`). Update any
in-box scripts, aliases, or agent instructions accordingly. The host-side vault source is unchanged;
the old in-workspace `~/workspace/vault` tmpfs mask is REMOVED (see "Box-side vault path moved:
`~/share-ro` / `~/share-rw` → `~/vault/ro` / `~/vault/rw`").

### 9.4 Host agent-config import removed

The removal of host agent-config import (claude `.claude.json`/`oauthAccount`, codex
`config.toml`, goose `extensions`/`instructions`) is detailed in **"⚑ Host-config IMPORT removed
(the headline break)"** — cross-reference it. It is the user-facing behavior change that the
finalized descriptors carry; the descriptor model change itself is internal.

---

## 10. Agent selection, blanket flags & file-only `system.*`

The 1.6.0 pre-public clean-house also overhauls how an agent is chosen and how a
command targets a box. These are **breaking** and require action on upgrade.

### 10.1 No agent is auto-picked when 2+ are installed (BREAKING)

> **Superseded in v1.8.0.** No agent is auto-picked at *any* installed count now, and `setup`'s skip
> is gated at every count. The count table and the skip rule below are the 1.6.0 state, kept as the
> record of that upgrade — see "One installed agent is no longer picked for you" in the
> [v1.8.0 guide](#migrating-to-kanibako-v180) for what runs today.

Previously, `kanibako` (i.e. `start`) with no explicit or configured agent would
**arbitrarily launch one of the installed agents** — the first in plugin-discovery
order (the "goose-by-luck" footgun, since the `kanibako` meta-package installs all
three). That arbitrary pick is **removed**.

The new resolution cascade (highest precedence first) is
`--agent > box > workset > system default`. If nothing resolves, the **installed
count** decides — with **no ordering and no tie-break**:

| Installed agents | Behavior |
|---|---|
| exactly 1 | used implicitly (unambiguous — no change for single-agent users) |
| 0 | **error**: install a plugin (or use `kanibako shell`) |
| **2+** | **error**: pick one — run `kanibako setup` or pass `--agent <name>` |

**What you must do:** if you run the meta-package (2+ agents) and relied on the
implicit pick, choose a default once with **`kanibako setup`**, or pass
`--agent <name>` per invocation. This applies uniformly to every agent-requiring
command (`start`, `box start`, `agent reauth`, …) — not just launch.

`kanibako shell` is the **sole** plain-shell path: it never resolves an agent and never
errors on agent selection (the emergency-recovery hatch into the container).

### 10.2 `setup` now selects a default agent

`kanibako setup` gained an interactive step (the **only** interactive prompt in the
CLI): on a TTY it lists detected agents in a numbered menu and writes your pick as
the host-global default. A "skip" option is offered; with 2+ agents installed skip is
**gated** — it warns that a naked launch will then fail and requires an explicit
`y`/`yes`, otherwise it re-prompts. With exactly one agent, skip is harmless.

- Non-interactive: `kanibako setup --agent <name>` (validated against installed
  plugins; unknown name is an actionable error, no prompt).
- Non-TTY without `--agent` (CI / headless): selection is skipped gracefully — no
  prompt — with a note to set it later.

`setup` also records a **completion marker** (`system.setup_completed`, the build
version). Agent-requiring commands print a **non-blocking** stderr nudge when setup
has never been run (or the recorded version predates a setup-affecting change), then
proceed — it never blocks the single-agent happy path.

### 10.3 `system.*` config keys are file-only (BREAKING)

`kanibako system set system.<key>=<value>` (and `system reset`) no longer SET any
`system.`-prefixed key — including `system.default_agent`. The CLI still **reads and
shows** them; it refuses to set them and points you at the config file:

- To set the default agent: run **`kanibako setup`** (it writes it for you), or edit
  `global/settings.yaml`'s `[agent.default] default_agent` directly.
  > ⮕ **SUPERSEDED IN v1.8.0** (see "Settings keys renamed or retired" in the
  > [v1.8.0 guide](#migrating-to-kanibako-v180)): the key is now `system.agent`, it lives in that
  > file's `system:` table, and it IS CLI-settable — `kanibako system set
  > system.agent=<name>`. Only the layout-PATH keys stay file-only.
- To change a structural path (e.g. `config.data`, formerly spelled `system.data` — "Settings keys
  renamed or retired" in the v1.8.0 guide and "Key renames / new / deleted" in this one): edit
  `~/.config/kanibako_config.yaml`.

Non-`system.`-prefixed settings (e.g. `model`, `box.image`) remain CLI-settable at
every scope, including the global tier (`kanibako system set model=opus`).

**What you must do:** replace any scripted `kanibako system set system.*=…`
invocations with a `setup` run or a direct file edit.

### 10.4 Blanket `--agent` and `--box` flags

Two flags now parse on every command (passing one to an unrelated command is an
error, not a silent no-op):

- **`--agent <name>`** — uniform, top-precedence agent override. Pulls that agent's
  whole config. **How long it lasts depends on the command:** `start`, `box start`,
  and `agent reauth` apply it for that invocation only; `create` and `box create`
  **save** it into the new box's own `pref.system.agent`, so a later bare
  `kanibako start` runs that agent (change it with
  `kanibako box set pref.system.agent=<name>`).
- **`--box <name-or-path>`** — universal **subject/anchor** selector: act on a box
  that is not your cwd. The value is a path OR a box name (**name takes precedence**);
  it replaces the need to `cd` into the box. It coexists with the box-command
  destination group (`--default/--standalone/--workset` on `move`/`convert`), which is
  an orthogonal axis: `kanibako box convert --box mybox --standalone` works.

⚑ **Parsing is universal; the help is not.** Each flag is listed in a command's `--help` only where
it applies — offering `--box` under `rig list`, or `--agent` under `system get`, would advertise a
flag that command answers with an error. Passing one anyway still reaches that error, and the error
names the commands the flag does apply to, so a misplaced flag is told where to go rather than
merely rejected.

### 10.5 `-p`/`--project` removed (clean break)

The old `refresh -p/--project` flag is **removed outright** with no deprecation alias.
Use `--box <name-or-path>` instead.

### 10.6 Box-name constraints (NEW)

New box names (at creation / `--name`) are validated against a blocklist. Allowed:
unicode letters/digits plus interior `_`, `-`, `.`. Blocked: control characters, all
whitespace, every ASCII punctuation char except `_ - .`, the names `.` and `..`, a
leading `-` or `.`, a trailing `.` or whitespace, and length over 64. Uppercase ASCII
folds to lowercase. Pre-existing non-conforming boxes still resolve but are **flagged**
(warned), not rejected — rename them at your convenience.

## 11. Removed deprecation shims (rename-class; clean break)

The transitional aliases that bridged the old naming to the frozen
`box` / `agent` / `rig` model are **removed outright** — there are no deprecation
warnings or fallbacks left. Update to the canonical forms:

| Old (removed)                     | Use instead                                  |
|-----------------------------------|----------------------------------------------|
| `kanibako image ...`              | `kanibako rig ...`                            |
| `kanibako container ...`          | `kanibako box ...`                            |
| `kanibako rig create <name>`      | `kanibako rig extend <name> --from <rig>`     |
| `kanibako rig create --template T`| `kanibako rig prep T`                         |
| `kanibako rig rebuild [<img>]`    | `kanibako rig prep [<name>] --force`          |
| `... config image[=...]`          | `... config box.image[=...]`                  |
| `... config agent[=...]`          | `... config box.agent[=...]`                  |

The `image` / `agent` short config-key names no longer resolve to anything; only
the canonical `box.image` / `box.agent` keys are recognized (setting an `image`
or `agent` key is now an "unknown key" error). Image-freshness notices that used
to suggest `kanibako rig rebuild` now point to `kanibako rig update`.

---

## 12. Removed data-relocation shims (clean break; no auto-migration)

The auto-handlers that silently moved or read your old on-disk state are
**removed outright**. They may strand state created by older versions — migrate
it by hand using the tables below.

### 12.1 Snapshot `.tar.xz` archives → directory snapshots

Vault snapshots are now **directory snapshots only** (`reflink` / `hardlink`).
The legacy compressed-archive format is no longer created, listed, restored, or
pruned; a leftover `*.tar.xz` file under `<vault>/.versions/` is simply ignored
(not shown by `kanibako box vault list`, never picked up by `prune`).

To recover data from an old archive, extract it manually:

```bash
# Recover a legacy archive into a directory snapshot (named by its timestamp).
cd <vault>/.versions
mkdir 20260221T103000Z
tar -xJf 20260221T103000Z.tar.xz -C 20260221T103000Z
rm 20260221T103000Z.tar.xz      # optional: it is otherwise ignored
```

After that the directory is a normal snapshot, restorable with
`kanibako box vault restore 20260221T103000Z`.

### 12.2 Config & env files at old locations

`config_file_path` now resolves **only** the current location, and the global
`env` file is no longer read by anything — the whole system-tier env reader is
deleted (see "The `env` family: the `env` FILES are gone and `env.<VAR>` is refused" in the v1.8.0
guide). If you have files at the old paths, move them yourself:

| What        | Old location (no longer read/moved)        | Current location                |
|-------------|--------------------------------------------|---------------------------------|
| Main config | `$XDG_CONFIG_HOME/kanibako/kanibako.yaml`  | `$XDG_CONFIG_HOME/kanibako_config.yaml` |
| Global env  | `$XDG_CONFIG_HOME/kanibako/env`            | not a file any more — the `system.env.<VAR>` setting key (see "The `env` family: the `env` FILES are gone and `env.<VAR>` is refused" in the v1.8.0 guide) |

```bash
mv ~/.config/kanibako/kanibako.yaml ~/.config/kanibako_config.yaml
# There is no system-tier env FILE to move the old one to (see "The `env` family: the `env` FILES are gone and `env.<VAR>` is refused" in the v1.8.0 guide: the reader
# that used to load it is deleted). Move each VAR=value line to a key instead:
kanibako system set system.env.<VAR>=<value>
```

(`$XDG_CONFIG_HOME` defaults to `~/.config`. Adjust if you set it explicitly.)
