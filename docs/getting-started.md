# Getting Started with FLEXT Plugin

<!-- TOC START -->

- [Prerequisites](#prerequisites)
- [Installation](#installation)
  - [Development Installation (Recommended)](#development-installation-recommended)
  - [Dependencies](#dependencies)
- [First Plugin](#first-plugin)
  - [Create a Basic Plugin](#create-a-basic-plugin)
  - [Plugin Discovery](#plugin-discovery)
- [Configuration](#configuration)
  - [Environment Variables](#environment-variables)
  - [Plugin Directory Structure](#plugin-directory-structure)
- [Development Commands](#development-commands)
- [Next Steps](#next-steps)
- [Related Documentation](#related-documentation)

<!-- TOC END -->

**Version**: 0.12.0-dev **Last Updated**: 2026-12-06

---

## Prerequisites

- **Python 3.13+** with Poetry
- **FLEXT Workspace** - flext-plugin is part of the FLEXT ecosystem
- Basic understanding of Clean Architecture and domain-driven design

---

## Installation

### Development Installation (Recommended)

```bash
# Clone FLEXT workspace
git clone https://github.com/flext-sh/flext.git
cd flext/flext-plugin

# Setup development environment
make setup

# Verify installation
python -c "import flext_plugin; u.Cli.print(f'Version: {flext_plugin.__version__}')"
```

### Dependencies

flext-plugin integrates with these FLEXT ecosystem components:

```bash
# Core dependencies (automatically installed)
flext-core > =0.9.9          # Foundation patterns and r
flext-observability > =0.9.9 # Monitoring and observability
```

---

## First Plugin

### Create a Basic Plugin

```text
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_plugin import FlextPluginPlatform, create_flext_plugin

# Create plugin platform
platform = FlextPluginPlatform()

# Create a simple plugin
plugin = create_flext_plugin(
    name="hello-world",
    version="0.9.9",
    settings={"description": "A basic plugin example", "author": "FLEXT Developer"},
)

# Load and activate plugin
load_result = platform.load_plugin(plugin)
if load_result.success:
    print(f"Plugin {plugin.name} loaded successfully")

    activate_result = platform.enable_plugin("hello-world")
    if activate_result.success:
        print("Plugin activated")
```

### Plugin Discovery

```text
from __future__ import annotations

from collections.abc import (
    Iterable,
    Iterator,
    Mapping,
    MutableMapping,
    MutableSequence,
    Sequence,
)

from flext_plugin import FlextPluginPlatform

platform = FlextPluginPlatform()

# Discover plugins in directory
discovery_result = platform.scan_directory("./plugins")
if discovery_result.success:
    plugins = discovery_result.value
    print(f"Found {len(plugins)} plugins")
    for plugin in plugins:
        print(f"- {plugin.name} v{plugin.plugin_version}")
```

---

## Configuration

### Environment Variables

```bash
# Plugin discovery paths
export FLEXT_PLUGIN_DISCOVERY_PATHS="plugins:~/.flext/plugins:/opt/flext/plugins"

# Hot reload has no runtime implementation in this package.
```

The previously documented `FLEXT_PLUGIN_HOT_RELOAD` and
`FLEXT_PLUGIN_WATCH_INTERVAL` settings do not start a watcher. The public hot reload
operations return an explicit failure; see the
[lifecycle contract](development.md#hot-reload-problems).

### Plugin Directory Structure

```text
plugins/
├── my_plugin/
│   ├── __init__.py
│   ├── plugin.py      # Plugin implementation
│   └── settings.json    # Plugin configuration
└── another_plugin/
    ├── __init__.py
    └── plugin.py
```

---

## Development Commands

```bash
# Setup and validation
make setup # Complete development setup
make check # Static quality gates

# Testing
make tests         # Run all tests
make coverage-html # Generate coverage report

# Plugin development
make tests # Exercise plugin behavior
```

---

## Next Steps

- **Architecture** - Understand the plugin system design
- **API Reference** - Complete API documentation
- **Examples** - Working code examples
- **Development** - Contributing guidelines

---

For advanced usage and integration patterns, see the complete documentation in the docs/
directory.

## Related Documentation

**Within Project**:

- Architecture - Understand the plugin system design
- API Reference - Complete API documentation
- Examples - Working code examples
- Development - Contributing guidelines

**Across Projects**:

- [flext-core Foundation](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/architecture/overview.md) -
  Clean architecture and CQRS patterns
- [flext-core Service Patterns](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-core/docs/guides/service-patterns.md) -
  Service patterns and dependency injection
- [flext-meltano Pipelines](https://github.com/flext-sh/flext/tree/0.12.0-dev/flext-meltano/AGENTS.md) -
  Data integration and ELT orchestration

**External Resources**:

- [PEP 257 - Docstring Conventions](https://peps.python.org/pep-0257/)
- [Google Python Style Guide](https://google.github.io/styleguide/pyguide.html)
