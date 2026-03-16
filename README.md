# makefilegen

Generate Makefiles for common project types. Zero dependencies.

## Usage

```bash
makefilegen generate python     # Generate Python Makefile
makefilegen generate            # Auto-detect project type
makefilegen generate go --force # Overwrite existing
makefilegen list                # Show available templates
```

## Templates

python, node, go, rust, c, docker, generic

Auto-detects from: package.json, Cargo.toml, go.mod, Dockerfile, *.py, *.c

## Requirements

- Python 3.6+ (stdlib only)
