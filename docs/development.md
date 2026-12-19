# Development Guide

<!-- TOC START -->

- [Development Setup](#development-setup)
  - [Prerequisites](#prerequisites)
  - [Setup Commands](#setup-commands)
- [Code Standards](#code-standards)
  - [FLEXT-Core Compliance](#flext-core-compliance)
  - [Quality Gates](#quality-gates)
- [Architecture Compliance](#architecture-compliance)
  - [Current Status ✅ COMPLIANT](#current-status-compliant)
  - [Compliance Achieved](#compliance-achieved)
- [Testing](#testing)
  - [Test Structure](#test-structure)
  - [Testing Commands](#testing-commands)
  - [4. Pull Request](#4-pull-request)
- [Debugging](#debugging)
  - [Common Issues](#common-issues)
- [Release Process](#release-process)
  - [Version Management](#version-management)
  - [Quality Requirements](#quality-requirements)
- [Getting Help](#getting-help)

<!-- TOC END -->

**Contributing to FLEXT Plugin**

---

## Development Setup

### Prerequisites

- **Python 3.13+**
- **Poetry** for dependency management
- **FLEXT Workspace** environment

### Setup Commands

```bash
# Clone and setup
git clone https://github.com/flext-sh/flext.git
cd flext/flext-plugin

# Development environment
make setup # Complete setup
make info  # Project information

# Verification
python -c "import flext_plugin; u.Cli.print('Setup successful')"
```

---

## Code Standards

### FLEXT-Core Compliance

The service foundation imports the public upstream `FlextService` class and
publishes `s` only for `FlextPluginServiceBase`. These names must remain distinct
so consumers inherit the plugin bootstrap contract through the service MRO.
`runtime_bootstrap_options()` selects `FlextPluginSettings`; callers can inject
their settings instance through `FlextPluginApi(runtime_settings=...)`.

Configuration construction retains the required inherited `Cli` and
`ProcessIsolation` namespaces alongside `Plugin`. Consumers constructing a new
configuration supply those validated namespaces from the public configuration
owner; they must not add local defaults to silence missing-argument diagnostics.
Runtime acceptance exercises bootstrap settings selection and a real plugin
register/fetch/unregister cycle through `FlextPluginApi`, including payload
identity and independent-registry isolation. Import or CLI-help success alone
does not establish those capabilities.

- **r<T>**: All operations must return r
- **Single Class Per Module**: Each module has one main class with nested helpers
- **Clean Architecture**: Proper layer separation
- **Type Safety**: 100% MyPy compliance

### Quality Gates

```bash
# Required before commits
make check # Static quality gates

# Testing
make tests         # Full test suite (85% coverage target)
make coverage-html # Detailed coverage report
```

---

## Architecture Compliance

### Current Status ✅ COMPLIANT

1. **FLEXT Compliance**: ✅ Single-class-per-module standard achieved (19 classes across
   20 modules)
1. **CLI Integration**: ⚠️ Implementation exists but disabled (dependency issues to
   resolve)
1. **Test Coverage**: Target 90% with comprehensive test suite (24 test files)

### Compliance Achieved

All modules follow the FLEXT single-class-per-module pattern:

````python
# ✅ COMPLIANT - Current implementation
from __future__ import annotations

from flext_core import m


class FlextPluginModels(m):
    """Unified plugin entities following FLEXT standards."""

    class Plugin(m.Entity):
        """Main plugin entity with business rules."""

    class Config(m.Entity):
        """Plugin configuration with validation."""
````

---

## Testing

### Test Structure

```text
tests/
├── unit/                    # Unit tests for individual components (12 files)
├── integration/            # Integration tests (4 files)
├── e2e/                    # End-to-end plugin workflows (2 files)
├── fixtures/               # Shared test fixtures
├── conftest.py             # Test configuration and fixtures
└── test_*.py              # Various component tests (6 files)

Total: 24 test files targeting 90% coverage
```

### Testing Commands

```bash
make tests             # All tests with coverage
make tests TESTS=tests/unit  # Fast unit tests only
pytest -m "not slow"   # Skip slow tests
````

### Test Guidelines

- Use real dependencies over mocks when possible
- Follow AAA pattern (Arrange, Act, Assert)
- Test r success and failure paths
- Maintain 85% minimum coverage

---

## Plugin Development

### Creating Plugins

Plugins are discovered, fetched and executed through the public
`FlextPluginApi` facade (`discover_plugins`, `fetch_plugin`, `execute_plugin`);
see the generated API reference for their signatures. Plugin entities and
configuration are declared on the models facade (`m.Plugin`), never as
ad-hoc dictionaries.

---

## Contributing Process

### 1. Issue Discussion

- Discuss significant changes in GitHub issues
- Get alignment on approach before implementation

### 2. Development

- Create feature branch from main
- Follow code standards and architecture patterns
- Add tests for new functionality

### 3. Quality Validation

```bash
make check          # All quality gates must pass
make tests            # 85% coverage required
```

### 4. Pull Request

- Clear description of changes
- Reference related issues
- Pass all CI checks

---

## Debugging

### Common Issues

#### Import Errors

```bash
# Verify Python path
export PYTHONPATH="src:$PYTHONPATH"

# Check dependencies
make status --tree
```

#### Plugin Loading Issues

`FlextPluginApi.discover_plugins`, `fetch_plugin` and `execute_plugin` return a
result; a failure carries its cause in `result.error`. Inspect that value
instead of catching exceptions around the call.

#### Hot Reload Problems

Hot reload is not implemented in the current package. The public methods
`FlextPluginApi.start_hot_reload(paths)` and `stop_hot_reload()` return failed
results with `Hot reload is not implemented`. They preserve the registry and
execution records. Check `result.failure` and `result.error` before reporting
that a watcher started or stopped.

Installing Watchdog, changing file permissions, or setting a reload flag does
not connect a watcher to this facade. Discovery, loading, and execution retain
their existing public injection contracts.

Run the ordinary contract checks from the `flext-plugin` project directory inside
the workspace:

```bash
make check
make tests
```

Contract revalidation: v1.0 · 2026-12-06 · Marlon Costa
<marlon.costa@datacosmos.com.br> — Datacosmos.

---

## Release Process

### Version Management

- Follow semantic versioning (SemVer)
- Update version in `__version__.py`
- Update CHANGELOG.md

### Quality Requirements

- All quality gates passing
- 85% test coverage
- Architecture compliance verified
- Documentation updated

---

## Getting Help

- **Documentation**: Complete docs in docs/
- **Issues**: [GitHub Issues](https://github.com/flext-sh/flext/issues)
- **Code Review**: Submit PRs for review and feedback

---

For specific plugin development patterns and examples, see examples/ directory.

`````text

`````
