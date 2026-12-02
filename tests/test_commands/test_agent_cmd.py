"""Tests for kanibako.commands.agent_cmd."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest

from kanibako.settings.agent_config import (
  AgentConfig,
  agent_settings_path,
  agents_dir,
)
from kanibako.settings.agent_file import save as write_agent_config
from kanibako.settings.paths import BoxMode
from kanibako.settings.settings_launch import AuthSource

# Auth 3-tier SHARING fixtures replacing the old ``effective_group_auth`` bool
# (2026-07-01 redesign). ``_resolve_box_auth_source`` returns an ``AuthSource``;
# ``.creds_shared`` is the single-bool gate the reauth path consults. A SHARING box
# picks a non-``box`` tier (here ``global``, ``.creds_shared`` True); a PRIVATE box is
# tier ``box`` (``.creds_shared`` False), the old distinct-auth.
_SHARED_AUTH = AuthSource(
  tier="global",
  global_enabled=True,
  workset_enabled=False,
  global_sync=False,
  workset_source=None,
)
_PRIVATE_AUTH = AuthSource(
  tier="box",
  global_enabled=False,
  workset_enabled=False,
  global_sync=False,
  workset_source=None,
)


#: The label line each display verb prints, keyed by verb.
_LABEL_LINE = {"run_info": "Label:        {}\n", "run_show": "  label = {}\n"}


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def agent_env(config_file, tmp_home):
  """Set up an agent environment with one agent defined."""
  from kanibako.settings.config import load_config
  from kanibako.settings.paths import load_std_paths

  config = load_config(config_file)
  std = load_std_paths(config)

  adir = agents_dir(std.data_path)
  adir.mkdir(parents=True, exist_ok=True)

  # Create a sample agent
  cfg = AgentConfig(
    run_args=["--no-helpers"],
    state={"model": "opus"},
    env={"EDITOR": "vim"},
  )
  write_agent_config(agent_settings_path(adir, "claude"), cfg)

  return std.data_path


@pytest.fixture
def empty_agent_env(config_file, tmp_home):
  """Set up an agent environment with no agents defined."""
  from kanibako.settings.config import load_config
  from kanibako.settings.paths import load_std_paths

  config = load_config(config_file)
  std = load_std_paths(config)
  return std.data_path


# ---------------------------------------------------------------------------
# agent list
# ---------------------------------------------------------------------------


class TestRunList:
  def test_list_with_agents(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_list

    args = argparse.Namespace(quiet=False)
    rc = run_list(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert "claude" in out
    assert "opus" in out

  def test_list_quiet(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_list

    args = argparse.Namespace(quiet=True)
    rc = run_list(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip() == "claude"

  def test_list_empty(self, empty_agent_env, capsys):
    from kanibako.commands.agent_cmd import run_list

    args = argparse.Namespace(quiet=False)
    rc = run_list(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert "No agents" in out

  def test_list_empty_quiet(self, empty_agent_env, capsys):
    from kanibako.commands.agent_cmd import run_list

    args = argparse.Namespace(quiet=True)
    rc = run_list(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert out.strip() == ""

  def test_list_multiple_agents(self, agent_env, capsys):
    """List shows multiple agents sorted by name."""
    from kanibako.commands.agent_cmd import run_list

    adir = agents_dir(agent_env)
    cfg2 = AgentConfig(state={"model": "sonnet"})
    write_agent_config(agent_settings_path(adir, "aider"), cfg2)

    args = argparse.Namespace(quiet=False)
    rc = run_list(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert "aider" in out
    assert "claude" in out


@pytest.fixture
def registered_list_env(empty_agent_env, tmp_path, monkeypatch):
  from types import SimpleNamespace

  from kanibako import cli, persona_store
  from kanibako.plugins.claude.target import ClaudeTarget
  from kanibako.settings import config_io

  adir = agents_dir(empty_agent_env)
  path = agent_settings_path(adir, "scout")
  config_io.dump_doc(path, {"self": {"model": "stored-model"}})
  root = tmp_path / "captured-pg"
  entry = root / "Scout"
  data = {
    "agent": {
      "persona": {"name": "Guide"},
      "harness": {
        "name": "claude",
        "config_store": {"model": "live-model"},
        "auth_var": "TOKEN",
      },
      "secret": "synthetic-manager",
    }
  }
  locate = MagicMock(return_value=root)
  names = MagicMock(return_value={"Scout": entry})
  load = MagicMock(return_value=(entry, data))
  fetch = MagicMock(side_effect=AssertionError("credential fetch"))
  project = MagicMock(side_effect=AssertionError("stored list projected values"))
  legacy = MagicMock(side_effect=AssertionError("stored list read legacy values"))
  monkeypatch.setattr(config_io, "persona_store_location", locate)
  monkeypatch.setattr(config_io, "persona_store_agents", names)
  monkeypatch.setattr(config_io, "load_persona_agent", load)
  monkeypatch.setattr(config_io, "fetch_persona_secret", fetch)
  monkeypatch.setattr(persona_store, "project_registered_persona", project)
  monkeypatch.setattr(persona_store, "read_persona_bundle", legacy)
  monkeypatch.setattr("kanibako.targets.discover_targets", lambda: {"claude": ClaudeTarget})
  monkeypatch.setattr(cli, "_setup_nudge", lambda *args: None)
  return SimpleNamespace(
    adir=adir,
    path=path,
    root=root,
    data=data,
    locate=locate,
    names=names,
    load=load,
    fetch=fetch,
    project=project,
    legacy=legacy,
  )


class TestRegisteredListRecords:
  @staticmethod
  def _cli(capsys, *args):
    from kanibako.cli import main

    with pytest.raises(SystemExit) as result:
      main(["agent", *args])
    captured = capsys.readouterr()
    return result.value.code, captured.out, captured.err

  @pytest.mark.parametrize("invalid", [False, True])
  def test_list_and_get_judge_the_same_registered_file(self, registered_list_env, capsys, invalid):
    from kanibako.settings.config_io import dump_doc

    env = registered_list_env
    doc = {"self": {"model": "stored-model"}}
    if invalid:
      doc["self"]["provider"] = "foreign-provider"
    dump_doc(env.path, doc)
    before = env.path.read_bytes()
    rc, out, err = self._cli(capsys, "list")
    assert rc == int(invalid)
    if invalid:
      assert out == ""
      assert "provider" in err and "agent.scout" in err
    else:
      assert "scout" in out and "stored-model" in out
      assert "live-model" not in out and err == ""
    env.locate.assert_called_once_with()
    env.names.assert_called_once_with(root=env.root)
    env.load.assert_called_once_with("Scout", root=env.root)
    rc, out, err = self._cli(capsys, "get", "Scout", "model")
    assert rc == int(invalid)
    if invalid:
      assert out == ""
      assert "provider" in err and "agent.scout" in err
    else:
      assert out.strip() == "stored-model" and err == ""
    assert env.names.call_count == env.load.call_count == 2
    assert env.path.read_bytes() == before
    env.fetch.assert_not_called()
    env.project.assert_not_called()
    env.legacy.assert_not_called()

  def test_a_later_refused_record_prints_no_earlier_rows(self, registered_list_env, capsys):
    from kanibako.settings.config_io import dump_doc

    env = registered_list_env
    earlier = agent_settings_path(env.adir, "claude")
    dump_doc(earlier, {"self": {"model": "earlier-model"}})
    dump_doc(env.path, {"self": {"provider": "foreign-provider"}})
    before = {path: path.read_bytes() for path in (earlier, env.path)}
    rc, out, err = self._cli(capsys, "list")
    assert rc == 1 and out == ""
    assert "provider" in err and "scout" in err
    assert {path: path.read_bytes() for path in before} == before
    env.names.assert_called_once_with(root=env.root)
    env.load.assert_called_once_with("Scout", root=env.root)
    env.fetch.assert_not_called()
    env.project.assert_not_called()

  def test_quiet_never_reads_records_or_a_broken_store(self, registered_list_env, capsys):
    from kanibako.errors import ConfigError
    from kanibako.settings.config_io import dump_doc

    env = registered_list_env
    dump_doc(env.path, {"self": {"provider": "foreign-provider"}})
    env.locate.side_effect = ConfigError("broken PG store")
    before = env.path.read_bytes()
    assert self._cli(capsys, "list", "--quiet") == (0, "scout\n", "")
    assert env.path.read_bytes() == before
    env.locate.assert_not_called()
    env.names.assert_not_called()
    env.load.assert_not_called()
    env.fetch.assert_not_called()
    env.project.assert_not_called()

  @pytest.mark.parametrize("node", ["claude", "Guide+claude", "shell"])
  def test_native_and_legacy_lists_never_read_pg(self, empty_agent_env, monkeypatch, capsys, node):
    from kanibako import cli, persona_store
    from kanibako.plugins.claude.target import ClaudeTarget
    from kanibako.settings import config_io

    path = agent_settings_path(agents_dir(empty_agent_env), node)
    config_io.dump_doc(path, {"self": {"model": "stored-model"}})
    before = path.read_bytes()
    trap = MagicMock(side_effect=AssertionError("PG access"))
    monkeypatch.setattr(config_io, "persona_store_location", trap)
    monkeypatch.setattr(config_io, "fetch_persona_secret", trap)
    monkeypatch.setattr(persona_store, "project_registered_persona", trap)
    monkeypatch.setattr(persona_store, "read_persona_bundle", trap)
    monkeypatch.setattr("kanibako.targets.discover_targets", lambda: {"claude": ClaudeTarget})
    monkeypatch.setattr(cli, "_setup_nudge", lambda *args: None)
    rc, out, err = self._cli(capsys, "list")
    assert rc == 0 and err == ""
    assert node in out and "stored-model" in out
    assert path.read_bytes() == before
    trap.assert_not_called()

  @pytest.mark.parametrize("unavailable", ["broken", "absent", "uninstalled"])
  def test_unavailable_input_keeps_stored_listing(self, registered_list_env, capsys, unavailable):
    from kanibako.errors import ConfigError
    from kanibako.settings.config_io import dump_doc

    env = registered_list_env
    if unavailable == "broken":
      env.names.side_effect = ConfigError("broken PG store")
    elif unavailable == "absent":
      env.names.return_value = {}
    else:
      env.data["agent"]["harness"]["name"] = "uninstalled"
    dump_doc(env.path, {"self": {"model": "stored-model", "provider": "conceded"}})
    before = env.path.read_bytes()
    rc, out, err = self._cli(capsys, "list")
    assert rc == 0 and err == ""
    assert "scout" in out and "stored-model" in out and "live-model" not in out
    env.names.assert_called_once_with(root=env.root)
    assert env.load.call_count == int(unavailable == "uninstalled")
    assert env.path.read_bytes() == before
    env.fetch.assert_not_called()
    env.project.assert_not_called()
    env.legacy.assert_not_called()


# ---------------------------------------------------------------------------
# agent info
# ---------------------------------------------------------------------------


class TestRunInfo:
  def test_info_valid_agent(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_info

    args = argparse.Namespace(agent_id="claude")
    rc = run_info(args)
    assert rc == 0
    out = capsys.readouterr().out
    # ⚑ THE `Label:` LINE IS THE RESOLVED `agent.claude.label` (D8b), not the file's
    # retired `name` field — so the string is the claude plugin's own declaration.
    assert "Label:" in out and "Claude Code" in out
    assert "opus" in out
    assert "EDITOR" in out
    assert "--no-helpers" in out

  def test_the_plugin_label_beats_a_users_agent_default_label(
    self,
    agent_env,
    config_file,
    capsys,
  ):
    """🛑 [Q91]: the plugin's declared row is ``agent.<a>`` builtin, which outranks a
    user's ``agent.default.label`` — the display floors it where the launch does.

    MUTATION: floor the plugin label at ``agent.default.label`` (the old merged
    floor) and the system file's ``Mine`` prints instead.
    """
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.config import load_config
    from kanibako.settings.config_io import dump_doc
    from kanibako.settings.paths import load_std_paths

    std = load_std_paths(load_config(config_file))
    dump_doc(std.settings, {"agent": {"default": {"label": "Mine"}}})
    capsys.readouterr()
    assert run_info(argparse.Namespace(agent_id="claude")) == 0
    out = capsys.readouterr().out
    assert "Claude Code" in out, out
    assert "Mine" not in out, out

  def test_the_shell_label_ignores_a_users_agent_default_label(
    self,
    agent_env,
    config_file,
    capsys,
  ):
    """🛑 §2d shell fence: ``agent.shell.label`` is a fence row, so ``agent info shell``
    prints it over a user's ``agent.default.label``, which the shell otherwise inherits."""
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.config import load_config
    from kanibako.settings.config_io import dump_doc
    from kanibako.settings.paths import load_std_paths

    std = load_std_paths(load_config(config_file))
    dump_doc(std.settings, {"agent": {"default": {"label": "Mine"}}})
    write_agent_config(
      agent_settings_path(agents_dir(agent_env), "shell"),
      AgentConfig(state={}),
    )
    capsys.readouterr()
    assert run_info(argparse.Namespace(agent_id="shell")) == 0
    out = capsys.readouterr().out
    assert "Command Line Shell (shell)" in out, out
    assert "Mine" not in out, out

  @pytest.mark.parametrize("cleared", [""])
  def test_a_cleared_shell_label_falls_to_the_shell_floor_not_agent_default(
    self,
    agent_env,
    config_file,
    capsys,
    cleared,
  ):
    """🛑 §2d: the shell has no ``agent.default`` door.  A system-file
    ``agent.shell.label`` of ``""`` names no value, and the label falls
    to the shell's own floor — never to a user's ``agent.default.label``.
    (Mutation: keep the ``agent.default`` door for ``shell`` → ``Mine`` prints.)"""
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.config import load_config
    from kanibako.settings.config_io import dump_doc
    from kanibako.settings.paths import load_std_paths

    std = load_std_paths(load_config(config_file))
    dump_doc(
      std.settings,
      {
        "agent": {
          "default": {"label": "Mine"},
          "shell": {"label": cleared},
        }
      },
    )
    write_agent_config(
      agent_settings_path(agents_dir(agent_env), "shell"),
      AgentConfig(state={}),
    )
    capsys.readouterr()
    assert run_info(argparse.Namespace(agent_id="shell")) == 0
    out = capsys.readouterr().out
    assert "Command Line Shell (shell)" in out, out
    assert "Mine" not in out, out

  def test_a_label_stored_EMPTY_still_falls_through_to_the_declaration(
    self,
    agent_env,
    capsys,
  ):
    """EMPTY IS NOT A VALUE AT THIS DOOR, and falsiness stopped being the test for it.

    The read verbs owe the user the difference between a value they wrote and a key they
    never set (spec §2h), so a stored ``""`` RENDERS as the two characters ``""`` — which
    is TRUE, and would print ``Label: ""``.  This door's contract is the opposite one: it
    always prints something, so an empty label falls to the plugin's declaration.  ⚑ The
    door therefore tests the STORED OBJECT, never the rendering; its twin below pins what
    goes wrong when it tests the text instead.
    """
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.agent_file import slot_for, write_leaf

    write_leaf(slot_for(agents_dir(agent_env), "claude", "label"), "")
    capsys.readouterr()
    assert run_info(argparse.Namespace(agent_id="claude")) == 0
    out = capsys.readouterr().out
    assert "Claude Code" in out, out
    assert 'Label: ""' not in out, out

  @pytest.mark.parametrize("stored", ("",), ids=("empty",))
  def test_a_label_the_file_declines_does_not_shadow_the_declaration(
    self,
    agent_env,
    capsys,
    stored,
  ):
    """K4 Step 1: the file's root scalars ride the ``agent.claude`` level, so a stored
    ``""`` label would shadow the plugin's declaration there and send the label to
    ``agent.default.label``. Door 1 declines it and the later doors resolve without the
    file (the plan's Q3: keep today's label). A ``null`` refuses instead
    (``test_start_access_null.py``)."""
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.agent_file import slot_for, write_leaf

    write_leaf(slot_for(agents_dir(agent_env), "claude", "label"), stored)
    capsys.readouterr()
    assert run_info(argparse.Namespace(agent_id="claude")) == 0
    out = capsys.readouterr().out
    assert "Claude Code" in out, out
    assert _LABEL_LINE["run_info"].format("claude") not in out, out

  @pytest.mark.parametrize("verb", ("run_info", "run_show"))
  def test_a_null_label_refuses_naming_the_file_and_key(self, agent_env, verb):
    """keyspec §2h: a ``null`` gives a label no meaning, so the display refuses it."""
    from kanibako.commands import agent_cmd
    from kanibako.errors import ConfigError
    from kanibako.settings.agent_file import slot_for, write_leaf

    slot = slot_for(agents_dir(agent_env), "claude", "label")
    write_leaf(slot, None)
    run = getattr(agent_cmd, verb)
    with pytest.raises(ConfigError) as exc:
      run(argparse.Namespace(agent_id="claude", effective=False))
    assert str(exc.value).startswith(
      f"{slot.path} sets this agent key to null:\n  agent.claude.label\n"
    ), str(exc.value)

  @pytest.mark.parametrize(
    ("node", "refused"),
    [("claude", True), ("default", False)],
  )
  def test_a_system_file_null_label(self, agent_env, config_file, capsys, node, refused):
    """``agent.default.label: null`` is not claude's: the plugin's own row wins."""
    from kanibako.commands.agent_cmd import run_info
    from kanibako.errors import ConfigError
    from kanibako.settings.config import load_config
    from kanibako.settings.config_io import dump_doc
    from kanibako.settings.paths import load_std_paths

    std = load_std_paths(load_config(config_file))
    dump_doc(std.settings, {"agent": {node: {"label": None}}})
    if refused:
      with pytest.raises(ConfigError, match="agent.claude.label"):
        run_info(argparse.Namespace(agent_id="claude"))
    else:
      assert run_info(argparse.Namespace(agent_id="claude")) == 0
      assert "Claude Code" in capsys.readouterr().out

  @pytest.mark.parametrize("verb", ("run_info", "run_show"))
  def test_unreadable_settings_fall_back_to_the_floor_label_with_one_warning(
    self,
    agent_env,
    capsys,
    monkeypatch,
    verb,
  ):
    """1F: when the files that could set the label do
    not read, both display verbs print the floor label and ONE warning line, rc 0.
    The real trigger, an unknown key in the system file, refuses only once 2B lands.
    (Mutation: drop the ``except SettingsError`` in ``_agent_label`` → RED.)"""
    from kanibako.commands import agent_cmd
    from kanibako.settings import config_interface
    from kanibako.settings.settings_resolve import SettingsError

    def _refuse(*_args, **_kwargs):
      raise SettingsError("the system file does not read\nsecond line")

    monkeypatch.setattr(config_interface, "effective_value", _refuse)
    capsys.readouterr()
    run = getattr(agent_cmd, verb)
    assert run(argparse.Namespace(agent_id="claude", effective=False)) == 0
    captured = capsys.readouterr()
    assert "Claude Code" in captured.out, captured.out
    assert [line for line in captured.err.splitlines() if line.startswith("Label:")] == [
      "Label: showing the built-in default — the settings that could set it "
      "did not read: the system file does not read"
    ], captured.err

  @pytest.mark.parametrize("verb", ("run_info", "run_show"))
  def test_a_floorless_row_is_conceded_by_both_doors_alike(
    self,
    agent_env,
    capsys,
    monkeypatch,
    verb,
  ):
    """ONE concession for both declaration paths, so the two doors are compared, not
    each described.

    A row that names no default for a key ``agent.default`` does not declare is
    refused by the shared rule — read from a defaults file the refusal comes out of
    ``setting_descriptors()``, built in Python it comes out of
    :func:`~kanibako.targets.base.descriptor_floor`.  A display verb concedes both
    and prints core's ``agent.default.label`` floor at rc 0; the launch is where the
    refusal is reported.

    The two doors are asserted EQUAL, so the pin is the parity itself: move the
    ``descriptor_floor`` call out of the guard and ``python`` reddens while
    ``defaults_file`` stays green.
    """
    from kanibako.commands import agent_cmd
    from kanibako.settings.settings_resolve import SettingsError
    from kanibako.targets.base import TargetSetting

    def _door(which: str):
      class _Rows:
        @staticmethod
        def setting_descriptors():
          if which == "defaults_file":
            raise SettingsError("behavior entry 'provider' declares no 'default'")
          return [TargetSetting(key="provider", description="LLM provider")]

      return lambda *_args, **_kwargs: _Rows

    run = getattr(agent_cmd, verb)
    seen = {}
    for which in ("defaults_file", "python"):
      monkeypatch.setattr("kanibako.targets.get_target", _door(which))
      capsys.readouterr()
      rc = run(argparse.Namespace(agent_id="claude", effective=False))
      captured = capsys.readouterr()
      seen[which] = (rc, captured.out, captured.err)
    assert seen["defaults_file"] == seen["python"]
    assert seen["python"][0] == 0
    assert _LABEL_LINE[verb].format("claude") in seen["python"][1], seen["python"][1]

  @pytest.mark.parametrize("verb", ("run_info", "run_show"))
  @pytest.mark.parametrize("settings_read", (True, False), ids=("resolved", "unread"))
  def test_a_plugin_less_agent_is_labeled_by_its_name(
    self,
    agent_env,
    capsys,
    monkeypatch,
    verb,
    settings_read,
  ):
    """keyspec §2d: ``agent.default.label`` defaults to the agent's own name
    (``meta.agent.<agent>.name``), so an agent whose plugin cannot be read shows its
    name — through the cascade, and through the floor when the settings do not read."""
    from kanibako.commands import agent_cmd
    from kanibako.settings import config_interface
    from kanibako.settings.settings_resolve import SettingsError

    def _no_plugin(*_args, **_kwargs):
      raise KeyError("no plugin")

    monkeypatch.setattr("kanibako.targets.get_target", _no_plugin)
    if not settings_read:

      def _refuse(*_args, **_kwargs):
        raise SettingsError("the system file does not read")

      monkeypatch.setattr(config_interface, "effective_value", _refuse)
    capsys.readouterr()
    run = getattr(agent_cmd, verb)
    assert run(argparse.Namespace(agent_id="claude", effective=False)) == 0
    out = capsys.readouterr().out
    assert _LABEL_LINE[verb].format("claude") in out, out
    assert "<active>" not in out, out

  def test_a_system_label_resolves_through_a_meta_anchor(
    self,
    agent_env,
    config_file,
    capsys,
  ):
    """1F: ``agent info`` folds the system scope's anchors, so a label that refers to
    one resolves instead of reading as dangling."""
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.config import load_config
    from kanibako.settings.config_io import dump_doc
    from kanibako.settings.paths import load_std_paths

    std = load_std_paths(load_config(config_file))
    dump_doc(std.settings, {"agent": {"claude": {"label": "{meta.agent.claude.name}"}}})
    capsys.readouterr()
    assert run_info(argparse.Namespace(agent_id="claude")) == 0
    out = capsys.readouterr().out
    assert "Label:        claude" in out, out

  def test_a_label_stored_as_two_QUOTE_CHARACTERS_still_displays(
    self,
    agent_env,
    capsys,
  ):
    """THE STORED VALUE AND ITS RENDERING ARE NOT THE SAME QUESTION, and this door asks
    the first one.

    ``label: '""'`` is a two-character STRING a user may perfectly well want, and it
    RENDERS identically to a stored empty string — that is deliberate (spec §2h), and it
    is exactly why a door declining an empty value must not compare text.  One that did
    silently discarded this label and printed the plugin's declaration instead, with no
    message and rc 0.

    ⚑ PINNED AS A PAIR WITH ITS TWIN ABOVE.  Either row alone passes under the wrong
    implementation: the twin passes when the door discards BOTH, and this one passes
    when it discards NEITHER.  Only together do they say "tell them apart".
    """
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.agent_file import slot_for, write_leaf

    write_leaf(slot_for(agents_dir(agent_env), "claude", "label"), '""')
    capsys.readouterr()
    assert run_info(argparse.Namespace(agent_id="claude")) == 0
    out = capsys.readouterr().out
    assert 'Label:        ""' in out, out
    assert "Claude Code" not in out, out

  def test_info_missing_agent(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_info

    args = argparse.Namespace(agent_id="nonexistent")
    rc = run_info(args)
    assert rc == 1
    assert "not found" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# The three §2h empty idioms, at every ``agent`` door that prints a stored value
# ---------------------------------------------------------------------------


class TestTheAgentNounSpellsTheEmptyIdiomsApart:
  """Spec §2h's three empty idioms at the ``agent`` noun: a present-``None`` is ``null``,
  a terminal ``""`` is ``""``, and only an ABSENT key answers "(not set)".

  ⚑⚑ NOT ONE DOOR IN THIS NOUN WAS PINNED FOR ANY OF THEM, which is how ``agent get <node>
  env.<VAR>`` printed Python's ``None`` through a fully green suite — over the same file
  where ``system get agent.<node>.env.<VAR>`` printed ``null``.

  ⚑ THE ``system`` VERB IS THE ORACLE, not a second assertion of the same thing.  Each
  verb reads its OWN scope's file (spec §2a), so both files are seeded with the one table,
  and a pin that only re-states the ``agent`` verb's own output cannot tell a correct
  rendering from a consistently wrong one; the disagreement is the defect, and the
  disagreement is what is asserted.

  ⚑ THE ``"None"`` SWEEP IS AN ORACLE TOO: the failure is a repr leaking SOMEWHERE in the
  block, which an equality on one line cannot see.
  """

  #: One agent file holding each idiom in the record's MODELED tables and in its flat
  #: state — the tables disagreed with each other, so a pin on any one of them is silent
  #: about the rest.
  FILE = {
    "self": {
      "model": None,
      "access": "",
      "env": {"NULLV": None, "EMPTY": "", "PLAIN": "x"},
      "secret_path": {"TOKNULL": None, "TOKEMPTY": ""},
    },
  }

  #: tail → the ONE spelling both verbs must answer with.
  SPELLINGS = {
    "model": "null",
    "access": '""',
    "env.NULLV": "null",
    "env.EMPTY": '""',
    "env.PLAIN": "x",
    "secret_path.TOKNULL": "null",
    "secret_path.TOKEMPTY": '""',
  }

  def _seed(self, data_path):
    from kanibako.settings.config_io import dump_doc

    path = agent_settings_path(agents_dir(data_path), "claude")
    dump_doc(path, self.FILE)
    return path

  @pytest.mark.parametrize("tail", sorted(SPELLINGS))
  def test_get_answers_what_system_get_answers(
    self,
    tail,
    agent_env,
    config_file,
    capsys,
  ):
    """``agent get <node> <tail>`` and ``system get agent.<node>.<tail>``, one table."""
    from kanibako.commands.agent_cmd import run_get
    from kanibako.commands.system_cmd import run_get as system_get
    from kanibako.settings.config import load_config
    from kanibako.settings.config_io import dump_doc
    from kanibako.settings.paths import load_std_paths

    self._seed(agent_env)
    system_file = load_std_paths(load_config(config_file)).settings
    system_file.parent.mkdir(parents=True, exist_ok=True)
    dump_doc(system_file, {"agent": {"claude": self.FILE["self"]}})
    expected = self.SPELLINGS[tail]

    capsys.readouterr()
    assert run_get(argparse.Namespace(agent_id="claude", key=tail)) == 0
    mine = capsys.readouterr().out.strip()

    assert system_get(argparse.Namespace(key=f"agent.claude.{tail}")) == 0
    theirs = capsys.readouterr().out.strip()

    assert mine == expected, mine
    assert theirs == f"agent.claude.{tail}={expected}", theirs

  def test_get_still_says_not_set_for_an_ABSENT_key(self, agent_env, capsys):
    """The state the cure could have destroyed.  Teaching a renderer to answer ``null``
    is exactly how "never set" gets collapsed into "set to null", so absence is pinned
    beside the idioms — in a PARAMETRIC family, where a valid name need not exist."""
    from kanibako.commands.agent_cmd import run_get

    self._seed(agent_env)
    capsys.readouterr()
    assert run_get(argparse.Namespace(agent_id="claude", key="env.NOSUCH")) == 0
    captured = capsys.readouterr()
    assert "(not set)" in captured.err, captured.err
    assert "null" not in captured.out, captured.out

  @pytest.mark.parametrize("door", ["show", "info"])
  def test_the_display_doors_spell_every_idiom_and_no_python_repr(
    self,
    door,
    agent_env,
    capsys,
  ):
    """``agent show`` and ``agent info`` print the same three tables under different
    headings, and each coerced with a bare ``f"{v}"`` — two copies of one missing rule,
    so a pin on either alone leaves the other free to drift."""
    from kanibako.commands import agent_cmd

    self._seed(agent_env)
    capsys.readouterr()
    run = getattr(agent_cmd, f"run_{door}")
    args = argparse.Namespace(agent_id="claude", effective=False)
    assert run(args) == 0
    out = capsys.readouterr().out

    for tail, expected in self.SPELLINGS.items():
      leaf = tail.rpartition(".")[2]
      assert f"{leaf} = {expected}" in out, (tail, out)
    assert "None" not in out, out
    assert "NOSUCH" not in out, out


# ---------------------------------------------------------------------------
# agent config
# ---------------------------------------------------------------------------


class TestRunConfig:
  def test_config_show(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_show

    args = argparse.Namespace(agent_id="claude", effective=False)
    rc = run_show(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert "model = opus" in out

  def test_config_show_folds_the_typed_case_to_the_stored_node(
    self,
    agent_env,
    capsys,
  ):
    """``agent show Claude`` reads the store the launch writes
    (keyspec §0 "An agent's canonical case is carried by its _name_").

    The launch derives the node in lowercase (``agents/claude/``), so the
    verb folds the user-typed harness segment to the same node instead of
    reading ``agents/Claude/`` — a directory the launch never opens. Only
    the harness folds; the ``default`` tier token still passes through to
    the engine's own refusal (see the pseudo-agent tests below).
    """
    from kanibako.commands.agent_cmd import run_show

    args = argparse.Namespace(agent_id="Claude", effective=False)
    rc = run_show(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert "model = opus" in out

  def test_config_get_state_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_get

    args = argparse.Namespace(agent_id="claude", key="model")
    rc = run_get(args)
    assert rc == 0
    assert "opus" in capsys.readouterr().out

  def test_config_get_env_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_get

    args = argparse.Namespace(agent_id="claude", key="env.EDITOR")
    rc = run_get(args)
    assert rc == 0
    assert "vim" in capsys.readouterr().out

  def test_config_get_unset_declared_key(self, agent_env, capsys):
    # A DECLARED key the file does not carry is "(not set)" — the honest read.
    # ⚑ RENAMED from ``test_config_get_missing_key`` and re-keyed with D-5's gate:
    # the old key was ``nonexistent``, which is not a key at all and now REFUSES
    # (see ``TestAgentVerbKeyspaceGate``). "Missing" and "not a key" are two
    # different answers and the verb must not collapse them.
    from kanibako.commands.agent_cmd import run_get

    args = argparse.Namespace(agent_id="claude", key="endpoint")
    rc = run_get(args)
    assert rc == 0
    assert "not set" in capsys.readouterr().err

  def test_config_set_state_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    args = argparse.Namespace(agent_id="claude", key_value="model=sonnet")
    rc = run_set(args)
    assert rc == 0
    assert "Set model=sonnet" in capsys.readouterr().out

    # Verify the file was updated
    path = agent_config_path(agent_env, "claude")
    cfg = load_agent_config(path, node="claude", purpose=ReadPurpose.RESOLVE)
    assert cfg.state["model"] == "sonnet"

  def test_config_set_resolves_against_the_system_scope(self, agent_env, monkeypatch):
    """``agent set`` writes the global per-node store, so its set-time target is
    the SYSTEM scope (spec §2a): it hands over ``std`` and names no box or working set."""
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings import config_interface

    seen: dict = {}

    def spy(*args, **kwargs):
      seen.update(kwargs)
      return "Set spied"

    monkeypatch.setattr(config_interface, "set_config_value", spy)
    assert run_set(argparse.Namespace(agent_id="claude", key_value="model=sonnet")) == 0
    assert seen["std"] is not None
    assert seen.get("proj") is None and seen.get("ws") is None

  def test_config_set_access_accepts_every_tier(self, agent_env, capsys):
    """AUTH-CRITICAL parity: ``agent set <agent> access=<tier>`` is accepted
    and written VERBATIM to the flat agent leaf — the SAME happy path the
    ``config set`` verb takes (test_config_interface.py). All three tiers
    round-trip.
    """
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.config_io import load_doc
    from kanibako.settings.agent_config import agent_config_path

    path = agent_config_path(agent_env, "claude")
    for tier in ("restricted", "editing", "full"):
      rc = run_set(
        argparse.Namespace(
          agent_id="claude",
          key_value=f"access={tier}",
        )
      )
      assert rc == 0
      assert f"Set access={tier}" in capsys.readouterr().out
      assert load_doc(path)["self"]["access"] == tier

  def test_config_set_access_off_enum_rejected(self, agent_env, capsys):
    """AUTH-CRITICAL: ``agent set <agent> access=<junk>`` is REJECTED at set
    time (rc 1, the legal tiers on stderr) and the key is NOT written —
    closing the gap that this sibling verb bypassed the ``config set`` guard
    (commit a368026). Mutation proof: dropping the ``is_access_key`` guard
    lets ``fll`` land verbatim and this reddens.
    """
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.config_io import load_doc
    from kanibako.settings.agent_config import agent_config_path

    rc = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="access=fll",
      )
    )
    assert rc == 1
    assert "restricted | editing | full" in capsys.readouterr().err
    # The typo did not land: the fixture's agent doc has no access key.
    path = agent_config_path(agent_env, "claude")
    assert "access" not in load_doc(path).get("self", {})

  def test_config_set_access_rejects_the_retired_boolean(self, agent_env, capsys):
    """⚑ Muscle memory: ``access`` is an enum, so the old boolean ``auto_approve``
    shape must not sneak back in through the successor key."""
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.config_io import load_doc
    from kanibako.settings.agent_config import agent_config_path

    rc = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="access=true",
      )
    )
    assert rc == 1
    path = agent_config_path(agent_env, "claude")
    assert "access" not in load_doc(path).get("self", {})

  def test_config_set_model_still_succeeds_guard_not_overreaching(
    self,
    agent_env,
    capsys,
  ):
    """CONTROL: the ``access`` guard does NOT over-reach — a freeform
    ``model`` value still writes fine (only ``access`` is validated).
    """
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    rc = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="model=whatever",
      )
    )
    assert rc == 0
    assert "Set model=whatever" in capsys.readouterr().out
    cfg = load_agent_config(
      agent_config_path(agent_env, "claude"), node="claude", purpose=ReadPurpose.RESOLVE
    )
    assert cfg.state["model"] == "whatever"

  def test_config_set_env_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    args = argparse.Namespace(agent_id="claude", key_value="env.PAGER=less")
    rc = run_set(args)
    assert rc == 0
    assert "Set env.PAGER=less" in capsys.readouterr().out

    path = agent_config_path(agent_env, "claude")
    cfg = load_agent_config(path, node="claude", purpose=ReadPurpose.RESOLVE)
    assert cfg.env["PAGER"] == "less"

  def test_config_set_secret_path_key(self, agent_env, capsys):
    # secret_path.<VAR>=<path> stores the POINTER (not a secret) DISCRIMINATED
    # under agent.<node>.secret_path (spec §2a; RENAMED from rc-only env_file).
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    args = argparse.Namespace(
      agent_id="claude",
      key_value="secret_path.ANTHROPIC_AUTH_TOKEN=~/.config/claude/nav/token",
    )
    rc = run_set(args)
    assert rc == 0
    assert "Set secret_path.ANTHROPIC_AUTH_TOKEN=" in capsys.readouterr().out

    path = agent_config_path(agent_env, "claude")
    cfg = load_agent_config(path, node="claude", purpose=ReadPurpose.RESOLVE)
    assert cfg.secret_path["ANTHROPIC_AUTH_TOKEN"] == "~/.config/claude/nav/token"
    # It must NOT have leaked into the plain env map.
    assert "ANTHROPIC_AUTH_TOKEN" not in cfg.env

  def test_config_get_secret_path_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_set, run_get

    run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="secret_path.TOKEN=/secure/token",
      )
    )
    capsys.readouterr()
    rc = run_get(argparse.Namespace(agent_id="claude", key="secret_path.TOKEN"))
    assert rc == 0
    assert "/secure/token" in capsys.readouterr().out

  def test_config_reset_secret_path_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_set, run_reset
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="secret_path.TOKEN=/secure/token",
      )
    )
    capsys.readouterr()
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key="secret_path.TOKEN",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 0
    out = capsys.readouterr().out
    assert "Cleared secret_path.TOKEN set on the agent scope" in out
    assert "falls back through the cascade" in out
    assert "Reset secret_path.TOKEN" not in out
    cfg = load_agent_config(
      agent_config_path(agent_env, "claude"), node="claude", purpose=ReadPurpose.RESOLVE
    )
    assert "TOKEN" not in cfg.secret_path

  def test_config_shell_is_no_longer_a_key_at_all(self, agent_env, capsys):
    # The template-variant ``shell`` axis was removed, so ``shell`` is neither an
    # AgentConfig identity field nor a declared §2d leaf.
    # ⚑ INVERTED BY D-5, DELIBERATELY. It used to land in generic state rc=0 — which
    # was the defect, not the contract: this verb had NO keyspace validation, so a
    # retired name (and anything else) was stored and read back as though it meant
    # something. Under §0 an undeclared key is not a key; the refusal NAMES it.
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.config_io import load_doc

    args = argparse.Namespace(agent_id="claude", key_value="shell=bash")
    rc = run_set(args)
    assert rc == 1
    err = capsys.readouterr().err
    assert "'shell'" in err and "keyspace is CLOSED" in err

    path = agent_config_path(agent_env, "claude")
    assert "shell" not in load_doc(path)["self"]

  def test_config_reset_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    args = argparse.Namespace(
      agent_id="claude",
      key="model",
      all_keys=False,
      force=False,
    )
    rc = run_reset(args)
    assert rc == 0
    # Honest cleared-form (F7): names the CLEAR + the agent scope + the
    # cascade fallback; the old plain "Reset <key>" must be gone.
    out = capsys.readouterr().out
    assert "Cleared model set on the agent scope" in out
    assert "falls back through the cascade" in out
    assert "Reset model" not in out

    path = agent_config_path(agent_env, "claude")
    cfg = load_agent_config(path, node="claude", purpose=ReadPurpose.RESOLVE)
    assert "model" not in cfg.state

  def test_config_reset_env_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    args = argparse.Namespace(
      agent_id="claude",
      key="env.EDITOR",
      all_keys=False,
      force=False,
    )
    rc = run_reset(args)
    assert rc == 0
    out = capsys.readouterr().out
    assert "Cleared env.EDITOR set on the agent scope" in out
    assert "falls back through the cascade" in out
    assert "Reset env.EDITOR" not in out

    path = agent_config_path(agent_env, "claude")
    cfg = load_agent_config(path, node="claude", purpose=ReadPurpose.RESOLVE)
    assert "EDITOR" not in cfg.env

  def test_config_reset_unset_declared_key(self, agent_env, capsys):
    # ⚑ RE-KEYED with D-5's gate, same reason as the get twin: ``nonexistent`` is not
    # a key and now refuses, so this pins the OTHER answer — a real key with no
    # override stored.
    from kanibako.commands.agent_cmd import run_reset

    args = argparse.Namespace(
      agent_id="claude",
      key="endpoint",
      all_keys=False,
      force=False,
    )
    rc = run_reset(args)
    assert rc == 0
    assert "No override" in capsys.readouterr().out

  def test_config_reset_all_forced(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.agent_config import agent_config_path
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config

    args = argparse.Namespace(
      agent_id="claude",
      key=None,
      all_keys=True,
      force=True,
    )
    rc = run_reset(args)
    assert rc == 0
    # Count-based wording, aligned with the other scopes' reset_all: the
    # fixture has env{EDITOR} + [agent]{run_args, model} = 3 overrides.
    assert "Reset 3 override(s)." in capsys.readouterr().out

    path = agent_config_path(agent_env, "claude")
    cfg = load_agent_config(path, node="claude", purpose=ReadPurpose.RESOLVE)
    assert cfg.state == {}
    assert cfg.env == {}
    # ``reset --all`` REWRITES the file without the key, so the record reads the
    # absent state (``None``), not the explicit "no arguments" (``[]``).
    assert cfg.run_args is None

  def test_config_reset_requires_key(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_reset

    args = argparse.Namespace(
      agent_id="claude",
      key=None,
      all_keys=False,
      force=False,
    )
    rc = run_reset(args)
    assert rc == 1
    assert "requires a key" in capsys.readouterr().err

  def test_config_missing_agent(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_show

    args = argparse.Namespace(agent_id="nonexistent", effective=False)
    rc = run_show(args)
    assert rc == 1
    assert "not found" in capsys.readouterr().err


# ---------------------------------------------------------------------------
# Sparse write engine (agent set/reset re-plumbed onto the nested-key
# primitives — a set/reset must NOT re-materialize default keys, matching the
# B1 `system set agent.*` route: absolute rule [[settings-must-map-to-keystore-key]]).
# ---------------------------------------------------------------------------


def _write_sparse(data_path: Path, agent: str, doc: dict) -> Path:
  """Write *doc* verbatim as ``agents/<agent>/agent.yaml`` and return path.

  Bypasses the whole-object ``agent_file.save`` so the starting file holds
  ONLY the keys under test (a genuinely sparse file, as B1 leaves them).
  """
  from kanibako.settings.agent_config import agent_config_path
  from kanibako.settings.config_io import dump_doc

  path = agent_config_path(data_path, agent)
  path.parent.mkdir(parents=True, exist_ok=True)
  dump_doc(path, doc)
  return path


class TestSparseWrites:
  def test_set_is_sparse_no_default_keys(self, agent_env):
    """Core sparsity guard: a single ``set`` on a sparse file adds exactly
    ONE key and re-materializes NO defaults (name/run_args/env/secret_path/
    tweakcc). Mutation check: reverting to ``agent_file.save`` makes this
    fail — it always emits those default tables.
    """
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(
      agent_env,
      "claude",
      {"self": {"endpoint": "https://x"}},
    )
    rc = run_set(argparse.Namespace(agent_id="claude", key_value="model=gemma"))
    assert rc == 0

    data = load_doc(path)
    assert data == {"self": {"endpoint": "https://x", "model": "gemma"}}
    # Explicit: none of the whole-object dump's default keys appear.
    assert "env" not in data["self"]
    assert "env_file" not in data
    assert "transform_settings" not in data["self"]
    assert "name" not in data["self"]
    assert "run_args" not in data["self"]

  def test_set_routing_lands_at_nested_paths(self, agent_env):
    """Each key form lands at its correct nested (sections, leaf) path."""
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(agent_env, "claude", {"self": {"endpoint": "x"}})
    for kv in (
      "model=opus",
      "env.FOO=bar",
      "secret_path.TOK=/p/token",
      "label=Custom",
    ):
      assert run_set(argparse.Namespace(agent_id="claude", key_value=kv)) == 0

    data = load_doc(path)
    assert data["self"]["endpoint"] == "x"
    assert data["self"]["model"] == "opus"
    assert data["self"]["label"] == "Custom"
    assert data["self"]["env"] == {"FOO": "bar"}
    # secret_path lands DIRECTLY under self.secret_path (self IS agent.<node>);
    # the whole self table is what agent_file_partial re-roots into the cascade.
    assert data["self"]["secret_path"] == {"TOK": "/p/token"}
    # secret_path.<VAR> must NOT leak into the plain env table.
    assert "TOK" not in data["self"]["env"]

  def test_set_run_args_stored_as_list(self, agent_env):
    """run_args is space-split into a LIST (not a bare string)."""
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(agent_env, "claude", {"self": {"endpoint": "x"}})
    rc = run_set(
      argparse.Namespace(agent_id="claude", key_value="run_args=--a --b"),
    )
    assert rc == 0
    data = load_doc(path)
    assert data["self"]["run_args"] == ["--a", "--b"]

  def test_the_OTHER_write_route_stores_the_same_shape(self, agent_env, tmp_path):
    """``config set agent.<node>.run_args=…`` and ``agent set`` are ONE shape.

    ⚑ MEASURED APART, ON A REAL STORE, 2026-08-29.  ``kanibako system set
    agent.claude.run_args="--c --d"`` wrote ``run_args: --c --d`` — a STRING —
    while ``kanibako agent set claude run_args="--e --f"`` wrote a list; and
    ``agent_file.load`` read a list or nothing, so the first route's value was
    echoed back at rc 0 and then thrown away.  ``agent show`` printed no
    ``run_args`` line at all and the launch received no arguments.

    ⚑ THE ROW IS THE PAIR, not either half: the split moved into
    ``agent_file.write_leaf``, so re-adding it to ONE caller would still pass a
    single-route test.  Reds if either route stops going through the boundary.
    ⚑ Not ``run_args``-by-name: whatever the file's list-valued leaves are.
    """
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.agent_file import _LIST_VALUED_KEYS
    from kanibako.settings.settings_assemble import ReadPurpose, agent_record as load_agent_config
    from kanibako.settings.config_io import load_doc
    from kanibako.settings.config_keys import ConfigLevel
    from kanibako.settings.config_interface import set_config_value

    adir = agents_dir(agent_env)
    for leaf in sorted(_LIST_VALUED_KEYS):
      path = _write_sparse(agent_env, "claude", {"self": {"endpoint": "x"}})

      assert (
        run_set(
          argparse.Namespace(
            agent_id="claude",
            key_value=f"{leaf}=--c --d",
          )
        )
        == 0
      )
      by_verb = load_doc(path)["self"][leaf]

      _write_sparse(agent_env, "claude", {"self": {"endpoint": "x"}})
      msg = set_config_value(
        f"agent.claude.{leaf}",
        "--c --d",
        config_path=tmp_path / "box.yaml",
        command_scope=ConfigLevel.system,
        agents_root=adir,
      )
      assert not msg.startswith("Error:"), msg
      by_config = load_doc(path)["self"][leaf]

      assert by_verb == by_config == ["--c", "--d"], (leaf, by_verb, by_config)
      # ...and the shape the record actually reads is that one.
      assert getattr(
        load_agent_config(path, node="claude", purpose=ReadPurpose.RESOLVE), leaf
      ) == ["--c", "--d"]

  def test_reset_key_prunes_empty_table_leaves_siblings(self, agent_env):
    """reset removes the one entry, prunes the now-empty table, and leaves
    sibling tables/keys untouched."""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(
      agent_env,
      "claude",
      {"self": {"endpoint": "x", "env": {"ONLY": "v"}}},
    )
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key="env.ONLY",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 0
    data = load_doc(path)
    assert "env" not in data["self"]  # pruned (was the only env key)
    assert data["self"] == {"endpoint": "x"}  # sibling intact

  def test_reset_unset_key_is_honest_and_leaves_file(self, agent_env, capsys):
    """Resetting a key not present says ``No override`` and does not rewrite
    the file (so no de-sparsifying side effect)."""
    from kanibako.commands.agent_cmd import run_reset

    path = _write_sparse(agent_env, "claude", {"self": {"endpoint": "x"}})
    before = path.read_text()
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key="model",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 0
    assert "No override for model" in capsys.readouterr().out
    assert path.read_text() == before

  def test_reset_unset_key_now_honest(self, agent_env, capsys):
    """ACCEPTED DELTA: the old reset always reported the key cleared; sparse reset
    honestly reports ``No override for <key>`` when it is not in the file
    (consistent with the F7 honest-reset theme).

    ⚑ The subject was ``name`` until D8b retired it; ``label`` is the declared key
    that replaced it, and an unset one answers the same way.
    """
    from kanibako.commands.agent_cmd import run_reset

    _write_sparse(agent_env, "claude", {"self": {"endpoint": "x"}})
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key="label",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 0
    assert "No override for label" in capsys.readouterr().out

  def test_reset_all_preserves_nothing(self, agent_env, capsys):
    """reset --all drops every override — state/env/secret_path/run_args AND
    transform_settings — preserving NOTHING. transform_settings is NOT a
    reset-all exception (it is a normal override once set).

    ⚑ IT USED TO PRESERVE ``name``, which was the file's non-key identity field; D8b
    retired the field, so the exemption went with it and the root table goes whole.
    """
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(
      agent_env,
      "claude",
      {
        "self": {
          "label": "Custom",
          "endpoint": "x",
          "model": "opus",
          "run_args": ["--a"],
          # secret_path now lives DIRECTLY under self.secret_path.
          "secret_path": {"TOK": "/p"},
          "env": {"FOO": "bar"},
          "transform_settings": {"theme": "dark"},
        },
      },
    )
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key=None,
        all_keys=True,
        force=True,
      )
    )
    assert rc == 0
    # env{FOO} + secret_path{TOK} + transform_settings{theme} + label, endpoint, model,
    # run_args (a list is one value) = 7 leaves. Nothing is preserved.
    assert "Reset 7 override(s)." in capsys.readouterr().out

    # Nothing survives, and the now-empty root table is pruned with it.
    assert load_doc(path) == {}

  @pytest.mark.parametrize(
    "doc, said, left",
    [
      # A stray beside ``self:`` refuses ``agent show`` and the launch; the reset clears
      # the overrides around it and leaves the stray, which is not one.
      (
        {"self": {"model": "opus", "env": {"A": "1", "B": "2"}}, "model": "x"},
        "Reset 3 override(s).",
        {"model": "x"},
      ),
      # An undeclared leaf under ``self:`` refuses the launch; the reset clears it and
      # names it apart from the overrides, as every other noun's ``reset --all`` does.
      (
        {"self": {"model": "opus", "zippity": 1}},
        "Reset 1 override(s); also removed 1 undeclared entry.",
        {},
      ),
    ],
  )
  def test_reset_all_is_the_repair_door(self, agent_env, capsys, doc, said, left):
    """``agent reset <node> --all --force`` refuses nothing: it is how a file the
    other readers refuse gets fixed. (Mutation: read through ``_contribution`` in
    ``clear_overrides`` → the stray case raises → RED.)"""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(agent_env, "claude", doc)
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key=None,
        all_keys=True,
        force=True,
      )
    )
    assert rc == 0
    assert capsys.readouterr().out == said + "\n"
    assert load_doc(path) == left

  @pytest.mark.parametrize("verb", ("run_info", "run_show", "run_list"))
  def test_the_show_verbs_refuse_a_stray_beside_self(self, agent_env, verb):
    """The launch's verdict, not a silent listing (``agent_file._contribution``)."""
    from kanibako.commands import agent_cmd
    from kanibako.settings.settings_resolve import SettingsError

    path = _write_sparse(
      agent_env,
      "claude",
      {"self": {"model": "opus"}, "model": "x"},
    )
    args = argparse.Namespace(agent_id="claude", effective=False, quiet=False)
    with pytest.raises(SettingsError) as exc:
      getattr(agent_cmd, verb)(args)
    assert f"`model` at the top level of {path}" in str(exc.value)
    # The refusal names the agent whose file it read, not a placeholder.
    assert "`agent.claude`" in str(exc.value)
    assert "<agent>" not in str(exc.value)

  @pytest.mark.parametrize(
    "doc, expected",
    [
      # Q103: one setting under both ``self:`` and ``agent: <own node>:``.
      (
        {"self": {"model": "opus"}, "agent": {"claude": {"model": "sonnet"}}},
        "`self.model` and `agent.claude.model`",
      ),
      # Q92: the ``agent:`` table holds node tables, never a value.
      ({"self": {"model": "opus"}, "agent": 5}, "`agent: 5` at the top level of"),
      # D1: the own node as a value beside ``self:``.
      ({"self": {"model": "opus"}, "agent": {"claude": 5}}, "writes agent 'claude' a second time"),
      # The table's keys are judged as ``self:``'s are, each under its own node.
      (
        {"self": {"model": "opus"}, "agent": {"claude": {"bogus": 1}}},
        "carries 'agent.claude.bogus'",
      ),
      (
        {"self": {"model": "opus"}, "agent": {"goose": {"bogus": 1}}},
        "carries 'agent.goose.bogus'",
      ),
      # A category key holding a value is a namespace, not a key — as the launch says.
      ({"self": {"model": "opus"}, "agent": {"claude": {"env": 5}}}, "carries 'agent.claude.env'"),
    ],
  )
  @pytest.mark.parametrize("verb", ("run_list", "run_get", "run_show", "run_info"))
  def test_the_agent_verbs_refuse_what_the_launch_refuses(
    self,
    agent_env,
    verb,
    doc,
    expected,
  ):
    """ONE verdict per file (``agent_file._contribution``): the verbs reading the record
    refuse the file the launch refuses, instead of answering rc 0 off ``self:`` alone.
    (Mutation: drop either refusal from ``_contribution`` → ``list`` / ``get`` → RED.)"""
    from kanibako.commands import agent_cmd
    from kanibako.settings.settings_resolve import SettingsError

    path = _write_sparse(agent_env, "claude", doc)
    args = argparse.Namespace(
      agent_id="claude",
      effective=False,
      quiet=False,
      key="model",
    )
    with pytest.raises(SettingsError) as exc:
      getattr(agent_cmd, verb)(args)
    assert expected in str(exc.value)
    assert str(path) in str(exc.value)

  @pytest.mark.parametrize("verb", ("run_list", "run_get", "run_show", "run_info"))
  def test_the_agent_verbs_concede_what_the_launch_concedes(self, agent_env, capsys, verb):
    """An agent with no readable vocabulary is conceded (keyspec §0
    "The leaf VOCABULARY is partitioned by TIER") by the launch's §0 audit, so the
    verbs concede it too — one verdict, in both directions."""
    from kanibako.commands import agent_cmd

    _write_sparse(
      agent_env,
      "claude",
      {
        "self": {"model": "opus"},
        "agent": {"nosuchharness": {"x": 1}},
      },
    )
    args = argparse.Namespace(
      agent_id="claude",
      effective=False,
      quiet=False,
      key="model",
    )
    assert getattr(agent_cmd, verb)(args) in (0, None)

  def test_the_agent_verbs_show_the_own_node_spelling(self, agent_env, capsys):
    """``agent: {claude: {model: b}}`` in claude's file is what the launch uses, so every
    display verb shows it — they printed ``-`` / ``(not set)`` while the box got ``b``."""
    from kanibako.commands import agent_cmd

    _write_sparse(
      agent_env,
      "claude",
      {
        "agent": {
          "claude": {
            "model": "b",
            "env": {"FOO": "bar"},
            "masks": {"/m": True},
          }
        }
      },
    )
    capsys.readouterr()
    agent_cmd.run_list(argparse.Namespace(quiet=False))
    assert re.search(r"^claude\s+b$", capsys.readouterr().out, re.M)
    for key, shown in (("model", "b"), ("env.FOO", "bar"), ("masks", "{'/m': True}")):
      assert agent_cmd.run_get(argparse.Namespace(agent_id="claude", key=key)) == 0
      assert capsys.readouterr().out.strip() == shown, key
    agent_cmd.run_show(argparse.Namespace(agent_id="claude", effective=False))
    out = capsys.readouterr().out
    assert "model = b" in out and "env.FOO = bar" in out

  def test_set_and_reset_address_the_own_node_spelling(self, agent_env, capsys):
    """A value spelled ``agent: <own node>:`` is set and reset IN PLACE: written under
    ``self:`` instead, the file would carry one setting twice and every reader refuse it."""
    from kanibako.commands.agent_cmd import run_get, run_reset, run_set
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(agent_env, "claude", {"agent": {"claude": {"model": "b"}}})
    assert run_set(argparse.Namespace(agent_id="claude", key_value="model=c")) == 0
    assert load_doc(path) == {"agent": {"claude": {"model": "c"}}}
    capsys.readouterr()
    assert run_get(argparse.Namespace(agent_id="claude", key="model")) == 0
    assert capsys.readouterr().out.strip() == "c"
    assert (
      run_reset(
        argparse.Namespace(
          agent_id="claude",
          key="model",
          all_keys=False,
          force=False,
        )
      )
      == 0
    )
    assert load_doc(path) == {}

  def test_reset_all_clears_a_both_spellings_file(self, agent_env, capsys):
    """The repair door stays open for the new refusals too (``clear_overrides``)."""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(
      agent_env,
      "claude",
      {
        "self": {"model": "opus"},
        "agent": {"claude": {"model": "sonnet"}},
      },
    )
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key=None,
        all_keys=True,
        force=True,
      )
    )
    assert rc == 0
    # Both spellings name ONE key, so one row; the shadowed copy is an unlisted removal.
    assert capsys.readouterr().out == ("Reset 1 override(s); also removed 1 unlisted entry.\n")
    assert load_doc(path) == {}

  @pytest.mark.parametrize(
    ("folder", "why"),
    (
      ("claude.bak", "invalid agent name 'claude.bak'"),
      ("bad name", "invalid agent name 'bad name'"),
      # The agent file's alias names no agent: ``system set agent.self.<key>`` made this
      # folder in 1.8.0-rc2.
      ("self", "'self' is not an agent"),
    ),
  )
  def test_list_refuses_a_store_folder_that_names_no_agent(self, agent_env, folder, why):
    """A folder under ``agents/`` whose name is not a legal agent name stops the listing,
    naming the folder's PATH and the cure — not the bare ref-grammar refusal, which names
    neither. (Mutation: drop ``_store_node``'s re-raise → the path is missing → RED.) The
    alias folder is refused by ``settings_assemble.agent_record``, which every reader shares.
    Both refusals are built by ``settings_assemble.agent_store_refusal``, so both are a
    ``SettingsError``."""
    from kanibako.commands import agent_cmd
    from kanibako.errors import KanibakoError

    good = _write_sparse(agent_env, "claude", {"self": {"model": "opus"}})
    bad = good.parent.parent / folder
    bad.mkdir()
    (bad / good.name).write_text("self: {}\n")
    with pytest.raises(KanibakoError) as exc:
      agent_cmd.run_list(argparse.Namespace(quiet=False))
    message = str(exc.value)
    assert f"{bad} is not an agent store" in message
    assert why in message
    assert "rename the folder" in message

  @pytest.mark.parametrize(
    "verb, key_value",
    [
      ("run_info", None),
      ("run_show", None),
      ("run_list", None),
      ("run_get", "model"),
    ],
  )
  def test_the_show_verbs_refuse_an_undeclared_leaf(self, agent_env, verb, key_value):
    """Every reader gets the verdict the launch gets (Q101 option 1): an undeclared leaf
    under ``self:`` is refused by name, never listed. (Mutation: drop the
    ``_refuse_undeclared_state`` call from ``settings_assemble.agent_record`` → ``zippity = 1`` is shown
    at rc 0 → RED.)"""
    from kanibako.commands import agent_cmd
    from kanibako.settings.settings_resolve import SettingsError

    path = _write_sparse(
      agent_env,
      "claude",
      {"self": {"model": "opus", "zippity": 1}},
    )
    args = argparse.Namespace(
      agent_id="claude",
      effective=False,
      quiet=False,
      key=key_value,
    )
    with pytest.raises(SettingsError) as exc:
      getattr(agent_cmd, verb)(args)
    message = str(exc.value)
    assert "'claude' carries 'zippity'" in message
    assert str(path) in message
    assert "kanibako agent reset claude --all" in message

  @pytest.mark.parametrize("verb", ["run_info", "run_show"])
  def test_the_show_verbs_refuse_the_alias_folder(self, agent_env, verb):
    """``agent info self`` / ``show self`` refuse a leftover ``agents/self/`` (review R2):
    ``self`` is the file's alias, never an agent. (``get self`` already refuses at its key
    check.) (Mutation: drop the alias check from ``settings_assemble.agent_record`` → the folder is shown
    at rc 0 → RED.)"""
    from kanibako.commands import agent_cmd
    from kanibako.settings.settings_resolve import SettingsError

    # An EMPTY table: any setting in it would refuse on its own, as ``agent.self.<key>``.
    path = _write_sparse(agent_env, "self", {"self": {}})
    args = argparse.Namespace(
      agent_id="self",
      effective=False,
      quiet=False,
      key=None,
    )
    with pytest.raises(SettingsError) as exc:
      getattr(agent_cmd, verb)(args)
    assert f"{path.parent} is not an agent store" in str(exc.value)
    assert "'self' is not an agent" in str(exc.value)

  def test_reset_all_still_clears_the_alias_folder(self, agent_env, capsys):
    """The repair door stays open: ``agent reset self --all`` never reads through ``load``."""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(agent_env, "self", {"self": {"model": "opus"}})
    rc = run_reset(
      argparse.Namespace(
        agent_id="self",
        key=None,
        all_keys=True,
        force=True,
      )
    )
    assert rc == 0
    assert load_doc(path) == {}

  def test_reset_all_counts_the_contained_tables_as_rows(self, agent_env, capsys):
    """The agent file's ``box:`` and ``workset:`` tables are overrides at this noun, box
    scalars included: the file is the noun's own, not a Layer-1 ``.cfg``. (Mutation:
    drop ``ConfigLevel.agent`` from ``_keeps_settings_apart`` → ``box.shell`` is not a
    row → "also removed 1 unlisted entry" → RED.)"""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_io import load_doc

    path = _write_sparse(
      agent_env,
      "claude",
      {
        "self": {"model": "opus"},
        "box": {"shell": "/bin/zsh"},
        "workset": {"logs": "/tmp/l"},
      },
    )
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key=None,
        all_keys=True,
        force=True,
      )
    )
    assert rc == 0
    assert capsys.readouterr().out == "Reset 3 override(s).\n"
    assert load_doc(path) == {}

  def test_reset_all_confirm_gates_destructive_write(self, agent_env, capsys):
    """Without --force, a declined confirm aborts and leaves the file
    untouched (the confirm prompt gates the destructive clear)."""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.errors import UserCanceled

    path = _write_sparse(
      agent_env,
      "claude",
      {"self": {"endpoint": "x", "model": "o"}},
    )
    before = path.read_text()
    with patch(
      "kanibako.settings.config_interface.confirm_prompt",
      side_effect=UserCanceled(),
    ):
      rc = run_reset(
        argparse.Namespace(
          agent_id="claude",
          key=None,
          all_keys=True,
          force=False,
        )
      )
    assert rc == 0
    assert "Aborted" in capsys.readouterr().out
    assert path.read_text() == before


