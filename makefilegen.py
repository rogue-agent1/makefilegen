#!/usr/bin/env python3
"""makefilegen - Generate Makefiles for common project types. Zero deps."""
import sys, os, json

TEMPLATES = {
    "python": """
.PHONY: install test lint format clean run

install:
\tpip install -r requirements.txt

install-dev:
\tpip install -r requirements-dev.txt

test:
\tpytest -v

lint:
\truff check .

format:
\truff format .

clean:
\tfind . -type d -name __pycache__ -exec rm -rf {{}} + 2>/dev/null || true
\tfind . -type f -name '*.pyc' -delete 2>/dev/null || true
\trm -rf .pytest_cache .ruff_cache dist build *.egg-info

run:
\tpython main.py
""",
    "node": """
.PHONY: install test lint build clean dev

install:
\tnpm install

dev:
\tnpm run dev

build:
\tnpm run build

test:
\tnpm test

lint:
\tnpm run lint

clean:
\trm -rf node_modules dist build .cache

deploy:
\tnpm run build && echo "Deploy step here"
""",
    "go": """
BINARY := $(shell basename $(CURDIR))

.PHONY: build test lint clean run

build:
\tgo build -o $(BINARY) .

run: build
\t./$(BINARY)

test:
\tgo test -v ./...

lint:
\tgolangci-lint run

clean:
\trm -f $(BINARY)
\tgo clean

fmt:
\tgofmt -w .
""",
    "rust": """
.PHONY: build test lint clean run release

build:
\tcargo build

release:
\tcargo build --release

run:
\tcargo run

test:
\tcargo test

lint:
\tcargo clippy

fmt:
\tcargo fmt

clean:
\tcargo clean
""",
    "c": """
CC := gcc
CFLAGS := -Wall -Wextra -O2
SRC := $(wildcard *.c)
OBJ := $(SRC:.c=.o)
TARGET := main

.PHONY: all clean

all: $(TARGET)

$(TARGET): $(OBJ)
\t$(CC) $(CFLAGS) -o $@ $^

%.o: %.c
\t$(CC) $(CFLAGS) -c $< -o $@

clean:
\trm -f $(OBJ) $(TARGET)

run: $(TARGET)
\t./$(TARGET)
""",
    "docker": """
IMAGE := $(shell basename $(CURDIR))
TAG := latest

.PHONY: build run stop clean push

build:
\tdocker build -t $(IMAGE):$(TAG) .

run:
\tdocker run --rm -it $(IMAGE):$(TAG)

stop:
\tdocker stop $(IMAGE) 2>/dev/null || true

clean:
\tdocker rmi $(IMAGE):$(TAG) 2>/dev/null || true

push:
\tdocker push $(IMAGE):$(TAG)

shell:
\tdocker run --rm -it $(IMAGE):$(TAG) /bin/sh
""",
    "generic": """
.PHONY: help clean test

help:
\t@echo "Available targets:"
\t@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \\
\t\tawk 'BEGIN {{FS = ":.*?## "}}; {{printf "  %-15s %s\\n", $$1, $$2}}'

test: ## Run tests
\t@echo "No tests configured"

clean: ## Clean build artifacts
\t@echo "No clean configured"

build: ## Build project
\t@echo "No build configured"
""",
}

def detect_type(root):
    files = os.listdir(root)
    if "package.json" in files: return "node"
    if "Cargo.toml" in files: return "rust"
    if "go.mod" in files: return "go"
    if "Dockerfile" in files: return "docker"
    if any(f.endswith(".py") for f in files): return "python"
    if any(f.endswith(".c") for f in files): return "c"
    return "generic"

def cmd_generate(args):
    template = None
    force = "--force" in args
    args = [a for a in args if not a.startswith("-")]
    
    if args:
        template = args[0].lower()
    else:
        template = detect_type(".")
        print(f"Auto-detected: {template}")
    
    if template not in TEMPLATES:
        print(f"❌ Unknown: {template}. Available: {', '.join(sorted(TEMPLATES))}"); sys.exit(1)
    
    if os.path.exists("Makefile") and not force:
        print("⚠️ Makefile exists. Use --force to overwrite."); sys.exit(1)
    
    with open("Makefile", "w") as f:
        f.write(TEMPLATES[template].lstrip())
    print(f"✅ Generated Makefile ({template})")

def cmd_list(args):
    print("Available templates:")
    for t in sorted(TEMPLATES):
        targets = [l.split(":")[0] for l in TEMPLATES[t].splitlines() if ":" in l and not l.startswith("\t") and not l.startswith("#") and not l.startswith(".")]
        print(f"  • {t}: {', '.join(targets[:6])}")

CMDS = {"generate": cmd_generate, "gen": cmd_generate, "list": cmd_list, "ls": cmd_list}

if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h","--help"):
        print("makefilegen - Generate Makefiles for common project types")
        print("Commands: generate [type] [--force], list")
        print(f"Types: {', '.join(sorted(TEMPLATES))}")
        sys.exit(0)
    cmd = args[0]
    if cmd not in CMDS: print(f"Unknown: {cmd}"); sys.exit(1)
    CMDS[cmd](args[1:])
