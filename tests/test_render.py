"""Drawing works on any surface, without opening a window."""

import random

import pygame

import crowdmovement.render as render
import crowdmovement.simulation as sim
from crowdmovement import parameters as params


def test_draws_room_and_people_on_an_offscreen_surface() -> None:
    surface = pygame.Surface((render.screen_width, render.screen_height))
    random.seed(0)
    person = sim.place_people()[0]

    render.draw_room(surface)
    render.draw_people(surface, [person])

    x, y = person.position
    center = (
        int(x * render.screen_width * 6 / 8 / params.room_width + render.screen_width / 8),
        int(y * (render.screen_height * 6 / 8) / params.room_height + render.screen_height / 8),
    )
    assert surface.get_at((0, 0))[:3] == render.white
    assert surface.get_at(center)[:3] == render.stress_color(person.stress)