# ---------------------------------------------------------------------------
# A missing store says WHY: the node gate's refusal before "not found"
# ---------------------------------------------------------------------------


_EVERY_AGENT_VERB = [
  ("run_set", {"key_value": "label=x"}),
  ("run_get", {"key": "label"}),
  ("run_show", {"effective": False}),
  ("run_info", {}),
  ("run_reset", {"key": "label", "all_keys": False, "force": True}),
  ("run_reset", {"key": None, "all_keys": True, "force": True}),
]


class TestAMissingStoreSaysWhy:
  """Board conformance S1: ``agent set default label=x`` said "agent 'default' not found".

  (Mutation: make ``_missing_store_error`` skip ``check_agent_node`` → every verb prints
  "not found" for ``default`` and ``self`` → RED.)
  """

  # The cure each verb owes the reserved tier: the engine's WRITE cure where a key is set or
  # reset, a READ cure for ``get``, and the tier's file where the verb names no key.
  # ⚑ THE ``run_reset`` ROW NAMES THE VERB: a reset told to "set the any-agent default"
  # sends a user who asked to remove a value to write one.
  _RESERVED_CURES = [
    "set the any-agent default with the bare key (e.g. 'label') instead.",
    "read the any-agent default instead with:\n  kanibako system get agent.default.label\n",
    "'agent: default:' table of the system settings file",
    "'agent: default:' table of the system settings file",
    "reset the any-agent default with the bare key (e.g. 'label') instead.",
    "'agent: default:' table of the system settings file",
  ]

  @pytest.mark.parametrize(
    "verb,extra,cure",
    [(v, e, c) for (v, e), c in zip(_EVERY_AGENT_VERB, _RESERVED_CURES)],
  )
  def test_default_is_the_reserved_tier(self, agent_env, capsys, verb, extra, cure):
    from kanibako.commands import agent_cmd

    rc = getattr(agent_cmd, verb)(argparse.Namespace(agent_id="default", **extra))
    err = capsys.readouterr().err
    assert rc == 1
    assert "'default' is the reserved any-agent tier" in err, err
    assert cure in err, err
    assert "not found" not in err, err

  @pytest.mark.parametrize("tail", ["env.FOO", "secret_path.TOK"])
  @pytest.mark.parametrize(
    "verb,extra",
    [
      ("run_set", lambda t: {"key_value": f"{t}=/x"}),
      ("run_get", lambda t: {"key": t}),
      ("run_reset", lambda t: {"key": t, "all_keys": False, "force": True}),
    ],
  )
  def test_a_tier_category_entry_is_sent_to_its_system_key(
    self,
    agent_env,
    capsys,
    verb,
    extra,
    tail,
  ):
    """``env.<VAR>``/``secret_path.<VAR>`` are CLI-settable at the tier as
    ``agent.default.<tail>``, so no verb may say they have no CLI route.
    (Mutation: drop the ``agent_default_tier_category`` branch from
    ``_reserved_tier_refusal_for`` → the set/reset rows print the file cure → RED.)"""
    from kanibako.commands import agent_cmd

    rc = getattr(agent_cmd, verb)(
      argparse.Namespace(agent_id="default", **extra(tail)),
    )
    err = capsys.readouterr().err
    assert rc == 1
    assert f":\n  kanibako system get agent.default.{tail}\n" in err, err
    assert "no bare CLI spelling" not in err, err
    assert "'agent: default:' table" not in err, err

  @pytest.mark.parametrize(
    "verb,extra,closed",
    [
      ("run_set", {"key_value": "label=x"}, False),
      ("run_reset", {"key": "label", "all_keys": False, "force": True}, False),
      ("run_set", {"key_value": "bogus=1"}, True),
      ("run_get", {"key": "bogus"}, True),
      ("run_reset", {"key": "bogus", "all_keys": False, "force": True}, True),
    ],
  )
  def test_a_leftover_default_folder_gets_the_same_refusal(
    self,
    agent_env,
    capsys,
    verb,
    extra,
    closed,
  ):
    """ONE carrier of the reserved-tier refusal: with no ``agents/default/`` this verb
    answers; with a leftover one the engine does — and they must say the same thing.
    An undeclared key is refused by the closed keyspace either way, never cured.
    (Mutations: give ``_reserved_tier_refusal_for`` a fixed file-table cure → RED; drop
    its key-gate calls → the ``bogus`` rows RED.)"""
    from kanibako.commands import agent_cmd

    assert (
      getattr(agent_cmd, verb)(
        argparse.Namespace(agent_id="default", **extra),
      )
      == 1
    )
    missing = capsys.readouterr().err
    _write_sparse(agent_env, "default", {"self": {}})
    assert (
      getattr(agent_cmd, verb)(
        argparse.Namespace(agent_id="default", **extra),
      )
      == 1
    )
    leftover = capsys.readouterr().err
    assert missing.strip() == leftover.strip(), (missing, leftover)
    assert ("the keyspace is CLOSED" in missing) is closed, missing

  @pytest.mark.parametrize("verb,extra", _EVERY_AGENT_VERB)
  def test_self_is_the_file_alias(self, agent_env, capsys, verb, extra):
    from kanibako.commands import agent_cmd

    rc = getattr(agent_cmd, verb)(argparse.Namespace(agent_id="self", **extra))
    err = capsys.readouterr().err
    assert rc == 1
    assert "'self' is not an agent" in err, err
    assert "not found" not in err, err

  @pytest.mark.parametrize("verb,extra", _EVERY_AGENT_VERB)
  def test_an_absent_agent_is_still_not_found(self, agent_env, capsys, verb, extra):
    from kanibako.commands import agent_cmd

    rc = getattr(agent_cmd, verb)(argparse.Namespace(agent_id="nosuch", **extra))
    err = capsys.readouterr().err
    assert rc == 1
    assert "Error: agent 'nosuch' not found (" in err, err


