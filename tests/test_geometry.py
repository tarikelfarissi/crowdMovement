"""Convex polygons are counter-clockwise vertex rings; a point is inside when left of every edge."""

import pytest

from crowdmovement.geometry import convex_polygon, is_point_in_polygon

SQUARE = convex_polygon([(0, 0), (10, 0), (10, 10), (0, 10)])


def test_edges_close_the_ring() -> None:
    assert SQUARE == [
        ((0, 0), (10, 0)),
        ((10, 0), (10, 10)),
        ((10, 10), (0, 10)),
        ((0, 10), (0, 0)),
    ]


@pytest.mark.parametrize("pt", [(5, 5), (1, 9), (10, 5), (10, 10)])
def test_inside_includes_the_boundary(pt: tuple[float, float]) -> None:
    assert is_point_in_polygon(pt, SQUARE)


@pytest.mark.parametrize("pt", [(15, 5), (5, -1), (11, 11), (-1, 5)])
def test_outside(pt: tuple[float, float]) -> None:
    assert not is_point_in_polygon(pt, SQUARE)


def test_triangle() -> None:
    triangle = convex_polygon([(0, 0), (10, 0), (5, 10)])
    assert is_point_in_polygon((5, 2), triangle)
    assert not is_point_in_polygon((9, 8), triangle)


def test_clockwise_ring_is_rejected() -> None:
    with pytest.raises(ValueError, match="counter-clockwise"):
        convex_polygon([(0, 0), (0, 10), (10, 10), (10, 0)])


def test_concave_ring_is_rejected() -> None:
    with pytest.raises(ValueError, match="convex"):
        convex_polygon([(0, 0), (20, 0), (20, 10), (10, 10), (10, 20), (0, 20)])
