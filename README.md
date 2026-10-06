# crowdMovement

![Seeded evacuation run: 100 people leaving a room around a central obstacle](docs/social-preview.gif)

A force-based (Lagrangian) model of pedestrians evacuating a room, written in Python.

This project reworks and optimizes an old computer science school project.

## What it does

- Simulates each person as a disc with its own mass and velocity, pulled toward the exit.
- Models collisions with other people, walls and polygonal obstacles.
- Measures total evacuation time.
- Counts collisions on a grid to locate dangerous congestion zones.
- Renders the simulation live with pygame.

## Goals of the rework

- Make the code readable: English names, type hints, a clear module structure.
- Speed up the simulation, through optimization.
- Make layouts and obstacles configurable, so setups can be compared.
- Test with pytest.

## Setup

Requires [uv](https://docs.astral.sh/uv/). uv installs Python 3.12 itself if it's missing.

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh   # install uv
git clone git@github.com:tarikelfarissi/crowdMovement.git
cd crowdMovement
uv sync                                           # create .venv and install locked deps
```

## Run

```bash
uv run crowdmovement
```

## Checks

```bash
uv run pytest               # tests
uv run ruff format --check  # formatting (drop --check to apply)
uv run ruff check           # lint (add --fix for safe autofixes)
uv run mypy                 # type check
```

All at once:

```bash
uv run ruff format --check && uv run ruff check && uv run mypy && uv run pytest
```

Regenerate the golden baseline (only when a physics change is intended):

```bash
UPDATE_GOLDEN=1 uv run pytest
```
