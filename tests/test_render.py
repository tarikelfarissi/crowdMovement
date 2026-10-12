"""Drawing works on any surface, without opening a window."""

import pygame

import crowdmovement.render as render
from crowdmovement import layout
from crowdmovement.geometry import Vec
from crowdmovement.person import Person
from crowdmovement.view import View


def pixel(surface: pygame.Surface, point: Vec) -> tuple[int, int, int]:
    x, y = View.fit(surface.get_size(), render.room_size).to_pixels(point)
    r, g, b, _ = surface.get_at((int(x), int(y)))
    return (r, g, b)


def test_the_walls_are_closed_except_at_the_exit() -> None:
    surface = pygame.Surface((1920, 1080))
    width, height = render.room_size
    render.draw_room(surface)

    assert pixel(surface, (width / 2, 0)) == render.black
    assert pixel(surface, (0, height / 2)) == render.black
    assert pixel(surface, (width, height / 2)) == render.black
    assert pixel(surface, ((width - layout.exit_width) / 4, height)) == render.black
    assert pixel(surface, (width / 2, height)) == render.white


def test_a_saturated_person_has_the_full_stress_color() -> None:
    assert render.stress_color(1.0) == (127, 255, 51)


def test_draws_a_person_at_their_position_and_size() -> None:
    surface = pygame.Surface((1920, 1080))
    person = Person((500, 300))

    render.draw_room(surface)
    render.draw_people(surface, [person])

    x, y = person.position
    assert pixel(surface, (x, y)) != render.white
    assert pixel(surface, (x + 0.9 * person.radius, y)) != render.white
    assert pixel(surface, (x + 1.5 * person.radius, y)) == render.white
