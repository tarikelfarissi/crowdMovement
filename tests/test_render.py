"""Drawing works on any surface, without opening a window."""

import random

import pygame

import crowdmovement.render as render
import crowdmovement.simulation as sim
from crowdmovement.view import View


def test_draws_room_and_people_on_an_offscreen_surface() -> None:
    surface = pygame.Surface((1920, 1080))
    random.seed(0)
    person = sim.place_people()[0]

    render.draw_room(surface)
    render.draw_people(surface, [person])

    x, y = View.fit(surface.get_size()).to_screen(person.position)
    assert surface.get_at((0, 0))[:3] == render.white
    assert surface.get_at((int(x), int(y)))[:3] == render.stress_color(person.stress)