# ---------------------------------------------------------------------------
# agent reauth
# ---------------------------------------------------------------------------


class TestRunReauth:
  # W1: reauth resolves the agent via the unified config.resolve_agent cascade
  # before resolve_target.  We patch resolve_agent to a fixed name so these
  # tests don't depend on the host's installed-agent set, and patch
  # resolve_target for the resulting target object.

  def test_reauth_no_binary(self, config_file, tmp_home, capsys):
    """Reauth errors if no agent binary is found."""
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node="claude", source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
    ):
      target = MagicMock()
      target.has_binary = False
      mock_target.return_value = target
      rc = run_reauth(args)
    assert rc == 1
    assert "No agent target" in capsys.readouterr().err

  def test_reauth_resolution_error_propagates(self, config_file, tmp_home):
    """When the cascade resolves nothing, the typed AgentResolutionError
    propagates to the top-level cli.py handler — reauth does NOT swallow it
    into a rc-1 with an ad-hoc message."""
    from kanibako.commands.agent_cmd import run_reauth
    from kanibako.errors import AgentUnsetError

    args = argparse.Namespace(project=None)
    error = AgentUnsetError("run setup")
    with patch(
      "kanibako.settings.config.resolve_agent_identity",
      side_effect=error,
    ) as resolver:
      with pytest.raises(AgentUnsetError) as raised:
        run_reauth(args)
    assert raised.value is error
    resolver.assert_called_once()

  def test_reauth_descriptorless_skips_refresh(self, config_file, tmp_home, capsys):
    """A descriptor-less target (only the built-in shell) syncs no credentials.

    The gate mirrors start.py: only a descriptor-bearing target refreshes,
    through credsync (covered separately below)."""
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node="claude", source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      patch("kanibako.targets.credsync.refresh_box_credentials") as mock_refresh,
      # The box's SHARING decision is resolved through the launch capability
      # chain (auth 3-tier redesign), which needs a real ``proj.mode``; stub
      # it to a SHARING AuthSource so the ``auth_src.creds_shared`` branch under
      # test is reached unchanged.
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_SHARED_AUTH, None, None, {}),
      ),
    ):
      target = MagicMock()
      target.has_binary = True
      target.check_auth.return_value = True
      target.checks_box_login = False
      target.display_name = "Claude Code"
      target.descriptor = None
      mock_target.return_value = target

      with patch("kanibako.settings.paths.resolve_box_target") as mock_proj:
        proj = MagicMock()
        mock_proj.return_value = proj

        rc = run_reauth(args)

    assert rc == 0
    mock_refresh.assert_not_called()
    assert not [c for c in target.method_calls if c[0].endswith("_credentials")]

  def test_reauth_calls_resolver_with_conformant_kwargs(self, config_file, tmp_home, capsys):
    """The reauth path must invoke ``_resolve_box_launch_decisions`` with the
    POST-P6c signature (no ``project_toml`` / ``workset_path`` kwargs — the
    resolver derives those from ``proj`` internally).

    The patch is ``autospec=True``, so the mock enforces the real signature:
    reintroducing the removed kwargs makes this call raise ``TypeError`` inside
    ``run_reauth`` (rc != 0 / propagated) → RED. The explicit ``call_args``
    assertion pins the exact conformant keyword set as a second guard.
    """
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node="claude", source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_SHARED_AUTH, None, None, {}),
      ) as mock_resolve,
    ):
      target = MagicMock()
      target.has_binary = True
      target.check_auth.return_value = True
      target.checks_box_login = False
      target.display_name = "Claude Code"
      target.descriptor = None
      mock_target.return_value = target

      with patch("kanibako.settings.paths.resolve_box_target") as mock_proj:
        proj = MagicMock()
        mock_proj.return_value = proj

        rc = run_reauth(args)

    # rc == 0 only if the autospec'd resolver accepted the call (signature
    # conformant); a stray project_toml/workset_path would have raised.
    assert rc == 0
    mock_resolve.assert_called_once()
    passed = set(mock_resolve.call_args.kwargs)
    assert passed == {
      "std",
      "proj",
      "target",
      "agent_name",
      "agent_identity",
      "system_settings_path",
      "agent_cfg_path",
      # ⚑ P7: REQUIRED, not optional. reauth resolves the SAME per-agent
      # credential dir the launch delivers from
      # (``{workset.auth.path}/{system.agent}``); omitting the level collapses
      # it to the workset auth ROOT, so reauth would refresh a different
      # directory than the box reads. The resolver takes it as a REQUIRED
      # keyword precisely so this cannot be dropped silently again.
      "selection_level",
      # The persona store's LIVE tier. reauth computes ``suppress_oauth``
      # from the endpoint this resolver returns, so the tier that carries
      # a persona's endpoint has to reach it here too — otherwise a reauth
      # on a custom-endpoint box could sync the host Anthropic token into a
      # box pointed at a third-party endpoint. ``None`` for a bare agent
      # (this test's ``claude``), so the value changes nothing here; what
      # is pinned is that the kwarg is PASSED.
      "persona_values",
    }
    assert mock_resolve.call_args.kwargs["agent_identity"].node == "claude"
    assert mock_resolve.call_args.kwargs["persona_values"] is None
    # …and it carries the RESOLVED selection, not a placeholder.
    assert mock_resolve.call_args.kwargs["selection_level"] == {
      "system.agent": "claude",
    }
    # The two params P6c removed must NOT be passed.
    assert "project_toml" not in passed
    assert "workset_path" not in passed

  def test_reauth_refreshes_credentials_descriptor(self, config_file, tmp_home, capsys):
    """Descriptor-bearing target: refresh routes through the credsync engine.

    It mirrors the start.py site: descriptor present ->
    ``credsync.refresh_box_credentials`` (the 3-tier orchestrator) with the
    resolved ``AuthSource``."""
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node="claude", source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      patch("kanibako.targets.credsync.refresh_box_credentials") as mock_refresh,
      # SHARING box resolved via the launch chain (auth 3-tier redesign);
      # stub a SHARING AuthSource so the credsync refresh branch is reached.
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_SHARED_AUTH, None, None, {}),
      ),
    ):
      target = MagicMock()
      target.has_binary = True
      target.check_auth.return_value = True
      target.checks_box_login = False
      target.display_name = "Claude Code"
      desc = MagicMock()
      target.descriptor = desc
      mock_target.return_value = target

      with patch("kanibako.settings.paths.resolve_box_target") as mock_proj:
        proj = MagicMock()
        mock_proj.return_value = proj

        rc = run_reauth(args)

    assert rc == 0
    mock_refresh.assert_called_once_with(
      desc,
      target,
      auth=_SHARED_AUTH,
      host_home=Path.home(),
      project_home=proj.shell_path,
      suppress_oauth=False,
    )

  def test_reauth_suppresses_oauth_when_endpoint_set(self, config_file, tmp_home, capsys):
    """Block B (LEAK-PATH fix): reauth on a CUSTOM-endpoint box must SUPPRESS
    the OAuth cred sync — else it would push the Anthropic token into a box
    pointed at a third-party endpoint. The resolved endpoint (non-None) →
    ``suppress_oauth=True`` on the credsync refresh.

    Mutation check: the sibling test above (endpoint None) asserts
    ``suppress_oauth=False`` on the SAME call, so this True is non-vacuous.
    """
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node="claude", source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      patch("kanibako.targets.credsync.refresh_box_credentials") as mock_refresh,
      # SHARING box, but with a resolved persona endpoint → the fork fires.
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_SHARED_AUTH, "http://localhost:8080", None, {}),
      ),
    ):
      target = MagicMock()
      target.has_binary = True
      target.check_auth.return_value = True
      target.checks_box_login = False
      target.display_name = "Claude Code"
      desc = MagicMock()
      target.descriptor = desc
      mock_target.return_value = target

      with patch("kanibako.settings.paths.resolve_box_target") as mock_proj:
        proj = MagicMock()
        mock_proj.return_value = proj

        rc = run_reauth(args)

    assert rc == 0
    mock_refresh.assert_called_once_with(
      desc,
      target,
      auth=_SHARED_AUTH,
      host_home=Path.home(),
      project_home=proj.shell_path,
      suppress_oauth=True,
    )

  @pytest.mark.parametrize(
    "kind, persona_endpoint, override, expected_endpoint, expect_sync",
    [
      ("registered", "https://third-party.invalid", (), "https://third-party.invalid", False),
      (
        "registered",
        "https://third-party.invalid",
        ("https://user.invalid",),
        "https://user.invalid",
        False,
      ),
      ("registered", "https://third-party.invalid", (None,), None, True),
      ("native", None, (), None, True),
      ("legacy", "https://legacy.invalid", (), "https://legacy.invalid", False),
      ("legacy", "https://legacy.invalid", (None,), None, True),
    ],
  )
  def test_reauth_resolves_live_endpoint_before_credential_filtering(
    self, tmp_path, kind, persona_endpoint, override, expected_endpoint, expect_sync
  ):
    from types import SimpleNamespace

    from kanibako.agent_ref import AgentIdentity
    from kanibako.commands import agent_cmd, start
    from kanibako.persona_store import PersonaBundle, RegisteredPersona, project_registered_persona
    from kanibako.plugins.claude import ClaudeTarget
    from kanibako.settings import config_io, settings_launch
    from kanibako.settings.agent_select import AgentSelection
    from kanibako.settings.settings_resolve import ResolveCtx
    from kanibako.targets import credsync
    from kanibako.targets.base import Cadence

    node = {"registered": "trailguide", "native": "claude", "legacy": "guide℘claude"}[kind]
    identity = AgentIdentity(
      node=node,
      registered_name="TrailGuide" if kind == "registered" else None,
      persona="Guide" if kind != "native" else None,
      harness="claude",
      target_name="claude",
      entry_path=tmp_path / "pg-entry" if kind == "registered" else None,
    )
    registered = (
      RegisteredPersona(
        identity,
        tmp_path / "captured-store",
        {"env": {"ANTHROPIC_BASE_URL": persona_endpoint} if persona_endpoint else {}},
        "ANTHROPIC_AUTH_TOKEN",
        False,
      )
      if kind == "registered"
      else None
    )
    selection = AgentSelection(identity, "explicit", registered_persona=registered)
    std = SimpleNamespace(settings=None, agents=tmp_path / "agents")
    proj = SimpleNamespace(mode=BoxMode.standalone, shell_path=tmp_path / "box-home")
    if override:
      config_io.dump_doc(
        agent_settings_path(std.agents, node), {"self": {"endpoint": override[0]}}
      )
    inputs = settings_launch.LaunchInputs(
      subject=settings_launch.ResolveSubject.BOX,
      ctx=ResolveCtx(node, None, str(tmp_path / "host"), {}),
      system_path=None,
      system_floor={},
      meta_runtime={},
      meta_identity={},
      workset_anchor={},
      auth_chain={
        "meta.box.agent.auth.share_support": True,
        "system.auth.share_allowed": True,
        "box.auth.global_enabled": True,
      },
      cascade_box_path=None,
      cascade_workset_path=None,
      prefs=(),
      agent_identity=identity,
    )
    target = ClaudeTarget()
    decisions = []
    resolve_decisions = start._resolve_box_launch_decisions

    def record_decisions(**kwargs):
      result = resolve_decisions(**kwargs)
      decisions.append(result)
      return result

    with (
      patch.object(agent_cmd, "_config_file", return_value=None),
      patch("kanibako.settings.config.load_config", return_value=object()),
      patch("kanibako.settings.paths.load_std_paths", return_value=std),
      patch("kanibako.settings.paths.resolve_box_target", return_value=proj),
      patch("kanibako.settings.agent_select.select_agent", return_value=selection) as select,
      patch("kanibako.targets.resolve_target", return_value=target),
      patch.object(settings_launch, "resolve_inputs", return_value=inputs),
      patch.object(start, "_resolve_box_launch_decisions", side_effect=record_decisions),
      patch.object(target, "check_auth", return_value=True),
      patch(
        "kanibako.persona_store.project_registered_persona", wraps=project_registered_persona
      ) as project,
      patch(
        "kanibako.persona_store.read_persona_bundle",
        return_value=PersonaBundle(endpoint=persona_endpoint),
      ) as legacy,
      patch.object(config_io, "load_persona_agent", side_effect=AssertionError("PG reread")),
      patch.object(
        config_io, "persona_store_agents", side_effect=AssertionError("PG rediscovery")
      ),
      patch.object(
        config_io, "fetch_persona_secret", side_effect=AssertionError("credential fetch")
      ),
      patch.object(credsync, "_create_workset_source_dirs"),
      patch.object(credsync, "_sync_workset_dir_from_global"),
      patch.object(credsync, "_box_from_source") as deliver,
    ):
      assert (
        agent_cmd.run_reauth(argparse.Namespace(agent="TrailGuide", project=None, box=None)) == 0
      )

    select.assert_called_once()
    assert len(decisions) == 1
    assert decisions[0][1] == expected_endpoint
    assert project.call_count == (1 if kind == "registered" else 0)
    assert legacy.call_count == (1 if kind == "legacy" else 0)
    if registered is not None:
      assert project.call_args.args == (registered, target)
    deliver.assert_called_once()
    delivered_descriptor = deliver.call_args.args[1]
    retained = [
      spec.host_rel for spec in delivered_descriptor.cred_files if spec.cadence is Cadence.SYNC
    ]
    assert retained == ([".claude/.credentials.json"] if expect_sync else [])
    assert not proj.shell_path.exists()

  def _run_private(self, tmp_path: Path, plant):
    """reauth on a PRIVATE box whose credential file *plant* sets up; rc, target."""
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    home = tmp_path / "box-home"
    creds = home / ".claude" / ".credentials.json"
    creds.parent.mkdir(parents=True)
    plant(creds, tmp_path)
    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node="claude", source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      # Distinct auth = PRIVATE box (tier ``box``, ``.creds_shared`` False); stub a
      # private AuthSource so the distinct-auth branch is taken.
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_PRIVATE_AUTH, None, None, {}),
      ),
      patch("kanibako.settings.paths.resolve_box_target") as mock_proj,
    ):
      target = MagicMock()
      target.has_binary = True
      target.display_name = "Claude Code"
      target.credential_check_path.return_value = creds
      mock_target.return_value = target
      mock_proj.return_value = MagicMock(shell_path=home)
      rc = run_reauth(args)
    return rc, target

  def test_reauth_skips_refresh_for_distinct(self, config_file, tmp_home, tmp_path):
    """Distinct auth does not trigger credential refresh."""
    rc, target = self._run_private(tmp_path, lambda creds, _: creds.write_text("{}"))
    assert rc == 0
    # The distinct-auth branch returns before the auth check that gates refresh.
    target.check_auth.assert_not_called()

  def test_reauth_private_box_credentials_are_read_through_the_seam(
    self,
    config_file,
    tmp_home,
    tmp_path,
    capsys,
  ):
    """A planted symlink at the private box's credential file is no credential."""

    def plant(creds, tmp):
      real = tmp / "elsewhere.json"
      real.write_text("{}")
      creds.symlink_to(real)

    rc, target = self._run_private(tmp_path, plant)
    assert rc == 1
    assert "no credentials found" in capsys.readouterr().err
    target.check_auth.assert_not_called()

  def test_reauth_runs_inbox_setup_when_auth_fails_and_setup_declared(
    self,
    config_file,
    tmp_home,
    capsys,
  ):
    """FIX 2: check_auth fails + target declares setup_entrypoint -> reauth
    delegates to _run_container(setup_only=True) (the in-box setup path)
    instead of just printing 'authentication failed'."""
    from kanibako.commands.agent_cmd import run_reauth

    from tests.support.agent_selection import agent_selection

    args = argparse.Namespace(project=None)
    with (
      patch(
        "kanibako.settings.config.resolve_agent_identity",
        return_value=agent_selection(node="codex", source="settings").identity,
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      patch(
        "kanibako.commands.start._run_container",
        return_value=0,
      ) as m_run,
      # SHARING box via the launch chain (auth 3-tier redesign); stub a
      # SHARING AuthSource so the shared-auth-fail path is reached.
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_SHARED_AUTH, None, None, {}),
      ),
    ):
      target = MagicMock()
      target.has_binary = True
      target.check_auth.return_value = False
      target.checks_box_login = False
      target.setup_entrypoint = "codex"
      target.display_name = "Codex"
      mock_target.return_value = target

      with patch("kanibako.settings.paths.resolve_box_target") as mock_proj:
        # ⚑ The real ``select_agent`` builds a cure ref from these three, so a
        # bare MagicMock (whose ``name`` is a MagicMock) cannot stand in.
        proj = MagicMock()
        proj.name = "reauth-box"
        proj.mode = BoxMode.primary
        proj.group = None
        mock_proj.return_value = proj

        rc = run_reauth(args)

    assert rc == 0
    m_run.assert_called_once()
    assert m_run.call_args.kwargs.get("setup_only") is True
    target.check_auth.assert_called_once_with()

  def _run_setup_target(self, *, checks_box: bool, host_ok: bool):
    """reauth on a SHARING box of a setup target; (rc, target, run mock, refresh mock)."""
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    name = "goose" if checks_box else "codex"
    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node=name, source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      patch("kanibako.commands.start._run_container", return_value=0) as m_run,
      patch("kanibako.targets.credsync.refresh_box_credentials") as m_refresh,
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_SHARED_AUTH, None, None, {}),
      ),
      patch("kanibako.settings.paths.resolve_box_target") as mock_proj,
    ):
      target = MagicMock()
      target.has_binary = True
      target.check_auth.return_value = host_ok
      target.checks_box_login = checks_box
      target.setup_entrypoint = name
      target.display_name = name.capitalize()
      mock_target.return_value = target
      mock_proj.return_value = MagicMock()
      rc = run_reauth(args)
    return rc, target, m_run, m_refresh

  def test_reauth_of_a_box_checking_target_skips_the_host_check(
    self,
    config_file,
    tmp_home,
    capsys,
  ):
    """goose: no host check, even one that would pass; the setup-only launch
    syncs the box from its store, then runs the gate (§ 5, 189-AR (c))."""
    rc, target, m_run, m_refresh = self._run_setup_target(checks_box=True, host_ok=True)
    assert rc == 0
    target.check_auth.assert_not_called()
    m_refresh.assert_not_called()
    m_run.assert_called_once()
    assert m_run.call_args.kwargs.get("setup_only") is True
    assert "authenticated" not in capsys.readouterr().err

  def test_reauth_of_a_host_checking_setup_target_is_unchanged(
    self,
    config_file,
    tmp_home,
    capsys,
  ):
    """codex keeps the host check: a pass refreshes and says so, with no launch."""
    rc, target, m_run, m_refresh = self._run_setup_target(checks_box=False, host_ok=True)
    assert rc == 0
    target.check_auth.assert_called_once_with()
    m_refresh.assert_called_once()
    m_run.assert_not_called()
    assert "Codex: authenticated." in capsys.readouterr().err

  def test_reauth_no_setup_when_auth_fails_and_no_setup_cmd(
    self,
    config_file,
    tmp_home,
    capsys,
  ):
    """check_auth fails + no setup command (claude) -> standard failure, rc 1."""
    from kanibako.commands.agent_cmd import run_reauth

    args = argparse.Namespace(project=None)
    from tests.support.agent_selection import agent_selection

    with (
      patch(
        "kanibako.settings.agent_select.select_agent",
        return_value=agent_selection(node="claude", source="settings"),
      ),
      patch("kanibako.targets.resolve_target") as mock_target,
      patch(
        "kanibako.commands.start._run_container",
      ) as m_run,
      # SHARING box via the launch chain (auth 3-tier redesign); stub a
      # SHARING AuthSource so the shared-auth-fail path is reached.
      patch(
        "kanibako.commands.start._resolve_box_launch_decisions",
        autospec=True,
        return_value=(_SHARED_AUTH, None, None, {}),
      ),
    ):
      target = MagicMock()
      target.has_binary = True
      target.check_auth.return_value = False
      target.setup_entrypoint = None
      target.display_name = "Claude Code"
      mock_target.return_value = target

      with patch("kanibako.settings.paths.resolve_box_target") as mock_proj:
        proj = MagicMock()
        mock_proj.return_value = proj

        rc = run_reauth(args)

    assert rc == 1
    m_run.assert_not_called()
    err = capsys.readouterr().err
    assert "authentication failed" in err.lower()


