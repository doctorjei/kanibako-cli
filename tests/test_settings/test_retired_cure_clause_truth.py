# --------------------------------------------------------------------------- #
# The retired-entry cure's PARENT clause: every sentence true for the arm that
# prints it, and the printed sequence runnable top to bottom
# --------------------------------------------------------------------------- #
#
# The delete-before-``set`` step names the parent tables a literal delete of the
# retired entry can strand, and promises that the ``set`` below refuses the
# write while the entry is there. Both halves of that promise have been false:
#
#   * at the levels whose cure lands outside the file holding the stale entry, the
#     ``set`` succeeds (rc 0) and the promised refusal never arrives; and
#   * for the stranded parent, an empty root table is ACCEPTED at the workset and
#     box tiers (rc 0) while a null ``pref:`` and a nested ``pref.agent.claude:
#     {}`` are both refused (rc 1) — so no per-level wording can be true.
#
# ⛔ THE REFUSAL IS NOT PER LEVEL. At the ``agent`` tier it turns on the ARM: the
# cure writes the persona the entry is STORED UNDER, so one entry refuses under
# its own persona and succeeds under another's. Measured per arm in section 5.
#
# What is therefore stated unconditionally is the one fact that holds at every
# level and for every shape: a table left with nothing under it parses as null,
# and a null under a table key is an entry that is not a key (§0).

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from kanibako.settings.agent_config import agent_settings_path
from kanibako.settings.agent_file import _refuse_nested_tables
from kanibako.settings.config_io import convert_legacy_doc_text, dump_doc, parse_doc_text
from kanibako.settings.settings_assemble import (
  file_spelled_parents,
  refuse_retired_keys,
)
from kanibako.settings.settings_resolve import (
  SET_TARGETS_ITS_OWN_FILE,
  SettingsError,
)

#: ⚑ THE TREE UNDER REVIEW, carried to the CHILD explicitly — ``pythonpath=["src"]``
#: covers PYTEST's own imports only, and the child is a fresh interpreter.
REPO_SRC = str(Path(__file__).resolve().parents[2] / "src")

_LEVELS = ["base", "system", "workset", "box", "agent"]

#: The refusal this step promises, and the truth it states in its place.
_PROMISES_REFUSAL = "§2a refuses a write that collides with a retired entry"
_PROMISES_NO_REFUSAL = "it does not refuse this entry"
_PROMISES_BAD_ENTRY_REFUSAL = "§2a refuses a write that collides with a bad entry"

#: ``  Delete the `agent: default: default_agent` entry from /p FIRST — and `a:` / `b:`
#: with it, if that leaves them empty: …`` — the step, and the parents it names.
_DELETE_STEP = re.compile(
  r"Delete the `(?P<entry>[^`]+)` (?:entry|table) from (?P<where>\S+) FIRST"
  r"(?: — and (?P<parents>.+?) with it)?",
)
_FIX_CMD = re.compile(r"^\s*Fix: (kanibako [^\n]+)$", re.MULTILINE)


def _file_key_refusal(level, raw=None):
  with pytest.raises(SettingsError) as exc:
    refuse_retired_keys(
      raw or {"box": {"agent_name": "claude"}},
      level=level,
      path=Path("/x/settings.yaml"),
    )
  return str(exc.value)


# --------------------------------------------------------------------------- #
# 1 · the clause promises a refusal ONLY where the set gives one
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("level", sorted(SET_TARGETS_ITS_OWN_FILE))
def test_the_clause_promises_the_refusal_where_the_set_gives_one(level) -> None:
  msg = _file_key_refusal(level)
  assert _PROMISES_REFUSAL in msg, "this level's cure writes its own file (measured rc 1)"
  assert _PROMISES_NO_REFUSAL not in msg


@pytest.mark.parametrize("level", ["agent", "base"])
def test_the_clause_never_promises_a_refusal_the_set_does_not_give(level) -> None:
  """The defect: a cure that lands outside the file holding the stale entry is
  written (rc 0), so promising a refusal sends the reader after a block that
  never comes."""
  msg = _file_key_refusal(level)
  assert _PROMISES_REFUSAL not in msg
  assert _PROMISES_NO_REFUSAL in msg


def test_the_level_set_is_the_measured_one() -> None:
  assert SET_TARGETS_ITS_OWN_FILE == {"system", "workset", "box"}
  assert not (SET_TARGETS_ITS_OWN_FILE & {"agent", "base"})


