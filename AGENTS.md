# AGENTS.md — flext-plugin

Law: `~/.agents/rules/law.md`. Workspace contract: the branch-matched
[FLEXT root](https://github.com/flext-sh/flext/blob/0.12.0-dev/AGENTS.md)
(`../AGENTS.md` inside the workspace). This file holds only this package's facts.

**Package:** `flext_plugin` · deps: `flext-cli`, `flext-core`

## Overview

Plugin system for the FLEXT platform — discovery, loading, lifecycle, hot reload.

## Structure

```text
src/flext_plugin/
├── api.py            # FlextPluginApi facade
├── _utilities/
│   ├── discovery.py         # discover_plugins
│   ├── implementations.py
│   └── plugin_platform.py   # lifecycle service inherited by the API through MRO
├── constants.py typings.py protocols.py models.py utilities.py   # AUTO-GENERATED facets
└── _config.py
```

## Code Map

| Symbol           | Kind  | Location | Role                                                                                                    |
| ---------------- | ----- | -------- | ------------------------------------------------------------------------------------------------------- |
| `FlextPluginApi` | class | `api.py` | facade: `discover_plugins`, `load_plugin`, `register_plugin`, `execute_plugin`, `start/stop_hot_reload` |

## Conventions (specific to this package)

- Plugin lifecycle is **explicit** — discover → load → register → execute → unregister;
  hot reload is managed through the facade.
- Registration/discovery is protocol-driven (`p.*`); depend on abstractions, not
  concrete plugin classes.
- `api.py` is the only registry composition root. `FlextPluginApi()` owns an
  instance-scoped registry; sharing requires injecting the same `p.Registry`.
  Services inherit required ports from `m.Plugin.PortOptions` and never construct
  registries or mirror registered plugins in another cache. API operations are
  inherited directly, not accessed through a separate `.platform` object.
- Config/settings canonical pattern: ADR-005 (SSOT) and ADR-024 (DI config contract).
- Codemod governance (ast-grep + make mod): ADR-014.

## Commands

Run from the workspace root (selector-free; the root dispatcher routes to every
member — `PROJECT=` is not a root Make variable):

```bash
make check
make tests
```
