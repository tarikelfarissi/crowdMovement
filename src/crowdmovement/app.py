from argparse import ArgumentParser, ArgumentTypeError, Namespace
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from random import Random
from statistics import mean, stdev

import pygame

from crowdmovement.contact import ignore
from crowdmovement.geometry import area
from crowdmovement.heatmap import Heatmap
from crowdmovement.layout import Layout
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.render import draw_frame, draw_status
from crowdmovement.simulation import Simulation, outcome

FULL_DENSITY = 1 / (2 * Person.RADIUS_MEAN) ** 2  # people/m², side by side in rows
MAX_DENSITY = 7  # people/m², very dangerous in real crowds: people are compressed together
VANISH_TIME = 0.5  # s, for a person who left to disappear


def positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise ArgumentTypeError(f"must be at least 1, not {value}")
    return value


def non_negative_int(text: str) -> int:
    value = int(text)
    if value < 0:
        raise ArgumentTypeError(f"must be at least 0, not {value}")
    return value


def crowd_at(layout: Layout, density: float) -> int:
    """How many people the free floor holds at this density (people/m²)."""
    floor = area(layout.room) - sum(area(obstacle) for obstacle in layout.obstacles)
    return int(density * floor)


def parse_args(argv: list[str] | None = None) -> Namespace:
    """The layout, crowd size, seed and number of runs asked on the command line."""
    parser = ArgumentParser(prog="crowdmovement", description="Watch a crowd evacuate a room.")
    parser.add_argument(
        "layout",
        nargs="?",
        default="central-obstacle",
        choices=PRESETS,
        metavar="layout",
        help=f"room to evacuate (default: central-obstacle): {', '.join(PRESETS)}",
    )
    parser.add_argument(
        "--crowd-size",
        type=positive_int,
        metavar="N",
        help=f"number of people, cut to {MAX_DENSITY} per m² (default: {FULL_DENSITY:g} per m²)",
    )
    parser.add_argument(
        "--seed",
        type=non_negative_int,
        metavar="N",
        help="seed of the random crowd (default: drawn at random and printed)",
    )
    parser.add_argument(
        "--runs",
        type=positive_int,
        metavar="N",
        help="run N seeds without a window, counting up from the seed, and print their results",
    )
    args = parser.parse_args(argv)
    layout = PRESETS[args.layout]
    most = crowd_at(layout, MAX_DENSITY)
    if args.crowd_size is None:
        args.crowd_size = crowd_at(layout, FULL_DENSITY)
    elif args.crowd_size > most:
        print(f"{args.crowd_size} people don't fit in {args.layout}: cut to {most}")
        args.crowd_size = most
    return args


def status(simulation: Simulation, seed: int) -> list[str]:
    """What the window says about the run, line by line."""
    if simulation.is_over:
        return [
            f"Seed {seed} · {outcome(simulation)}",
            "The brighter, the more people were pressed",
        ]
    return [f"Seed {seed} · {simulation.elapsed:.1f} s · {len(simulation.people)} inside"]


def window_closed() -> bool:
    return any(event.type == pygame.QUIT for event in pygame.event.get())


def walk_away(leaving: list[Person]) -> list[Person]:
    """Move and shrink the people who left, and return those still visible."""
    for person in leaving:
        person.move(Simulation.DT)
        person.radius -= Person.RADIUS_MEAN * Simulation.DT / VANISH_TIME
    return [person for person in leaving if person.radius > 0]


def watch(layout: Layout, crowd_size: int, seed: int) -> int:
    """Show one run in a window, then its heatmap; 0 once everyone has left, else 1.

    The result is printed as soon as the run ends, or when the window is closed before.
    """
    print(f"Seed: {seed}")
    simulation = Simulation.start(layout, crowd_size, Random(seed))
    heatmap = Heatmap.empty(layout.width, layout.height)
    pygame.init()
    window = pygame.display.set_mode((0, 0), pygame.RESIZABLE)
    pygame.display.set_caption("crowdMovement")
    clock = pygame.time.Clock()
    fps = int(1 / Simulation.DT)
    leaving: list[Person] = []
    while not simulation.is_over and not window_closed():
        draw_frame(window, simulation, heatmap, crowd_size, leaving)
        draw_status(window, status(simulation, seed))
        just_left = simulation.step(heatmap.record)
        leaving = walk_away(leaving) + just_left
        pygame.display.update()
        clock.tick(fps)
    print(f"Result: {outcome(simulation)}")
    drawn_size: tuple[int, int] | None = None
    while simulation.is_over and not window_closed():
        if window.get_size() != drawn_size:
            draw_frame(window, simulation, heatmap, crowd_size)
            draw_status(window, status(simulation, seed))
            drawn_size = window.get_size()
        pygame.display.update()
        clock.tick(fps)
    pygame.quit()
    return 1 if simulation.people else 0


def evacuate(layout: Layout, crowd_size: int, seed: int) -> Simulation:
    """The finished run of a seed."""
    simulation = Simulation.start(layout, crowd_size, Random(seed))
    simulation.run(ignore)
    return simulation


def run_seeds(layout: Layout, crowd_size: int, seeds: range) -> int:
    """Run the seeds without a window, one process per core, printing each result in seed order.

    Returns 0 if every run was evacuated, else 1.
    """
    times: list[float] = []
    with ProcessPoolExecutor() as pool:
        runs = pool.map(partial(evacuate, layout, crowd_size), seeds)
        for seed, simulation in zip(seeds, runs, strict=True):
            print(f"Seed {seed}: {outcome(simulation)}")
            if not simulation.people:
                times.append(simulation.last_exit)
    print(f"Evacuated: {len(times)} of {len(seeds)} runs")
    if len(times) > 1:
        print(f"Evacuation time: {mean(times):.2f} ± {stdev(times):.2f} s")
    return 0 if len(times) == len(seeds) else 1


def main() -> int:
    args = parse_args()
    layout = PRESETS[args.layout]
    seed = Random().getrandbits(32) if args.seed is None else args.seed
    if args.runs is None:
        return watch(layout, args.crowd_size, seed)
    return run_seeds(layout, args.crowd_size, range(seed, seed + args.runs))


if __name__ == "__main__":
    raise SystemExit(main())
