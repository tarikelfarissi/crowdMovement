"""Draw the picture of every layout shown in the readme, into docs/layouts/.

Each picture puts side by side the crowd once half of it has left, or halfway through the stall,
if it stalls, and the heatmap of the run. The hall shows a bigger crowd, after 10 s.
It takes about 7 minutes, nearly all for the hall.
Run with `uv run docs/layouts.py`; no window opens.
"""

from pathlib import Path
from random import Random

import pygame

from crowdmovement.heatmap import Heatmap
from crowdmovement.presets import PRESETS
from crowdmovement.render import BLACK, WHITE, draw_frame, font
from crowdmovement.simulation import Simulation, outcome

CROWD_SIZE = 100
HALL_CROWD_SIZE = 10_000  # 100 people would hardly show in a room 106 m wide
HALL_TIME = 10  # s, when the crowd forms a half-circle at the door
SEED = 0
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


def run_until_half_gone(simulation: Simulation, heatmap: Heatmap) -> None:
    """Step until half the people inside have left, or the run is halfway through its stall."""
    half = len(simulation.people) / 2
    while len(simulation.people) > half and simulation.elapsed < halfway_through_stall(simulation):
        simulation.step(heatmap.record)


def panel(simulation: Simulation, heatmap: Heatmap, caption: str) -> pygame.Surface:
    """The simulation as it stands, the caption just above the room, cropped."""
    surface = pygame.Surface(PANEL)
    view = draw_frame(surface, simulation, heatmap)
    text = font(LABEL_PX).render(caption, True, BLACK)
    left = (surface.get_width() - text.get_width()) / 2
    surface.blit(text, (left, view.top - text.get_height() - PADDING))
    return cropped(surface)


def cropped(surface: pygame.Surface) -> pygame.Surface:
    """The surface cut down to what is drawn on it, with PADDING around."""
    surface.set_colorkey(WHITE)
    drawn = surface.get_bounding_rect().inflate(2 * PADDING, 2 * PADDING)
    surface.set_colorkey(None)
    return surface.subsurface(drawn.clip(surface.get_rect())).copy()


def side_by_side(left: pygame.Surface, right: pygame.Surface) -> pygame.Surface:
    """Both surfaces in a row, GAP apart, top-aligned on white."""
    width = left.get_width() + GAP + right.get_width()
    both = pygame.Surface((width, max(left.get_height(), right.get_height())))
    both.fill(WHITE)
    both.blit(left, (0, 0))
    both.blit(right, (left.get_width() + GAP, 0))
    return both


def main() -> None:
    pygame.font.init()
    OUTPUT.mkdir(exist_ok=True)
    for name, layout in PRESETS.items():
        crowd_size = HALL_CROWD_SIZE if name == "hall" else CROWD_SIZE
        simulation = Simulation.start(layout, crowd_size, Random(SEED))
        heatmap = Heatmap.empty(layout.width, layout.height)
        if name == "hall":
            while simulation.elapsed < HALL_TIME:
                simulation.step(heatmap.record)
        else:
            run_until_half_gone(simulation, heatmap)
        inside = len(simulation.people)
        caption = f"After {simulation.elapsed:.1f} s, {inside} still inside"
        crowd = panel(simulation, heatmap, caption)
        simulation.run(heatmap.record)
        heat = panel(simulation, heatmap, outcome(simulation).capitalize())
        path = OUTPUT / f"{name}.png"
        pygame.image.save(side_by_side(crowd, heat), path)
        print(f"{path}: {outcome(simulation)}")
    pygame.quit()


if __name__ == "__main__":
    main()