# ---------------------------------------------------------------------------
# Parser / alias tests
# ---------------------------------------------------------------------------


class TestAgentParser:
  def test_agent_is_subcommand(self):
    from kanibako.cli import _SUBCOMMANDS

    assert "agent" in _SUBCOMMANDS

  def test_fork_no_longer_top_level(self):
    from kanibako.cli import _SUBCOMMANDS

    assert "fork" not in _SUBCOMMANDS

  def test_helper_no_longer_top_level(self):
    from kanibako.cli import _SUBCOMMANDS

    assert "helper" not in _SUBCOMMANDS

  def test_reauth_no_longer_top_level(self):
    from kanibako.cli import _SUBCOMMANDS

    assert "reauth" not in _SUBCOMMANDS

  def test_agent_default_is_list(self):
    """Running 'agent' with no subcommand defaults to list."""
    from kanibako.cli import build_parser
    from kanibako.commands.agent_cmd import run_list

    parser = build_parser()
    args = parser.parse_args(["agent"])
    assert args.func == run_list

  def test_helper_list_alias_ls(self):
    from kanibako.cli import build_parser

    parser = build_parser()
    args = parser.parse_args(["box", "helper", "ls"])
    assert args.command == "box"
    assert hasattr(args, "func")

  def test_helper_send(self):
    from kanibako.cli import build_parser

    parser = build_parser()
    args = parser.parse_args(["box", "helper", "send", "3", "hello"])
    assert args.number == 3
    assert args.message == "hello"

  def test_helper_broadcast(self):
    from kanibako.cli import build_parser

    parser = build_parser()
    args = parser.parse_args(["box", "helper", "broadcast", "all hands"])
    assert args.message == "all hands"

  def test_helper_log(self):
    from kanibako.cli import build_parser

    parser = build_parser()
    args = parser.parse_args(["box", "helper", "log", "-f", "--from", "1", "--last", "5"])
    assert args.follow is True
    assert args.from_helper == 1
    assert args.last == 5


