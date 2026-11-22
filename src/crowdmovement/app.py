from argparse import ArgumentParser, ArgumentTypeError, Namespace
from random import Random

import pygame

from crowdmovement.presets import PRESETS
from crowdmovement.render import draw_frame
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
    """The layout, crowd size and seed asked on the command line."""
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
    args = parser.parse_args(argv)
    try:
        check_fits(PRESETS[args.layout], args.crowd_size)
    except ValueError as error:
        parser.error(str(error))
    return args


def main() -> int:
    args = parse_args()
    seed = Random().getrandbits(32) if args.seed is None else args.seed
    print(f"Seed: {seed}")
    simulation = Simulation.start(PRESETS[args.layout], args.crowd_size, Random(seed))
    pygame.init()
    window = pygame.display.set_mode((0, 0), pygame.RESIZABLE)
    pygame.display.set_caption("crowdMovement")
    clock = pygame.time.Clock()
    fps = int(1 / Simulation.DT)
    while not any(event.type == pygame.QUIT for event in pygame.event.get()):
        draw_frame(window, simulation)
        if not simulation.is_over:
            simulation.step()
        pygame.display.update()
        clock.tick(fps)
    elapsed = simulation.steps * Simulation.DT
    if simulation.people:
        print(f"{len(simulation.people)} people still inside after {elapsed:g} s")
    else:
        print(f"Evacuation time: {elapsed:g} s")
    pygame.quit()
    return 1 if simulation.people else 0


if __name__ == "__main__":
    raise SystemExit(main())
