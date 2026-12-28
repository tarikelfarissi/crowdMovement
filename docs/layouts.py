"""Draw the picture of every layout shown in the readme, into docs/layouts/.

Each picture puts side by side a full room once half the crowd has left, or halfway through the
stall, if it stalls, and the heatmap of the run. The hall takes nearly all the time.
Run with `uv run docs/layouts.py`; no window opens.
"""

from collections.abc import Sequence
from pathlib import Path
from random import Random

import pygame

from crowdmovement.app import FULL_DENSITY, crowd_at, walk_away
from crowdmovement.heatmap import Heatmap
from crowdmovement.person import Person
from crowdmovement.presets import PRESETS
from crowdmovement.render import BACKGROUND, FOREGROUND, draw_frame, font
from crowdmovement.simulation import Simulation, outcome

SEED = 3  # bottleneck stalls on this one, as in 7 runs out of 10
PANEL = (600, 400)  # px
LABEL_PX = 30  # text height
PADDING = 16  # px, kept around what is drawn
GAP = 48  # px, between the two panels
OUTPUT = Path(__file__).parent / "layouts"


def halfway_through_stall(simulation: Simulation) -> float:
    """When the run would be halfway through its stall (s).

    The deadline moves back with every exit, so this has to be asked again after each step.
    """
    return simulation.deadline - simulation.stall_time / 2


def run_until_half_gone(simulation: Simulation, heatmap: Heatmap) -> list[Person]:
    """Step until half the people inside have left, or the run is halfway through its stall.

    Returns the people who left and are still visible.
    """
    half = len(simulation.people) / 2
    leaving: list[Person] = []
    while len(simulation.people) > half and simulation.elapsed < halfway_through_stall(simulation):
        just_left = simulation.step(heatmap.record)
        leaving = walk_away(leaving) + just_left
    return leaving


def panel(
    simulation: Simulation,
    heatmap: Heatmap,
    crowd_size: int,
    caption: str,
    leaving: Sequence[Person] = (),
) -> pygame.Surface:
    """The simulation as it stands, the caption just above the room, cropped."""
    surface = pygame.Surface(PANEL)
    view = draw_frame(surface, simulation, heatmap, crowd_size, leaving)
    text = font(LABEL_PX).render(caption, True, FOREGROUND)
    left = (surface.get_width() - text.get_width()) / 2
    surface.blit(text, (left, view.top - text.get_height() - PADDING))
    return cropped(surface)


def cropped(surface: pygame.Surface) -> pygame.Surface:
    """The surface cut down to what is drawn on it, with PADDING around."""
    surface.set_colorkey(BACKGROUND)
    drawn = surface.get_bounding_rect().inflate(2 * PADDING, 2 * PADDING)
    surface.set_colorkey(None)
    return surface.subsurface(drawn.clip(surface.get_rect())).copy()


def side_by_side(left: pygame.Surface, right: pygame.Surface) -> pygame.Surface:
    """Both surfaces in a row, GAP apart, top-aligned."""
    width = left.get_width() + GAP + right.get_width()
    both = pygame.Surface((width, max(left.get_height(), right.get_height())))
    both.fill(BACKGROUND)
    both.blit(left, (0, 0))
    both.blit(right, (left.get_width() + GAP, 0))
    return both


def main() -> None:
    pygame.font.init()
    OUTPUT.mkdir(exist_ok=True)
    for name, layout in PRESETS.items():
        crowd_size = crowd_at(layout, FULL_DENSITY)
        simulation = Simulation.start(layout, crowd_size, Random(SEED))
        heatmap = Heatmap.empty(layout.width, layout.height)
        leaving = run_until_half_gone(simulation, heatmap)
        inside = len(simulation.people)
        caption = f"After {simulation.elapsed:.1f} s, {inside} still inside"
        crowd = panel(simulation, heatmap, crowd_size, caption, leaving)
        simulation.run(heatmap.record)
        heat = panel(simulation, heatmap, crowd_size, outcome(simulation).capitalize())
        path = OUTPUT / f"{name}.png"
        pygame.image.save(side_by_side(crowd, heat), path)
        print(f"{path}: {outcome(simulation)}")
    pygame.quit()


if __name__ == "__main__":
    main()