class TestAgentSetNull:
  """B-6: ``agent set --null <key>`` WRITES a present ``None``, as every other scope does.

  The positional is handed to ``config_interface.parse_config_arg`` — the parser every
  other scope gives its own positional to — and the write goes to the SAME
  ``set_config_value`` call the ``=`` arm makes, carrying ``None`` as its value, so there
  is no second copy of the null logic here to drift from the first: the key gate, the
  engine's per-route refusals and the confirmation are the same code for ``key=value`` and
  ``--null key``.
  """

  def _stored(self, agent_env):
    from kanibako.settings.config_io import load_doc

    return load_doc(agent_settings_path(agents_dir(agent_env), "claude"))

  def _set(self, capsys, key_value, *, null):
    """``agent set claude [--null] <key_value>`` → ``(rc, stdout, stderr)``."""
    from kanibako.commands.agent_cmd import run_set

    rc = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value=key_value,
        null=null,
      )
    )
    cap = capsys.readouterr()
    return rc, cap.out, cap.err

  def _set_null(self, capsys, key_value):
    """``agent set claude --null <key_value>`` → ``(rc, stdout, stderr)``."""
    return self._set(capsys, key_value, null=True)

  def test_null_writes_a_present_none(self, agent_env, capsys):
    """THE CURE: rc 0, a ``null`` IN THE FILE (present, not absent), and the
    engine's own confirmation — which is what makes the write visible at all.
    """
    rc, out, err = self._set_null(capsys, "model")
    assert rc == 0, err
    assert out == "Set model=null\n"
    # ⚑ PRESENT and None — a removed key reads the same through the cascade,
    # so ``"model" in …`` is half of what is pinned here.
    state = self._stored(agent_env)["self"]
    assert "model" in state
    assert state["model"] is None

  def test_null_output_matches_the_system_route_for_the_same_write(
    self,
    agent_env,
    config_file,
    capsys,
  ):
    """⚑ THE COMPARISON, not a second rc-0 assertion: the two routes are run against
    the same key and their OUTPUTS COMPARED, because "it exits 0" says nothing about
    whether the two spellings agree.

    They differ in exactly the KEY SPELLING, and must: this noun takes a BARE tail on
    the command line (``model``) where ``system set`` takes the canonical key
    (``agent.claude.model``), and a confirmation may only teach a spelling its own verb
    accepts — the rule its ``=`` arm and its ``reset`` twin already answer by.  The
    VALUE half, the exit code and the null each verb lands in its own scope's file are
    identical, and that is what the assertions below hold.
    """
    from kanibako.commands.system_cmd import run_set as system_set

    rc_a, out_a, err_a = self._set_null(capsys, "model")
    assert rc_a == 0, err_a
    doc_a = self._stored(agent_env)

    # The same write through the other route: put the store back exactly as
    # ``agent_env`` left it, so the two runs cannot flatter each other by
    # sharing a write and the whole-doc comparison below is meaningful.
    write_agent_config(
      agent_settings_path(agents_dir(agent_env), "claude"),
      AgentConfig(
        run_args=["--no-helpers"],
        state={"model": "opus"},
        env={"EDITOR": "vim"},
      ),
    )
    rc_b = system_set(
      argparse.Namespace(
        key_value="agent.claude.model",
        null=True,
        force=True,
      )
    )
    cap_b = capsys.readouterr()
    assert rc_b == 0, cap_b.err
    from kanibako.settings.config import load_config
    from kanibako.settings.config_io import load_doc
    from kanibako.settings.paths import load_std_paths

    # ``system set`` writes the SYSTEM file (spec §2a), never the agent's own store.
    assert self._stored(agent_env)["self"]["model"] == "opus"
    system_doc = load_doc(load_std_paths(load_config(config_file)).settings)
    doc_b = {"self": system_doc["agent"]["claude"]}

    assert out_a == "Set model=null\n"
    assert cap_b.out == "Set agent.claude.model=null\n"
    # ⚑ The ONLY difference is the key each verb accepts: re-spelling this verb's
    # key the way ``system set`` spells it makes the two lines identical.
    assert out_a.replace("model", "agent.claude.model") == cap_b.out
    # …and the two routes wrote the same null, each to its own scope's file.
    assert doc_a["self"]["model"] is None
    assert "model" in doc_b["self"] and doc_b["self"]["model"] is None

  def test_null_routes_through_the_one_setter(
    self,
    agent_env,
    monkeypatch,
    capsys,
  ):
    """⚑ ONE CARRIER.  ``--null`` must reach ``config_interface.set_config_value``
    with a ``None`` value — the same call, on the same canonical key, the ``=`` arm
    makes — rather than being written by a second arm of this verb.  A copy of the
    null logic in a command module is the duplicate-writer defect this file spent
    ``name`` retiring.
    """
    from kanibako.settings import config_interface

    seen: dict = {}

    def spy(*args, **kwargs):
      seen.update(kwargs)
      seen["key"] = args[0]
      seen["value"] = args[1]
      return "Set spied"

    monkeypatch.setattr(config_interface, "set_config_value", spy)
    rc, _out, _err = self._set_null(capsys, "model")
    assert rc == 0
    assert seen["key"] == "agent.claude.model"
    # ⚑ None, NOT the text ``"null"`` and NOT ``""`` — the value the engine
    # renders back as ``null`` and writes as a YAML null.
    assert seen["value"] is None

  def test_category_key_still_refuses_with_its_own_message(
    self,
    agent_env,
    capsys,
  ):
    """A bind-shaped CATEGORY takes no scalar, null or not, and is refused BY NAME —
    the route's own message, byte-identical to the one the ``=`` arm gets, never a
    generic "null is unsupported here" invented at this verb.
    """
    before = self._stored(agent_env)
    rc, _out, err = self._set_null(capsys, "bindings")
    assert rc == 1
    assert "is a namespace, not a key" in err

    # ⚑ THE MESSAGE IS THE ROUTE'S, not this verb's: the ``=`` arm is refused in
    # exactly these words for the same key.  ⚑ It is run as the ``=`` SPELLING —
    # ``--null bindings=x`` would hand the closed-keyspace gate the whole token and
    # be refused for that instead, which is a different question with its own answer.
    rc_spell, _out_spell, err_spell = self._set(capsys, "bindings=x", null=False)
    assert rc_spell == 1
    assert err == err_spell
    assert self._stored(agent_env) == before

  def test_a_refused_route_writes_nothing(self, agent_env, capsys):
    """The refusals still refuse, and a refusal still writes NOTHING: the doc is
    identical before and after, so a rejected key can never leave a stray null behind
    for the launch to read.
    """
    before = self._stored(agent_env)
    assert self._set_null(capsys, "bindings")[0] == 1
    # The closed keyspace [spec:14-18, "self"] — ``self.model`` names a node, not a key.
    assert self._set_null(capsys, "self.model")[0] == 1
    assert self._stored(agent_env) == before

  def test_a_null_with_a_value_is_refused_by_name_and_writes_nothing(
    self,
    agent_env,
    capsys,
  ):
    """``--null key=value`` supplies two values, and this verb REFUSES it.  The
    ``=``-bearing token is not a key, and a null written in its place would tell the
    user their write happened by the absence of any error.

    ``parse_config_arg(set_null=True)`` takes the WHOLE token as the key — the one
    contract every other scope's ``--null`` obeys — so the closed-keyspace gate
    answers for the token and the store is left exactly as it was.
    """
    before = self._stored(agent_env)
    rc, out, err = self._set_null(capsys, "model=sonnet")
    assert rc == 1, out
    # ⚑ THE WHOLE TOKEN IS NAMED, so the user sees WHICH argument was refused and
    # that the value half of it was not quietly stored.
    assert "model=sonnet" in err
    assert out == ""
    assert "sonnet" not in out
    # A refusal writes NOTHING — no stray null left for the launch to read.
    assert self._stored(agent_env) == before

  def test_a_null_with_a_value_is_refused_the_way_system_scope_refuses_it(
    self,
    agent_env,
    capsys,
  ):
    """THE PARITY, measured rather than asserted: the same ``=``-bearing token is
    refused at ``system set --null`` AND at ``agent set --null``, both refusals name
    the token, and both answer with the same law.  The agent noun's own gate is
    asked the same question the engine's is asked at system scope, and it answers
    alike — which is the point of routing the positional through the shared parser
    rather than splitting a second one here.
    """
    from kanibako.commands.system_cmd import run_set as system_set

    before = self._stored(agent_env)
    rc_sys = system_set(
      argparse.Namespace(
        key_value="run_args=x",
        null=True,
        force=True,
      )
    )
    cap_sys = capsys.readouterr()
    rc_agent, _out_agent, err_agent = self._set_null(capsys, "run_args=x")

    assert rc_sys == 1, cap_sys.out
    assert rc_agent == 1
    # ⚑ BOTH NAME THE TOKEN THEY REFUSED…
    assert "run_args=x" in cap_sys.err, cap_sys.err
    assert "run_args=x" in err_agent, err_agent
    # …and both cite the same law: the keyspace is CLOSED (spec §0).
    assert "CLOSED" in cap_sys.err, cap_sys.err
    assert "CLOSED" in err_agent, err_agent
    # Neither route wrote anything into the agent's own store.
    assert self._stored(agent_env) == before

  def test_null_without_a_key_is_refused(self, agent_env, capsys):
    rc, _out, err = self._set_null(capsys, None)
    assert rc == 1
    assert "requires a key" in err


