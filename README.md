# crowdMovement

![100 people leaving a room around a central obstacle, then the heatmap of where they were pressed](docs/run.gif)

A crowd evacuating a room, simulated in Python.
Each person is a disc that walks to the nearest door and gets pushed by the people and walls it touches.
The simulation measures how long the room takes to empty, and maps where people were pressed the hardest.

It started in 2020 as my TIPE, a solo research project in French preparatory classes. I have reworked it since, measuring every change:

- **20 times faster with 100 people, 500 times with 10,000**, still in pure Python.
- **Contacts found through neighbour grids.**
  A person is checked against the people and walls nearby, not against everyone.
- **Runs in parallel, one process per core.** A run depends only on its seed and shares nothing.
- **181 tests, type-checked, one dependency**: pygame, for the window.

## Install

Requires [uv](https://docs.astral.sh/uv/), which installs Python 3.12 if it's missing.

```bash
git clone https://github.com/tarikelfarissi/crowdMovement.git
cd crowdMovement
uv sync
```

## Run

```bash
uv run crowdmovement                          # 100 people around a central obstacle
uv run crowdmovement funnel --crowd-size 200  # another layout, another crowd
uv run crowdmovement --seed 42                # replay the crowd of a seed
uv run crowdmovement --help                   # every option
```

The window shows the run live.
People turn from grey to red the longer and harder they are pressed.
The line on top gives the seed, the time and how many people are still inside.

A run is over once everyone has left, or stalled once nobody has left for 10 s.
The window then shows the contact forces people felt, summed over the run:
the redder a cell, the harder and longer people were pressed there.
After a stall, whoever is still inside is outlined over it.

The command exits with 0 when everyone got out, with 1 otherwise.

## Many runs

A single run depends on where people start.
`--runs` runs several seeds without a window, on every core, then sums them up:

```console
$ uv run crowdmovement funnel --runs 20 --seed 0
Seed 0: evacuated in 11.9 s
Seed 1: evacuated in 12.7 s
...
Seed 19: evacuated in 12.27 s
Evacuated: 20 of 20 runs
Evacuation time: 12.54 ± 0.43 s
```

The seeds count up from `--seed`, or from a random one.
The time is the mean and standard deviation over the runs where everyone got out.

## Performance

Cost of one person for one step, over 100 runs of 100 people around the central obstacle, on one core:

| | v0.1.1, the school script | v0.2.0 | v0.3.0 |
|---|---|---|---|
| CPU instructions | 935k | 172k | 48k |
| Time | 54 µs | 9.7 µs | 3.0 µs |

The bigger the crowd, the bigger the gain: v0.1.1 checks every pair of people, v0.3.0 only neighbours.
Time of one step on one core, in the same room enlarged for a bigger crowd (`benchmarks/scaling.py`):

| People | v0.1.1 | v0.3.0 | Gain |
|---|---|---|---|
| 100 | 4.9 ms | 0.24 ms | 20 times |
| 1,000 | 185 ms | 3.0 ms | 60 times |
| 10,000 | 15.7 s | 30 ms | 500 times |

The [releases](https://github.com/tarikelfarissi/crowdMovement/releases) give the method
and what each change gained or cost.

## How it is built

- **Neighbour grids.** People are sorted into squares as wide as the widest body, at each step:
  two people can only touch from the same square or from two squares that touch.
  Walls never move, so each square of the room lists once the walls a body could touch from it.
- **Vectors are complex numbers.** A position is one number, which Python adds and scales in C.
  Dividing a point by the direction of a wall gives how far it is along the wall and away from it.
- **All the forces of a step come from the same state.** They are added up before anyone moves.
- **Runs in parallel, with nothing shared.** A run gets its room, its crowd size and its own
  random generator, and touches no global. So each seed goes to its own process, one per core,
  with no lock, and the results come back in seed order.
- **The simulation does not import the window.** A run can be timed, tested or sent to another process.
- **Pure Python, on purpose.** Every gain comes from the code, not from a faster runtime.

## Layouts

Add your own in `presets.py`: a convex room and convex obstacles, each listed by its corners.

Each picture is one run of 100 people, seed 3.
Left, the crowd once half of it has left, or halfway through the stall, if it stalls;
right, where people were pressed over the whole run.

### `central-obstacle`

A wide room with a block between the crowd and the door.

![the crowd splitting around a block in front of the door](docs/layouts/central-obstacle.png)

### `empty-room`

A square room with one door and nothing in the way.

![the crowd packed in a half-circle at a single door](docs/layouts/empty-room.png)

### `bottleneck`

A long room with a narrow door.

![the crowd blocked for good by an arch at a narrow door](docs/layouts/bottleneck.png)

### `exit-pillar`

An octagonal room with a pillar just in front of the door.

![the crowd flowing around a pillar just in front of the door](docs/layouts/exit-pillar.png)

### `two-doors`

A long room with a door at each end.

![the crowd splitting between two doors at opposite ends](docs/layouts/two-doors.png)

### `funnel`

Walls closing in toward the door.

![the crowd squeezed between walls closing in toward the door](docs/layouts/funnel.png)

### `stairwell`

A closed floor whose only way out is a stairwell in the middle.

![the crowd gathering at the door of a central stairwell](docs/layouts/stairwell.png)

### `triangle-stairwell`

The same floor with a triangular stairwell, its door on the wide side.

![the crowd gathering at the door of a triangular stairwell](docs/layouts/triangle-stairwell.png)

## Model

The forces, their values and their sources are in [docs/model.md](docs/model.md).

Times are not calibrated on real crowds: compare layouts with each other, not with real evacuations.
At a narrow door, people can form an arch pressed against both sides and block it for good.
`bottleneck` stalls in about 4 runs out of 10.

## Development

```bash
uv run pytest               # tests
uv run ruff format --check  # formatting (drop --check to apply)
uv run ruff check           # lint (add --fix for safe autofixes)
uv run mypy                 # type check
./benchmarks/run.sh         # time and CPU instructions of 100 runs (Linux, needs perf)
uv run docs/layouts.py      # redraw the layout pictures of this readme
```

The closest-point computations follow Christer Ericson,
*Real-Time Collision Detection*, Morgan Kaufmann, 2005, section 5.1.

## License

MIT, see [LICENSE](LICENSE).
