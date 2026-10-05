# crowdMovement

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
uv run Programme_final_essai.py
```

## Test

```bash
uv run pytest
```