# ---------------------------------------------------------------------------
# The ``agent`` noun's own closed-keyspace gate (D-5 · D-6 · D-7 · D-4's write half)
# ---------------------------------------------------------------------------


def _stored_doc(agent_env):
  from kanibako.settings.config_io import load_doc

  return load_doc(agent_settings_path(agents_dir(agent_env), "claude"))


class TestAgentSetRefusesABareRelativePath:
  """keyspec §2a "A path key's stored value" reaches ``agent set`` BECAUSE the verb
  routes through ``set_config_value``.

  ⚑ THIS IS THE PAYOFF OF THAT ROUTING, pinned at the CLI surface rather than at the
  engine: while this verb had its own writer straight to ``write_leaf``, no set-time
  rule saw the value at all — the same class of hole that let a dangling ``{key}``-ref
  store at rc 0.  ``canon`` and ``template`` are the two path-valued agent leaves.
  ⚑ MUTATION: restore a direct ``write_leaf`` for these two leaves and both rows go
  green-with-a-stored-value; the engine-level sweep in
  ``tests/test_settings/test_path_key_set_refusal.py`` stays green throughout, which is
  exactly why this row is here and not only there.
  """

  @pytest.mark.parametrize("leaf", ("canon", "template"))
  def test_a_bare_relative_is_refused_and_the_file_is_unchanged(
    self,
    leaf,
    agent_env,
    capsys,
    tmp_path,
    monkeypatch,
  ):
    from kanibako.commands.agent_cmd import run_set

    # Run from a link, as a shell does: only ``$PWD`` names the link.
    real, link = tmp_path / "run-real", tmp_path / "run-from"
    real.mkdir()
    link.symlink_to(real)
    monkeypatch.chdir(link)
    monkeypatch.setenv("PWD", str(link))
    before = _stored_doc(agent_env)
    rc = run_set(argparse.Namespace(agent_id="claude", key_value=f"{leaf}=mydir"))
    assert rc == 1
    err = capsys.readouterr().err
    assert "BARE RELATIVE" in err
    # Both readings named — the refusal removes the guess rather than relaying it.
    assert str(link / "mydir") in err
    assert str(real.resolve() / "mydir") not in err
    assert "{meta.agent.claude.path}" in err
    assert _stored_doc(agent_env) == before

  @pytest.mark.parametrize(
    "value", ("/srv/x", "~/x", "{$XDG_DATA_HOME}/x", "{meta.agent.claude.path}/x")
  )
  def test_the_legal_spellings_still_write(self, value, agent_env, capsys):
    """⚑ THE OVER-FIRE GUARD. A refusal one notch too wide here bans the ``{key}``-ref
    the message itself offers as the cure."""
    from kanibako.commands.agent_cmd import run_set

    rc = run_set(argparse.Namespace(agent_id="claude", key_value=f"canon={value}"))
    assert rc == 0, capsys.readouterr().err
    assert _stored_doc(agent_env)["self"]["canon"] == value


