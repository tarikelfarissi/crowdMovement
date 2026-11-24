from argparse import ArgumentParser, ArgumentTypeError, Namespace
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from random import Random
from statistics import mean, stdev

import pygame

from crowdmovement.layout import Layout
from crowdmovement.presets import PRESETS
from crowdmovement.render import draw_frame, draw_status
from crowdmovement.simulation import Simulation, check_fits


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
        default=100,
        metavar="N",
        help="number of people (default: 100)",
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
    try:
        check_fits(PRESETS[args.layout], args.crowd_size)
    except ValueError as error:
        parser.error(str(error))
    return args


def outcome(simulation: Simulation) -> str:
    """How the run ended, or where it stands if it was stopped before its end."""
    inside = len(simulation.people)
    if not inside:
        return f"evacuated in {simulation.last_exit:g} s"
    if simulation.is_over:
        return f"stalled with {inside} still inside, none left since {simulation.last_exit:g} s"
    return f"stopped at {simulation.elapsed:g} s with {inside} still inside"


def status(simulation: Simulation, seed: int) -> list[str]:
    """What the window says about the run, line by line."""
    if simulation.is_over:
        return [f"Seed {seed} · {outcome(simulation)}", "Red: where people were pressed the most"]
    return [f"Seed {seed} · {simulation.elapsed:.1f} s · {len(simulation.people)} inside"]


def window_closed() -> bool:
    return any(event.type == pygame.QUIT for event in pygame.event.get())


def watch(layout: Layout, crowd_size: int, seed: int) -> int:
    """Show one run in a window, then its heatmap; 0 once everyone has left, else 1.

    The result is printed as soon as the run ends, or when the window is closed before.
    """
    print(f"Seed: {seed}")
    simulation = Simulation.start(layout, crowd_size, Random(seed))
    pygame.init()
    window = pygame.display.set_mode((0, 0), pygame.RESIZABLE)
    pygame.display.set_caption("crowdMovement")
    clock = pygame.time.Clock()
    fps = int(1 / Simulation.DT)
    while not simulation.is_over and not window_closed():
        draw_frame(window, simulation)
        draw_status(window, status(simulation, seed))
        simulation.step()
        pygame.display.update()
        clock.tick(fps)
    print(f"Result: {outcome(simulation)}")
    while simulation.is_over and not window_closed():
        draw_frame(window, simulation)
        draw_status(window, status(simulation, seed))
        pygame.display.update()
        clock.tick(fps)
    pygame.quit()
    return 1 if simulation.people else 0


def evacuate(layout: Layout, crowd_size: int, seed: int) -> Simulation:
    """The finished run of a seed."""
    simulation = Simulation.start(layout, crowd_size, Random(seed))
    simulation.run()
    return simulation


def run_seeds(layout: Layout, crowd_size: int, seeds: range) -> int:
    """Run the seeds without a window, one process per core, printing each result in seed order.

    Returns 0 if every run was evacuated, else 1.
    """
    times = []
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
