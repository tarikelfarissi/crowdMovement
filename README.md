# crowdMovement

![100 people leaving a room around a central obstacle, then the heatmap of where they were pressed](docs/run.gif)

A crowd evacuating a room, simulated in Python.
Each person is a disc that walks to the nearest door and gets pushed by the people and walls it touches.
The simulation measures how long the room takes to empty, and maps where people were pressed the hardest.

It started in 2020 as my TIPE, a solo research project in French preparatory classes. I have reworked it since, measuring every change:

- **1,000 times faster with 10,000 people, 36 times with 100**, still in pure Python.
- **Contacts found through neighbour grids**, people are checked against people and walls nearby, not against everyone.
- **187 tests, type-checked, one dependency**: pygame, for the window.

## Install

Requires [uv](https://docs.astral.sh/uv/), which installs Python 3.12 if it's missing.

```bash
git clone https://github.com/tarikelfarissi/crowdMovement.git
cd crowdMovement
uv sync
```

## Run

```bash
uv run crowdmovement                          # central obstacle full
uv run crowdmovement funnel --crowd-size 200  # funnel layout with 200 people
uv run crowdmovement --seed 42                # replay the crowd of a seed
uv run crowdmovement --help                   # every option
```

A room is full at 4 people per m² of free floor. `--crowd-size` goes up to 7 people per m², a very dangerous density in real crowds.

The window shows the run live. People turn from blue to red, then yellow and white, the harder they are pressed.
The line on top gives the seed, the time and how many people are still inside.

A run is over once everyone has left, or stalled once nobody has left for 10 s.
The window then shows the contact forces people felt: the brighter a cell, the harder people were pressed there.
People still inside after a stall are outlined.

The command exits with 0 when everyone got out, with 1 otherwise.

## Many runs

A single run depends on where people start.
`--runs` runs several seeds without a window, on every core, then sums them up:

```console
$ uv run crowdmovement funnel --runs 20 --seed 0
Seed 0: evacuated in 19.3 s
Seed 1: evacuated in 19.8 s
...
Seed 19: evacuated in 19.85 s
Evacuated: 20 of 20 runs
Evacuation time: 19.67 ± 0.37 s
```

The seeds count up from `--seed`, or from a random one.
The time is the mean and standard deviation over the runs where everyone got out.

## Performance

Time to compute a whole evacuation, on one core (Filling the room is not counted, because v0.1.1 does not always place everyone).

| People | v0.1.1, the school script | v0.3.0 | Gain |
|---|---|---|---|
| 100, in `central-obstacle` | 4.9 s | 0.135 s | 36 times |
| 10,000, in `hall` | 117 h | 7 min | 1,000 times |

The bigger the crowd, the bigger the gain: v0.1.1 checks every pair of people, v0.3.0 only neighbours.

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

Each picture is one run of a full room, seed 3.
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

### `hall`

A hall 106 m wide with a single 4 m door, for 22,000 people.

![22,000 people packed in a half-circle at the single door of a hall](docs/layouts/hall.png)

## Model

The forces, their values and their sources are in [docs/model.md](docs/model.md).

Times are not calibrated on real crowds: compare layouts with each other, not with real evacuations.
At a narrow door, people can form an arch pressed against both sides and block it for good.
A full `bottleneck` stalls in about 7 runs out of 10.

## Development

```bash
uv run pytest                   # tests
uv run ruff format --check      # formatting (drop --check to apply)
uv run ruff check               # lint (add --fix for safe autofixes)
uv run mypy                     # type check
uv run benchmarks/benchmark.py  # time and CPU instructions of an evacuation
uv run docs/layouts.py          # redraw the layout pictures of this readme
```

The closest-point computations follow Christer Ericson,
*Real-Time Collision Detection*, Morgan Kaufmann, 2005, section 5.1.

## License

MIT, see [LICENSE](LICENSE).