class TestAgentVerbKeyspaceGate:
  """D-5: ``agent set`` had NO keyspace validation and stored whatever it was handed.

  Every other noun routes its writes through ``set_config_value``, which owns the §0 check;
  this verb has its own writer and had none, so it was the ONE place a user could type
  ``self.`` and have it land on disk [spec:14-18, "self"].  The gate is ``key_validity`` on the
  canonical key built from the KNOWN node, NEVER ``is_known_key``: measured,
  ``is_known_key("agent.claude.self.model")`` is True (the persona parser reads the node as
  ``claude.self``), so a literal ``is_known_key`` gate would leave exactly this hole open while
  refusing ``run_args`` and ``name``.
  """

  _REFUSED = ("self.model", "self.claude.env.FOO", "anything.at.all", "shell")

  @pytest.mark.parametrize("key", _REFUSED)
  def test_set_refuses_and_writes_nothing(self, key, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_set

    before = _stored_doc(agent_env)
    rc = run_set(argparse.Namespace(agent_id="claude", key_value=f"{key}=x"))
    assert rc == 1
    assert "keyspace is CLOSED" in capsys.readouterr().err
    assert _stored_doc(agent_env) == before

  def test_a_persona_agent_takes_its_harness_vocabulary(self, agent_env, capsys):
    """A persona node (``nav+claude`` = persona ``nav`` on harness ``claude``) is gated on
    its HARNESS's declared keys (spec §2d, keyspec §0
    "The leaf VOCABULARY is partitioned by TIER"): ``set`` refuses an undeclared leaf and
    writes nothing, takes a declared one, and ``show`` / ``get`` refuse a hand-written
    undeclared leaf by name."""
    from kanibako.commands import agent_cmd
    from kanibako.settings.config_io import load_doc
    from kanibako.settings.settings_resolve import SettingsError

    path = _write_sparse(agent_env, "nav+claude", {"self": {"model": "opus"}})
    before = load_doc(path)
    assert (
      agent_cmd.run_set(
        argparse.Namespace(agent_id="nav+claude", key_value="zippity=1"),
      )
      == 1
    )
    assert "keyspace is CLOSED" in capsys.readouterr().err
    assert load_doc(path) == before
    assert (
      agent_cmd.run_set(
        argparse.Namespace(agent_id="nav+claude", key_value="model=sonnet"),
      )
      == 0
    )

    _write_sparse(agent_env, "nav+claude", {"self": {"zippity": 2}})
    for verb, key in (("run_show", None), ("run_get", "model")):
      args = argparse.Namespace(
        agent_id="nav+claude",
        effective=False,
        quiet=False,
        key=key,
      )
      with pytest.raises(SettingsError, match="carries 'zippity'"):
        getattr(agent_cmd, verb)(args)

  def test_a_persona_on_an_uninstalled_harness_concedes(self, agent_env, capsys):
    # keyspec §0 "The leaf VOCABULARY is partitioned by TIER": no plugin here declares
    # harness ``nosuchharness``, so its vocabulary is unreadable and a leaf is CONCEDED
    # rather than refused (``claude+work`` is this case).
    from kanibako.commands.agent_cmd import run_set

    _write_sparse(agent_env, "nav+nosuchharness", {"self": {}})
    assert (
      run_set(
        argparse.Namespace(
          agent_id="nav+nosuchharness",
          key_value="zippity=1",
        )
      )
      == 0
    )

  def test_the_self_alias_is_refused_on_the_command_line(self, agent_env, capsys):
    """[spec:14-18, "self"], at the one surface that could still accept it.

    ``self`` is a FILE-SURFACE alias substituted at the parse boundary; nothing past that
    boundary recognizes it, and the way it stays out of the code is that no parser admits
    it.  Every other noun already refused ``self.`` as unknown — this verb did not.
    """
    from kanibako.commands.agent_cmd import run_set

    before = _stored_doc(agent_env)
    rc = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="self.model=sonnet",
      )
    )
    assert rc == 1
    err = capsys.readouterr().err
    assert "self.model" in err
    # Nothing landed — in particular no ``self.model`` leaf under the root.
    assert _stored_doc(agent_env) == before
    assert "self.model" not in _stored_doc(agent_env)["self"]

  @pytest.mark.parametrize("verb", ("get", "reset"))
  def test_read_and_reset_take_the_same_vocabulary(self, verb, agent_env, capsys):
    """SYMMETRY (spec §0): reading or resetting an undeclared key is equally an error.

    "(not set)" and "No override for …" are both LIES about a spelling that is not a key —
    the same reason ``reset_config_value`` refuses the retired bind routes symmetrically.
    """
    from kanibako.commands.agent_cmd import run_get, run_reset

    if verb == "get":
      rc = run_get(argparse.Namespace(agent_id="claude", key="self.model"))
    else:
      rc = run_reset(
        argparse.Namespace(
          agent_id="claude",
          key="self.model",
          all_keys=False,
          force=False,
        )
      )
    assert rc == 1
    err = capsys.readouterr().err
    assert "keyspace is CLOSED" in err

  @pytest.mark.parametrize(
    "kv",
    ("model=opus", "env.FOO=bar", "secret_path.TOK=/p", "label=Nav", "run_args=--a --b"),
  )
  def test_the_live_keys_still_write(self, kv, agent_env, capsys):
    """THE GREEN HALF — every shape the verb writes, and each one passes the §0 gate by
    being DECLARED rather than by being rescued above it (the identity allowlist is gone;
    see ``config_keys.agent_key_reason``).

    MUTATION PROOF: drop ``run_args`` from ``settings_keyspace.DECLARED_AGENT_LEAVES`` and
    that case reds — measured, the gate answers *"'run_args' is not a declared agent key of
    'agent.claude'"*. Nothing else admits it."""
    from kanibako.commands.agent_cmd import run_set

    assert run_set(argparse.Namespace(agent_id="claude", key_value=kv)) == 0

  def test_a_plugin_declared_leaf_is_not_refused(self, agent_env, capsys):
    """The PLUGIN union (§0 *"Agent specifics are PLUGIN-declared"*).

    ``provider`` is declared by the goose target through ``setting_descriptors()``, not by
    core's §2d table. MUTATION PROOF: drop ``agent_leaves=`` from the gate's
    ``key_validity`` call and this reddens while every core key stays green.
    """
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.settings_prefs import default_valid_agents

    if "provider" not in (getattr(default_valid_agents(), "leaves", None) or ()):
      pytest.skip("no installed plugin declares 'provider' in this environment")
    rc = run_set(argparse.Namespace(agent_id="claude", key_value="provider=ollama"))
    assert rc == 0


class TestAgentSetRoutesThroughTheOneSetter:
  """``agent set`` reached the file through its OWN writer, so no set-time validation ran.

  The verb called ``agent_file.write_leaf`` directly and never entered
  ``config_interface.set_config_value``, so the E3 RESOLUTION probe every other noun's ``set``
  runs did not run here.  MEASURED on an isolated store: ``kanibako agent set claude
  canon=@bogus.ref`` printed ``Set canon=@bogus.ref`` at rc 0 and stored the dangling
  reference, while the SAME value through ``kanibako system set`` was refused by name.

  Two writers of one keyspace slot is the defect, so the fix is ONE writer — not a second copy
  of the checks in the second writer.  ⚑ NOTHING BYPASSES IT ANY MORE: ``name`` was the one
  tail that still wrote through the file boundary, as a FILE-identity field of ``AgentConfig``
  the shared setter had no key to route, and D8b retired the field (pinned by
  ``TestAgentVerbKeyspaceGate.test_the_live_keys_still_write``).
  """

  def test_a_dangling_ref_is_refused_and_nothing_lands(self, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_set

    before = _stored_doc(agent_env)
    rc = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="canon={bogus.ref}",
      )
    )
    assert rc == 1
    err = capsys.readouterr().err
    assert "dangling reference '{bogus.ref}'" in err
    assert _stored_doc(agent_env) == before

  def test_the_refusal_is_the_one_the_shared_setter_produces(
    self,
    agent_env,
    capsys,
    tmp_path,
  ):
    """ONE wording, not two: the text printed is the setter's own, reused verbatim.

    A refusal drafted here would drift from the one ``system set`` prints for the same
    value at the same key — which is how a user comes to believe two doors mean two rules.
    """
    from kanibako.commands.agent_cmd import run_set
    from kanibako.settings.config_interface import set_config_value
    from kanibako.settings.config_keys import ConfigLevel

    assert (
      run_set(
        argparse.Namespace(
          agent_id="claude",
          key_value="canon={bogus.ref}",
        )
      )
      == 1
    )
    by_verb = capsys.readouterr().err.strip()

    by_config = set_config_value(
      "agent.claude.canon",
      "{bogus.ref}",
      config_path=tmp_path / "box.yaml",
      command_scope=ConfigLevel.system,
      agents_root=agents_dir(agent_env),
    )
    assert by_verb == by_config.strip()

  def test_a_ref_that_resolves_still_writes(self, agent_env, capsys):
    """THE GREEN HALF, and it is what keeps the probe from refusing legal values.

    ``{meta.agent.<node>.path}`` is the agent STORE-ROOT anchor; the set-time snapshot
    carries it only for a node the caller NAMES.  MUTATION PROOF: drop
    ``cascade_agent_name`` from the verb's ``set_config_value`` call and this reddens —
    the ref dangles — while the ``{bogus.ref}`` case above stays green.
    """
    from kanibako.commands.agent_cmd import run_set

    rc = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="canon={meta.agent.claude.path}/canon",
      )
    )
    assert rc == 0
    assert _stored_doc(agent_env)["self"]["canon"] == "{meta.agent.claude.path}/canon"

  def test_a_poisoned_file_is_still_repairable(self, agent_env, capsys):
    """The set-time snapshot must NOT read the node's OWN file, and this is why.

    A nested ``self.<sub>:`` sub-table is refused by ``agent_file``'s cascade reader, and the
    repair verbs deliberately never go through the CASCADE — a poisoned file can still be
    fixed from the command line.  MEASURED: threading the agent
    tier into the set-time cascade raises ``SettingsError`` out of ``assemble_levels``, which
    would both break ``set_config_value``'s never-raises contract and take the repair path
    away on the one file that needs it.  MUTATION PROOF: add ``cascade_agent_path=path`` to
    the verb's ``set_config_value`` call and this reddens with that traceback.

    ⚑ WHICH ARM REPAIRS IT is keyspec §2a, not a code choice: "ERROR by default — name it,
    write nothing, and say ``--force`` will set anyway.  With ``--force``, WARN and write
    (the value must still pass the checks above).  ``set`` never removes the bad entry."
    So a plain ``set`` against a poisoned file refuses and names the entry; the repair is
    ``--force``, which lands the value and LEAVES the poison to be cleared by hand.
    """
    from kanibako.commands.agent_cmd import run_set

    _write_sparse(
      agent_env,
      "claude",
      {"self": {"claude": {"env": {"FOO": "bar"}}}},
    )

    plain = run_set(argparse.Namespace(agent_id="claude", key_value="model=opus"))
    cap = capsys.readouterr()
    assert plain == 1
    assert "self.claude" in cap.err  # names the offending entry
    assert "--force" in cap.err  # …and says what will set anyway
    assert "model" not in _stored_doc(agent_env)["self"]  # nothing written

    forced = run_set(
      argparse.Namespace(
        agent_id="claude",
        key_value="model=opus",
        force=True,
      )
    )
    assert forced == 0
    doc = _stored_doc(agent_env)
    assert doc["self"]["model"] == "opus"  # the repair landed
    assert doc["self"]["claude"] == {"env": {"FOO": "bar"}}  # poison left in place


