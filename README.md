# crowdMovement

![Seeded evacuation run: 100 people leaving a room around a central obstacle](docs/social-preview.gif)

A force-based (Lagrangian) model of pedestrians evacuating a room, written in Python.

This project reworks and optimizes an old computer science school project.

## What it does

- Simulates each person as a disc with its own mass and velocity, pulled toward the exit.
- Models collisions with other people, walls and polygonal obstacles.
- Measures total evacuation time.
- Sums the contact forces people feel over time, from each other and from walls,
  into a heatmap that locates dangerous congestion zones.
- Renders the simulation live with pygame, then shows the heatmap once everyone has left.

The forces, their values and their sources are in [docs/model.md](docs/model.md).

## Goals of the rework

- Make the code readable: English names, type hints, a clear module structure.
- Speed up the simulation, through optimization.
- Make layouts and obstacles configurable, so setups can be compared.
- Test with pytest.

## References

- Separating Axis Theorem, video: https://www.youtube.com/watch?v=Ap5eBYKlGDo.
  Idea of the wall contact rule behind our model: a disc and a convex polygon
  are apart iff their projections do not overlap on one of the polygon's edge normals
  or on the axis from the disc center to the nearest vertex.
- Christer Ericson, *Real-Time Collision Detection*, Morgan Kaufmann, 2005,
  chapter 5 "Basic Primitive Tests": closest-point computations (5.1).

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
uv run crowdmovement                          # 100 people around a central obstacle
uv run crowdmovement funnel --crowd-size 200  # another layout, another crowd
uv run crowdmovement --seed 42                # replay the crowd of a seed
uv run crowdmovement funnel --runs 20         # 20 seeds without a window, then a summary
uv run crowdmovement --help                   # every option
```

Layouts:

- `central-obstacle`: a wide room with a block between the crowd and the door.
- `empty-room`: a square room with one door and nothing in the way.
- `bottleneck`: a long room with a narrow door.
- `exit-pillar`: an octagonal room with a pillar just in front of the door.
- `two-doors`: a long room with a door at each end.
- `funnel`: walls closing in toward the door.
- `stairwell`: a closed floor whose only way out is a stairwell in the middle.
- `triangle-stairwell`: the same floor with a triangular stairwell, its door on the wide side.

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
