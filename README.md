# Pixel Entity Forge

An agent skill for designing, drawing, animating, exporting, and reviewing game-ready pixel-art characters, creatures, equipment, and combat animations.

The bundled skill is **v3.6 — Active Staff Combat Lab**. It includes Python/Pillow tools, editable JSON recipes, reference guides, and PNG/GIF benchmarks.

![Active staff combat comparison](assets/benchmark-v36/staff-compare.png)

## Install

Clone this repository into your agent's skills directory. The repository root contains `SKILL.md`.

For Claude Code:

```sh
git clone https://github.com/dungprovaidai/pixel-entity-forge.git ~/.claude/skills/pixel-entity-forge
```

For OpenCode:

```sh
git clone https://github.com/dungprovaidai/pixel-entity-forge.git ~/.config/opencode/skills/pixel-entity-forge
```

Read [SKILL.md](SKILL.md) for the workflow and links to task-specific references.

## Requirements

- Python 3.10 or newer.
- Pillow 9.1 or newer for the bundled Python tools.
- The bundled tools do not require a GPU, paid API, or network access.

Install the Python dependency, preferably in a virtual environment:

```sh
python -m pip install "Pillow>=9.1"
```

## Quick start

Run these commands from the repository root. Replace `../pixel-art-output` with your project's output directory.

```sh
python scripts/make_benchmark_v2.py --out ../pixel-art-output/benchmark
python scripts/audit.py ../pixel-art-output/benchmark/manifest.json --source-root .
python scripts/class_combat.py --out ../pixel-art-output/class-studies
```

The repository also includes self-tests. For example:

```sh
python scripts/selftest.py
python scripts/selftest_classes.py
python scripts/selftest_staff.py
```

## Contents

- `SKILL.md` — skill metadata, workflow, and review requirements.
- `scripts/` — sprite rendering, animation, audit, and self-test tools.
- `references/` — art direction, characters, creatures, equipment, and combat guides.
- `assets/` — palettes, editable recipes, benchmark images, sprite sheets, and animations.
- `agents/` — agent interface metadata.

## Scope

Some newer combat benchmarks are east-facing studies, rather than complete four-direction production sets. Check the relevant reference guide before adapting a benchmark for a game.

Technical checks validate specific export and motion contracts; review the rendered sprites and animations separately for visual quality.