# --------------------------------------------------------------------------- #
# 2 · the stranded-parent reason is true at EVERY level and every shape
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("level", _LEVELS)
def test_the_stranded_parent_is_never_called_a_refusal(level) -> None:
  """An empty root table is ACCEPTED at the workset and box tiers (rc 0) while a
  null and a nested empty table are refused (rc 1) — so no wording here may claim
  the ``set`` refuses it."""
  msg = _file_key_refusal(level)
  assert "refused the same way" not in msg
  step = _DELETE_STEP.search(msg)
  assert step and step.group("parents"), f"no parent named at {level}:\n{msg}"
  tail = msg[step.end() :]
  assert "parses as null" in tail and "entry that is not a key (§0)" in tail


def test_every_enclosing_table_up_to_the_top_level_is_named() -> None:
  """Derived from the retired key's OWN path, so it holds at any depth rather than
  from a table of parents measured at one."""
  assert file_spelled_parents(("agent", "default", "default_agent")) == [
    "`agent: default:`",
    "`agent:`",
  ]


def test_a_top_level_leaf_has_no_parent_to_strand() -> None:
  assert file_spelled_parents(("agent_name",)) == []


# --------------------------------------------------------------------------- #
# 3 · THE BAR: each printed cure, run through the real CLI, as printed
# --------------------------------------------------------------------------- #


class _Tree:
  """A real, isolated kanibako tree the CLI can be run against."""

  def __init__(self, env, std, agents, home):
    self.env, self.std, self.agents, self.home = env, std, agents, home

  @property
  def system_path(self) -> Path:
    return Path(str(self.std.settings))

  def agent_file(self, node: str) -> Path:
    from kanibako.settings.agent_file import agent_settings_path

    path = agent_settings_path(self.agents, node)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path

  def cli(self, *argv, cwd=None):
    return subprocess.run(
      [sys.executable, "-m", "kanibako", *argv],
      env=self.env,
      capture_output=True,
      text=True,
      cwd=str(cwd or self.home),
      timeout=300,
    )

  def printed_cure(self, refusal: str) -> str:
    found = _FIX_CMD.search(refusal)
    assert found, f"no runnable `Fix: kanibako …` line in:\n{refusal}"
    return found.group(1)


@pytest.fixture
def tree(tmp_path, monkeypatch):
  """Isolated HOME/XDG with a written global config, so path resolution is real.

  ⚑ THE SETUP RUNS IN THIS PROCESS while the steps run in a CHILD, so the env is
  pushed into ``os.environ`` too or the two read different trees.
  """
  from kanibako.settings.agent_config import agents_dir
  from kanibako.settings.config import load_config, write_global_config
  from kanibako.settings.paths import load_std_paths

  dirs = {n: tmp_path / n for n in ("home", "config", "data", "state", "cache", "runtime")}
  for directory in dirs.values():
    directory.mkdir()
  env = {
    "HOME": str(dirs["home"]),
    "XDG_CONFIG_HOME": str(dirs["config"]),
    "XDG_DATA_HOME": str(dirs["data"]),
    "XDG_STATE_HOME": str(dirs["state"]),
    "XDG_CACHE_HOME": str(dirs["cache"]),
    "XDG_RUNTIME_DIR": str(dirs["runtime"]),
    "PYTHONPATH": os.pathsep.join((REPO_SRC, os.environ.get("PYTHONPATH", REPO_SRC))),
    "KANI_WT": str(Path(REPO_SRC).parent),
    "PATH": os.environ.get("PATH", ""),
  }
  for name, value in env.items():
    monkeypatch.setenv(name, value)
  cfg = dirs["config"] / "kanibako.cfg"
  write_global_config(cfg)
  std = load_std_paths(load_config(cfg))
  return _Tree(env, std, agents_dir(std.data_path), dirs["home"])


