"""The view maps a room of any size onto a surface of any size."""

import pytest

from crowdmovement.view import View

SURFACE_SIZES = [(1920, 1080), (1280, 1024), (500, 500)]
ROOM_SIZES = [(10, 5.625), (10, 30), (30, 10)]


@pytest.mark.parametrize("surface_size", SURFACE_SIZES)
@pytest.mark.parametrize("room_size", ROOM_SIZES)
def test_the_room_is_centered_on_the_surface(
    surface_size: tuple[int, int], room_size: tuple[float, float]
) -> None:
    width, height = surface_size
    view = View.fit(surface_size, room_size)
    left, top = view.to_pixels(0j)
    right, bottom = view.to_pixels(complex(*room_size))
    assert left == pytest.approx(width - right)
    assert top == pytest.approx(height - bottom)


@pytest.mark.parametrize("surface_size", SURFACE_SIZES)
@pytest.mark.parametrize("room_size", ROOM_SIZES)
def test_the_room_fits_inside_the_surface(
    surface_size: tuple[int, int], room_size: tuple[float, float]
) -> None:
    width, height = surface_size
    view = View.fit(surface_size, room_size)
    left, top = view.to_pixels(0j)
    right, bottom = view.to_pixels(complex(*room_size))
    assert 0 <= left < right <= width
    assert 0 <= top < bottom <= height


@pytest.mark.parametrize("surface_size", SURFACE_SIZES)
@pytest.mark.parametrize("room_size", ROOM_SIZES)
def test_the_room_keeps_its_proportions(
    surface_size: tuple[int, int], room_size: tuple[float, float]
) -> None:
    room_width, _ = room_size
    view = View.fit(surface_size, room_size)
    x0, y0 = view.to_pixels(0j)
    x1, y1 = view.to_pixels(complex(room_width, room_width))
    assert x1 - x0 == pytest.approx(y1 - y0)