class TestAgentResetRoutesThroughTheOneSetter:
  """``agent reset`` removed the leaf with its OWN hand while ``set`` already routed.

  There was no VALIDATION hole — the verb runs the same ``_agent_key_gate`` — so the defect is
  structural: two writers of one keyspace slot, and a removal is a write.  ``reset`` now calls
  ``config_interface.reset_config_value``, the resetter ``workset`` / ``system`` / ``box``
  already share, with the threading its ``set`` twin uses.

  ⚑ THE GATE STAYS IN FRONT OF IT, and that is not a duplicate of the engine: the gate judges
  the tail against the KNOWN-GOOD node (the on-disk store dir), which the shared engine
  structurally cannot do — it reads the node OUT of the key, so ``self.model`` parses as a node
  ``claude.self``.  Pinned by ``test_the_self_alias_is_still_refused_by_the_gate``.
  ⚑ THERE IS NO SECOND ARM LEFT. ``name`` was removed at the file boundary because it was a
  FILE-identity field of ``AgentConfig``, absent from the keyspace, so the shared resetter had
  no key to route.  D8b retired the field (2026-09-15): every tail this verb accepts is now a
  declared key, and every one of them takes the one route.
  """

  _ROUTED = ("model", "run_args", "label", "env.EDITOR", "secret_path.TOKEN")

  @staticmethod
  def _spy(monkeypatch):
    """Record every ``reset_config_value`` call and still run the real one."""
    from kanibako.settings import config_interface

    calls = []
    real = config_interface.reset_config_value

    def recorder(key, **kwargs):
      calls.append((key, kwargs))
      return real(key, **kwargs)

    monkeypatch.setattr(config_interface, "reset_config_value", recorder)
    return calls

  @pytest.mark.parametrize("key", _ROUTED)
  def test_every_declared_shape_enters_the_shared_resetter(
    self,
    key,
    agent_env,
    monkeypatch,
    capsys,
  ):
    """MUTATION PROOF: put ``remove_leaf(slot_for(...))`` back and no call is recorded."""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_keys import ConfigLevel

    calls = self._spy(monkeypatch)
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key=key,
        all_keys=False,
        force=False,
      )
    )
    assert rc == 0, capsys.readouterr().err
    assert len(calls) == 1
    routed_key, kwargs = calls[0]
    # The CANONICAL key the engine's per-node routes read, built from the KNOWN node.
    assert routed_key == f"agent.claude.{key}"
    # The threading that makes those routes reachable at all — the per-node agent store is
    # global, so the command scope is SYSTEM and the node is named.
    assert kwargs["command_scope"] is ConfigLevel.system
    assert kwargs["cascade_agent_name"] == "claude"
    assert kwargs["agents_root"] == agents_dir(agent_env)

  def test_the_retired_identity_field_never_reaches_the_resetter(
    self,
    agent_env,
    monkeypatch,
    capsys,
  ):
    """``name`` was the one tail this verb removed itself; D8b retired it.

    It is refused at the noun's own §0 gate, so it never reaches the shared resetter
    either — no key, no route, and no by-hand removal left behind to be the exception.
    MUTATION PROOF: put an identity allowlist back above that gate — ``if tail in
    {"name", "run_args"}: return None`` at the top of ``agent_key_reason`` — and the
    verb's gate passes, so the reset reaches the shared resetter and ``calls == []`` reds.
    """
    from kanibako.commands.agent_cmd import run_reset

    calls = self._spy(monkeypatch)
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key="name",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 1
    assert calls == []
    assert "keyspace is CLOSED" in capsys.readouterr().err

  def test_the_reserved_any_agent_tier_is_refused(self, agent_env, capsys):
    """The guard the routing BUYS, and the one ``set`` has had since it routed.

    ``default`` is the reserved any-agent tier, not a persona node; the engine refuses a
    per-node write against it and prescribes the bare spelling.  The verb's own gate cannot
    see this — ``agent_write_key_error('default', 'model')`` is ``None``, measured — so
    while ``reset`` wrote by hand it silently removed from a store dir named ``default``.
    MUTATION PROOF: restore ``remove_leaf(slot_for(...))`` and this returns 0 with
    "No override for model".
    """
    from kanibako.commands.agent_cmd import run_reset

    _write_sparse(agent_env, "default", {"self": {"model": "opus"}})
    rc = run_reset(
      argparse.Namespace(
        agent_id="default",
        key="model",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 1
    err = capsys.readouterr().err
    assert "reserved any-agent tier" in err

  def test_the_reserved_tier_is_reached_in_any_case(self, agent_env, capsys):
    """``Default`` is the same identifier as ``default`` (keyspec §0), so it reaches
    the tier's own refusal and cure — not a bare reservation error from the ref
    grammar.  (Mutation: ``config_keys.agent_key_node`` compares the tier token
    exactly → the grammar raises instead → RED.)
    """
    from kanibako.commands.agent_cmd import run_reset

    _write_sparse(agent_env, "default", {"self": {"model": "opus"}})
    rc = run_reset(
      argparse.Namespace(
        agent_id="Default",
        key="model",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 1
    assert "reserved any-agent tier" in capsys.readouterr().err

  def test_the_other_pseudo_agent_is_ADDRESSED_like_any_agent(self, agent_env):
    """``shell`` is reserved too (keyspec §2d), and this verb reaches its file.

    The asymmetry with ``default`` above is what ``config_keys.agent_key_node`` encodes:
    ``default`` is the any-agent tier, whose §2d fence declares no settings file, so
    it must reach the engine's refusal above — the one carrying the cure. ``shell``'s
    fence DOES declare one (``meta.agent.shell.settings``), and naming the built-in
    claims nothing, so the reset clears it like any agent's. This pin used to assert
    a RESERVED refusal here, on the false premise that ``shell`` names no tier a verb
    can address.
    """
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_io import load_doc

    # ``label``: a leaf of the shell fence (§2d).
    path = _write_sparse(agent_env, "shell", {"self": {"label": "Mine"}})
    rc = run_reset(
      argparse.Namespace(
        agent_id="shell",
        key="label",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 0
    assert "label" not in (load_doc(path).get("self") or {})

  def test_the_refusal_is_the_one_the_shared_resetter_produces(
    self,
    agent_env,
    capsys,
    tmp_path,
  ):
    """ONE wording, not two — the same rule ``set``'s refusal-parity test pins."""
    from kanibako.commands.agent_cmd import run_reset
    from kanibako.settings.config_interface import reset_config_value
    from kanibako.settings.config_keys import ConfigLevel

    _write_sparse(agent_env, "default", {"self": {"model": "opus"}})
    assert (
      run_reset(
        argparse.Namespace(
          agent_id="default",
          key="model",
          all_keys=False,
          force=False,
        )
      )
      == 1
    )
    by_verb = capsys.readouterr().err.strip()

    by_config = reset_config_value(
      "agent.default.model",
      config_path=tmp_path / "box.yaml",
      command_scope=ConfigLevel.system,
      agents_root=agents_dir(agent_env),
    )
    assert by_verb == by_config.strip()

  def test_the_no_op_prefix_is_the_engines(self, agent_env, tmp_path):
    """The verb reads "did anything change" OFF the engine's answer, so pin the wording.

    MUTATION PROOF for the coupling: change either half of ``"No override for "`` and the
    verb starts reporting a cleared key it never cleared.
    """
    from kanibako.settings.config_interface import reset_config_value
    from kanibako.settings.config_keys import ConfigLevel

    msg = reset_config_value(
      "agent.claude.canon",
      config_path=tmp_path / "box.yaml",
      command_scope=ConfigLevel.system,
      agents_root=agents_dir(agent_env),
    )
    assert msg.startswith("No override for ")

  def test_the_self_alias_is_still_refused_by_the_gate(self, agent_env, capsys):
    """[spec:14-18, "self"] survives the routing, and it must be the GATE that says so.

    Routing without the gate does not merely change the wording — it blames the AGENT NAME
    for a bad KEY: measured, the engine answers ``agent.claude.self.model`` with "invalid
    agent name 'claude.self'".  MUTATION PROOF: drop the gate and this reddens on both
    assertions while the routed cases above stay green.
    """
    from kanibako.commands.agent_cmd import run_reset

    before = _stored_doc(agent_env)
    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key="self.model",
        all_keys=False,
        force=False,
      )
    )
    assert rc == 1
    err = capsys.readouterr().err
    assert "keyspace is CLOSED" in err
    assert "invalid agent name" not in err
    assert _stored_doc(agent_env) == before


class TestRetiredBindRoutesRefuseByName:
  """D-4's write half: the bind-shaped categories are refused BY NAME, never degraded.

  A retired spelling gets its own message and cure (§0) rather than "not a declared key", and
  the refusal comes from the SAME derived recognizer the other verbs use — so it covers all
  five bind-shaped categories rather than being a bindings-only rule someone widens later.
  """

  _RETIRED = (
    "bindings.ro./box/share",
    "bindings.rw./box/w",
    "caches.~/.cache/uv",
    "seeded.~",
    "common.~/.claude/plugins",
    "synced.~/.config/x",
  )

  @pytest.mark.parametrize("key", _RETIRED)
  def test_set_refuses_and_the_file_is_unchanged(self, key, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_set

    before = _stored_doc(agent_env)
    rc = run_set(argparse.Namespace(agent_id="claude", key_value=f"{key}=/h/x"))
    assert rc == 1
    err = capsys.readouterr().err
    assert "agent.yaml" in err  # the cure names the node's own file
    assert _stored_doc(agent_env) == before

  @pytest.mark.parametrize("key", _RETIRED)
  def test_reset_refuses_symmetrically(self, key, agent_env, capsys):
    from kanibako.commands.agent_cmd import run_reset

    rc = run_reset(
      argparse.Namespace(
        agent_id="claude",
        key=key,
        all_keys=False,
        force=False,
      )
    )
    assert rc == 1
    assert "No override" not in capsys.readouterr().out

  @pytest.mark.parametrize(
    "key",
    ("bindings.ro", "caches", "masks", "transform_settings"),
  )
  def test_a_whole_table_takes_no_scalar(self, key, agent_env, capsys):
    """D-7: the TERMINAL keys are declared and pass the keyspace gate — what refuses
    them is the VALUE SHAPE. Their entries are DATA inside the table."""
    from kanibako.commands.agent_cmd import run_set

    before = _stored_doc(agent_env)
    rc = run_set(argparse.Namespace(agent_id="claude", key_value=f"{key}=x"))
    assert rc == 1
    err = capsys.readouterr().err
    assert "holds a TABLE" in err
    assert _stored_doc(agent_env) == before


class TestAgentGetReadsWhatTheFileCarries:
  """D-6: ``agent get`` printed "(not set)" over values the file actually holds.

  The requirement is agreement: ``agent get <node> <tail>`` and ``config get
  agent.<node>.<tail>`` read ONE file through ONE boundary slot, so they must render ONE
  string — the category tables have no ``AgentConfig`` field, which is why the record-only
  read could not answer for them at all.
  """

  _DOTTED = "~/.cache/uv"

  def _hand_author(self, agent_env):
    from kanibako.settings.config_io import dump_doc

    path = agent_settings_path(agents_dir(agent_env), "claude")
    dump_doc(
      path,
      {
        "self": {
          "bindings": {
            "ro": {
              "/box/share": ["/host/share"],
              self._DOTTED: ["/store/uv"],
            }
          },
          "caches": {self._DOTTED: ["/store/uv"]},
          "masks": {"~/.ssh": True},
        }
      },
    )
    return path

  def test_agent_get_reads_the_hand_authored_bind_entry(self, agent_env, capsys):
    """The one per-entry spelling whose READ survived R-9 — and the refusal that
    prescribes hand-editing it promises the read-back works, so it must."""
    from kanibako.commands.agent_cmd import run_get

    self._hand_author(agent_env)
    rc = run_get(
      argparse.Namespace(
        agent_id="claude",
        key="bindings.ro./box/share",
      )
    )
    assert rc == 0
    assert "/host/share" in capsys.readouterr().out

  @pytest.mark.parametrize("tail", ("bindings.ro", "caches", "masks"))
  def test_agent_get_reads_the_whole_terminal_table(self, tail, agent_env, capsys):
    """The TERMINAL category key is what §2a declares, and it reads back the whole
    dest-keyed map — which is what makes every retired-route cure checkable."""
    from kanibako.commands.agent_cmd import run_get

    self._hand_author(agent_env)
    rc = run_get(argparse.Namespace(agent_id="claude", key=tail))
    assert rc == 0
    assert capsys.readouterr().out.strip() not in ("", "(not set)")

  @pytest.mark.parametrize("tail", ("caches.~/.cache/uv", "masks.~/.ssh"))
  def test_a_per_entry_spelling_refuses_and_names_the_terminal_key(
    self,
    tail,
    agent_env,
    capsys,
  ):
    """⚑ NOT A GAP IN THE READ — §0. Outside the ``bindings`` arms a per-entry
    spelling is not a key at ANY scope (2026-08-08c), so the honest answer is the
    refusal naming the terminal key, never "(not set)" over a value that is there."""
    from kanibako.commands.agent_cmd import run_get

    self._hand_author(agent_env)
    rc = run_get(argparse.Namespace(agent_id="claude", key=tail))
    assert rc == 1
    err = capsys.readouterr().err
    assert "box destinations" in err
    assert tail.partition(".")[0] in err

  def test_the_two_verbs_render_one_string(self, agent_env, capsys):
    """The AGREEMENT, pinned by comparison rather than by two expected literals.

    ⚑ THE DESTINATION IS DOTTED ON PURPOSE. Both verbs now resolve through ONE address
    rule, so a mutation to that rule moves them TOGETHER and an equality alone would stay
    green — which is the very shape of a test that passes while pinning nothing. A dotted
    dest is what the split MUTATION actually breaks: restore ``tail.split(".")`` and both
    sides go empty/``None``, which is not equality, and this dies.
    """
    from kanibako.commands.agent_cmd import run_get
    from kanibako.settings.agent_file import read_leaf, slot_for
    from kanibako.settings.config_interface import get_config_value

    self._hand_author(agent_env)
    tail = f"bindings.ro.{self._DOTTED}"
    run_get(argparse.Namespace(agent_id="claude", key=tail))
    via_agent = capsys.readouterr().out.strip()
    via_config = get_config_value(
      f"agent.claude.{tail}",
      global_config_path=agent_env / "config.yaml",
      agents_root=agents_dir(agent_env),
    )
    assert via_agent == via_config
    assert via_agent == read_leaf(
      slot_for(agents_dir(agent_env), "claude", tail),
    )

  def test_agent_info_does_not_raise_on_a_malformed_table(self, agent_env, capsys):
    """D-7's repair-reachability half: a scalar where a table belongs used to raise out
    of ``agent_file.load``, so the very verbs that SHOW a user their broken file died."""
    from kanibako.commands.agent_cmd import run_info
    from kanibako.settings.config_io import dump_doc

    dump_doc(
      agent_settings_path(agents_dir(agent_env), "claude"),
      {"self": {"model": "opus", "transform_settings": "oops"}},
    )
    assert run_info(argparse.Namespace(agent_id="claude")) == 0


def test_reauth_carries_registered_identity(config_file, tmp_home, tmp_path):
  from kanibako.agent_ref import AgentIdentity
  from kanibako.commands.agent_cmd import run_reauth
  from kanibako.settings.agent_select import AgentSelection

  identity = AgentIdentity(
    node="navigator",
    registered_name="Navigator",
    persona="Guide",
    harness="Claude",
    target_name="claude",
    entry_path=tmp_path / "PG" / "Navigator",
  )
  target = MagicMock()
  target.has_binary = True
  target.descriptor = None
  target.checks_box_login = False
  target.check_auth.return_value = True
  with (
    patch(
      "kanibako.settings.agent_select.select_agent",
      return_value=AgentSelection(identity=identity, source="settings"),
    ) as m_selection,
    patch("kanibako.targets.resolve_target", return_value=target) as m_target,
    patch("kanibako.settings.paths.resolve_box_target"),
    patch("kanibako.commands.start._persona_values_for", return_value=None),
    patch(
      "kanibako.commands.start._resolve_box_launch_decisions",
      autospec=True,
      return_value=(_SHARED_AUTH, None, None, {}),
    ) as m_decisions,
  ):
    assert run_reauth(argparse.Namespace(project=None)) == 0
  m_selection.assert_called_once()
  m_target.assert_called_once_with("claude")
  assert m_decisions.call_args.kwargs["agent_identity"] is identity
  assert m_decisions.call_args.kwargs["agent_name"] == "navigator"
  assert m_decisions.call_args.kwargs["selection_level"] == {"system.agent": "navigator"}
  assert m_decisions.call_args.kwargs["agent_cfg_path"].parent.name == "navigator"