def _perform_printed_delete(path: Path, refusal: str) -> "tuple[list, list]":
  """Apply the message's OWN delete step to the file at *path*, literally.

  Leaf first, then each parent the leaf's removal leaves empty, exactly as the
  sentence names them. Nothing is unlinked and nothing is added.
  """
  found = _DELETE_STEP.search(refusal)
  assert found, f"no delete step to perform in:\n{refusal}"
  entry = (
    found.group("entry").split(": ")
    if ": " in found.group("entry")
    else found.group("entry").split(".")
  )
  parents = []
  for spelled in (found.group("parents") or "").split("/"):
    spelled = spelled.strip().strip("`")
    if not spelled:
      continue
    segments = spelled.split(": ") if ": " in spelled else spelled.split(".")
    if segments[-1].endswith(":"):  # the colon is the table's, not the key's
      segments[-1] = segments[-1][:-1]
    parents.append(segments)

  doc = parse_doc_text(path.read_text()) or {}
  holder = doc
  for part in entry[:-1]:
    holder = holder[part]
  assert entry[-1] in holder, f"the message names {entry}, which the file does not hold"
  del holder[entry[-1]]
  for parent in parents:  # innermost first, as printed
    spot = doc
    for part in parent[:-1]:
      spot = spot.get(part, {})
    stranded = spot.get(parent[-1])
    if isinstance(stranded, dict) and not stranded:
      del spot[parent[-1]]
  dump_doc(path, doc)
  return entry, parents


def test_the_system_file_cure_runs_end_to_end(tree, tmp_path) -> None:
  """The selection cure with the system file holding ONLY the retired chain: delete
  the entry, remove every table the deletion leaves empty, then run the printed
  ``set``. An ``agent: {}`` left behind is what refused the ``set`` before every
  enclosing table was named — the file here must end clean, not half-emptied."""
  tree.agent_file("claude").write_text(convert_legacy_doc_text("self:\n  model: opus\n"))
  stale = tree.system_path
  stale.parent.mkdir(parents=True, exist_ok=True)
  stale.write_text(convert_legacy_doc_text("agent:\n  default:\n    default_agent: goose\n"))
  proj = tmp_path / "proj"
  proj.mkdir()

  first = tree.cli("agent", "reauth", str(proj))
  refusal = first.stdout + first.stderr
  assert first.returncode != 0, f"the stale key was not refused:\n{refusal}"
  assert "'system.default_agent' is RETIRED" in refusal
  assert _PROMISES_REFUSAL in refusal, "this cure writes the file the entry is in"

  entry, parents = _perform_printed_delete(stale, refusal)
  assert entry == ["agent", "default", "default_agent"]
  assert parents == [["agent", "default"], ["agent"]], "every enclosing table, top to bottom"
  assert parse_doc_text(stale.read_text()) == {}, f"left behind: {stale.read_text()!r}"

  printed = tree.printed_cure(refusal)
  cure = tree.cli(*printed.split()[1:])
  assert cure.returncode == 0, f"{printed!r} failed:\n{cure.stdout}{cure.stderr}"
  assert stale.read_text().strip() == 'system:\n  agent: "goose"', stale.read_text()

  again = tree.cli("agent", "reauth", str(proj))
  assert "is RETIRED" not in again.stdout + again.stderr, "the refusal survived its cure"


def test_the_nested_table_arm_runs_end_to_end(tree) -> None:
  """``agent_file`` shares this helper, so its arm takes the same measured sentence.
  Following its printed steps must still work, and the value must be the one printed."""
  stale = tree.agent_file("shell")
  stale.write_text(
    convert_legacy_doc_text('self:\n  claude:\n    env:\n      KANI_PROBE: "yes"\n')
  )
  tree.agent_file("claude").write_text(convert_legacy_doc_text("self:\n  model: opus\n"))

  first = tree.cli("agent", "show", "shell")
  refusal = first.stdout + first.stderr
  assert first.returncode != 0, f"the nested table was not refused:\n{refusal}"
  assert _PROMISES_REFUSAL not in refusal, (
    "`agent set claude` writes claude's file, not shell's — measured rc 0"
  )
  assert _PROMISES_NO_REFUSAL in refusal

  entry, parents = _perform_printed_delete(stale, refusal)
  assert entry == ["self", "claude"]
  assert parents == [["self"]]

  printed = tree.printed_cure(refusal)
  cure = tree.cli(*printed.split()[1:])
  assert cure.returncode == 0, f"{printed!r} failed:\n{cure.stdout}{cure.stderr}"

  again = tree.cli("agent", "show", "shell")
  assert again.returncode == 0, f"the door still refuses:\n{again.stdout}{again.stderr}"
  read = tree.cli("agent", "get", "claude", "env.KANI_PROBE")
  assert read.returncode == 0, f"the cured key will not read back:\n{read.stderr}"
  assert read.stdout.strip() == printed.split("=", 1)[1], (
    "the value that landed is not the value the cure printed"
  )


