"""Drawing works on any surface, without opening a window."""

import random

import pygame

import crowdmovement.app as app
import crowdmovement.simulation as sim
from crowdmovement.parameters import room_height, room_width


def test_draws_room_and_people_on_an_offscreen_surface() -> None:
    surface = pygame.Surface((app.screen_width, app.screen_height))
    random.seed(0)
    person = sim.place_people()[0]

    app.draw_room(surface)
    app.draw_people(surface, [person])

    x, y = person.position
    center = (
        int(x * app.screen_width * 6 / 8 / room_width + app.screen_width / 8),
        int(y * (app.screen_height * 6 / 8) / room_height + app.screen_height / 8),
    )
    assert surface.get_at((0, 0))[:3] == app.white
    assert surface.get_at(center)[:3] == app.stress_color(person.stress)
