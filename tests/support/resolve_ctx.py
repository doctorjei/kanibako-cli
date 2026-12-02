"""A test factory for the resolution context, shaped like the retired ``ResolveCtx``.

The product's ``ResolveCtx`` is now ``(env, host_home, config)`` — the variable
namespace is a :class:`yapyon.environment.Environment`.  This helper keeps the OLD
call shape (``agent_name``/``workset_name``/``host_home``/``xdg``/``term``/
``colorterm``/``config``) so a test that built the old dataclass keeps its meaning:
the named variables are injected into the environment and EXPOSED (so ``.get``
answers them), and ``~``/``{config.*}`` thread through as before.
"""

from __future__ import annotations

import os
from collections.abc import Mapping

from yapyon.environment import STANDARD_ENV, Environment

from kanibako.settings.settings_resolve import ResolveCtx


def host_xdg_map(data_home=None) -> dict[str, str]:
  """The pre-resolved XDG layer the retired ``utils.xdg.host_xdg_map`` built.

  Kept for tests that fed it as ``xdg=``; the product's one builder is
  ``build_resolution_env``.
  """
  from kanibako.settings.bootstrap import XDG_RUNTIME_DIR
  from kanibako.utils.xdg import resolve_xdg, spec_default_xdg_map

  xdg_map = spec_default_xdg_map(data_home)
  xdg_map[XDG_RUNTIME_DIR] = str(resolve_xdg(XDG_RUNTIME_DIR, None))
  return xdg_map


def make_resolve_ctx(
  agent_name: str | None = None,
  workset_name: str | None = None,
  host_home: str = "/home/u",
  xdg: Mapping[str, str] | None = None,
  config: Mapping[str, str] | None = None,
  term: str | None = None,
  colorterm: str | None = None,
) -> ResolveCtx:
  """Build a :class:`ResolveCtx` from the retired constructor's fields.

  Mirrors the product's :func:`~kanibako.utils.xdg.build_resolution_env`: the host
  ``os.environ`` is the base (filtered by ``STANDARD_ENV``), the named variables and
  the *xdg* map override it, and ``AGENT``/``WORKSET`` shadow the host's.
  """
  env = {name: value for name, value in os.environ.items() if name not in ("AGENT", "WORKSET")}
  if agent_name is not None:
    env["AGENT"] = agent_name
  if workset_name is not None:
    env["WORKSET"] = workset_name
  if term is not None:
    env["TERM"] = term
  if colorterm is not None:
    env["COLORTERM"] = colorterm
  env.update(xdg or {})
  allow = set(STANDARD_ENV) | {"AGENT", "WORKSET"} | set(xdg or {})
  if colorterm is not None:
    allow.add("COLORTERM")
  return ResolveCtx(
    env=Environment(env, frozenset(allow)),
    host_home=host_home,
    config=dict(config or {}),
  )