@pytest.mark.parametrize(
  ("node", "refuses"),
  [("shell", False), ("claude", True), ("Claude", True)],
)
def test_the_nested_table_arm_promises_a_refusal_only_in_its_own_file(
  node,
  refuses,
  tmp_path,
) -> None:
  """``agent set claude`` writes claude's file: measured rc 1 while that file still
  stores ``self.claude``, rc 0 when shell's does. Case folds as the node does.
  claude's file EXISTS: a ``set`` is printed only into one that does."""
  (tmp_path / "claude").mkdir()
  agent_settings_path(tmp_path, "claude").write_text(
    convert_legacy_doc_text("self:\n  model: opus\n")
  )
  with pytest.raises(SettingsError) as exc:
    _refuse_nested_tables(
      {"claude": {"env": {"KANI_PROBE": "yes"}}},
      node=node,
      path=agent_settings_path(tmp_path, node),
    )
  msg = str(exc.value)
  assert (_PROMISES_BAD_ENTRY_REFUSAL in msg) is refuses
  assert (_PROMISES_NO_REFUSAL in msg) is not refuses
  assert _PROMISES_REFUSAL not in msg, "a nested table is not a retired entry"


def test_the_retired_mirror_in_an_agent_file_promises_its_refusal() -> None:
  """Its cure is ``agent set <agent>``; for the file's own agent that ``set`` reads this
  file and refuses (measured rc 1), so promising nothing would be false."""
  msg = _file_key_refusal("agent", {"box": {"agent": {"model": "sonnet"}}})
  assert "kanibako agent set <agent> model=sonnet" in msg
  assert _PROMISES_REFUSAL in msg
  assert _PROMISES_NO_REFUSAL not in msg


# --------------------------------------------------------------------------- #
# 4 · the stranded-parent wording, against the REAL writers
# --------------------------------------------------------------------------- #


def test_an_empty_root_table_is_ACCEPTED_so_no_wording_may_call_it_refused(tree) -> None:
  """The reason the stranded-parent sentence cannot promise a refusal: at the
  workset tier an empty root table is written straight through."""
  assert tree.cli("workset", "create", "ws1").returncode == 0
  stale = tree.home / "ws1" / "workset.yaml"
  stale.write_text(convert_legacy_doc_text("pref: {}\n"))
  cure = tree.cli("workset", "set", "ws1", "pref.agent.default.access=full")
  assert cure.returncode == 0, (
    "this tier now refuses a stranded empty root table — the wording may be "
    "strengthened, but only after re-measuring every level"
  )


def test_a_stranded_null_root_is_refused_so_the_wording_stops_short_of_claiming(tree) -> None:
  """The neighboring truth that makes a per-level promise impossible: the same tier,
  the same file, the same cure — a null ``pref:`` is refused where ``pref: {}`` is not."""
  assert tree.cli("workset", "create", "ws1").returncode == 0
  stale = tree.home / "ws1" / "workset.yaml"
  stale.write_text(convert_legacy_doc_text("pref:\n"))
  cure = tree.cli("workset", "set", "ws1", "pref.agent.default.access=full")
  assert cure.returncode == 1, (
    "a stranded null is no longer refused here — re-measure before changing the wording"
  )


# --------------------------------------------------------------------------- #
# 5 · THE MEASUREMENT the wording rests on — the real CLI, every level and arm
# --------------------------------------------------------------------------- #


def test_the_system_tier_cure_really_refuses_while_the_entry_is_there(tree) -> None:
  """``SET_TARGETS_ITS_OWN_FILE`` says ``system`` refuses. Prove it, so a writer that
  stops refusing reddens the sentence that depends on it."""
  assert tree.cli("workset", "create", "ws1").returncode == 0
  stale = tree.system_path
  stale.parent.mkdir(parents=True, exist_ok=True)
  stale.write_text(convert_legacy_doc_text("agent:\n  default:\n    default_agent: goose\n"))
  assert tree.cli("system", "set", "system.agent=goose").returncode == 1, (
    "the system `set` no longer refuses a retired entry in its own file — "
    "the clause promising a refusal is now false"
  )


