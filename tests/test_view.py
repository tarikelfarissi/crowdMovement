"""The view maps the room onto a surface of any size."""

import pytest

from crowdmovement import parameters as params
from crowdmovement.view import View

SURFACE_SIZES = [(1920, 1080), (1280, 1024), (500, 500)]


@pytest.mark.parametrize("size", SURFACE_SIZES)
def test_the_room_is_centered_on_the_surface(size: tuple[int, int]) -> None:
    width, height = size
    view = View.fit(size)
    left, top = view.to_screen((0, 0))
    right, bottom = view.to_screen((params.room_width, params.room_height))
    assert left == pytest.approx(width - right)
    assert top == pytest.approx(height - bottom)


@pytest.mark.parametrize("size", SURFACE_SIZES)
def test_the_room_fits_inside_the_surface(
    size: tuple[int, int], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(params, "room_height", 3 * params.room_width)
    width, height = size
    view = View.fit(size)
    left, top = view.to_screen((0, 0))
    right, bottom = view.to_screen((params.room_width, params.room_height))
    assert 0 <= left < right <= width
    assert 0 <= top < bottom <= height


@pytest.mark.parametrize("size", SURFACE_SIZES)
def test_the_room_keeps_its_proportions(size: tuple[int, int]) -> None:
    view = View.fit(size)
    x0, y0 = view.to_screen((0, 0))
    x1, y1 = view.to_screen((params.room_width, params.room_width))
    assert x1 - x0 == pytest.approx(y1 - y0)
