"""Convex polygons are oriented vertex rings; the normal of each edge is on its right."""

import pytest

from crowdmovement.geometry import (
    Edge,
    Polygon,
    area,
    bounding_box,
    closest_point,
    convex_polygon,
    distance,
    is_point_in_polygon,
    nearest_edge,
    signed_distance,
    translate,
)

SQUARE = convex_polygon([(0, 0), (10, 0), (10, 10), (0, 10)])
OCTAGON = convex_polygon(
    [
        (30, 10),
        (40, 10),
        (50, 20),
        (50, 30),
        (40, 40),
        (34, 40),
        (32, 40),
        (30, 40),
        (20, 30),
        (20, 20),
    ]
)


def ends(edge: Edge) -> tuple[complex, complex]:
    return edge.start, edge.start + edge.length * edge.direction


def segments(polygon: Polygon) -> list[tuple[complex, complex]]:
    return [ends(wall) for wall in polygon.walls]


def doorways(polygon: Polygon) -> list[tuple[complex, complex]]:
    return [ends(door) for door in polygon.doors]


def test_two_aligned_vertices_make_a_door() -> None:
    room = convex_polygon([(0, 0), (4, 0), (6, 0), (10, 0), (10, 10), (0, 10)])
    assert segments(room) == [
        (0j, 4 + 0j),
        (6 + 0j, 10 + 0j),
        (10 + 0j, 10 + 10j),
        (10 + 10j, 10j),
        (10j, 0j),
    ]
    assert doorways(room) == [(4 + 0j, 6 + 0j)]
    assert room.walls[0].normal == room.walls[1].normal == room.doors[0].normal


def test_four_aligned_vertices_make_two_doors() -> None:
    room = convex_polygon([(0, 0), (2, 0), (3, 0), (7, 0), (8, 0), (10, 0), (10, 10), (0, 10)])
    assert doorways(room) == [(2 + 0j, 3 + 0j), (7 + 0j, 8 + 0j)]
    assert segments(room)[:3] == [(0j, 2 + 0j), (3 + 0j, 7 + 0j), (8 + 0j, 10 + 0j)]


@pytest.mark.parametrize(
    "vertices",
    [
        [(0, 0), (5, 0), (10, 0), (10, 10), (0, 10)],
        [(0, 0), (3, 0), (5, 0), (7, 0), (10, 0), (10, 10), (0, 10)],
    ],
)
def test_unpaired_aligned_vertices_are_rejected(vertices: list[tuple[float, float]]) -> None:
    with pytest.raises(ValueError, match="pair into doors"):
        convex_polygon(vertices)


def test_zero_length_edge_is_rejected() -> None:
    with pytest.raises(ValueError, match="zero-length"):
        convex_polygon([(0, 0), (10, 0), (10, 0), (10, 10), (0, 10)])


def test_fully_aligned_ring_is_rejected() -> None:
    with pytest.raises(ValueError, match="corners"):
        convex_polygon([(0, 0), (5, 0), (10, 0)])


def test_normal_points_outward() -> None:
    assert SQUARE.walls[0].normal == -1j
    assert SQUARE.walls[1].normal == 1 + 0j


def test_signed_distance_is_positive_outside() -> None:
    bottom = Edge.between(0j, 10 + 0j)
    assert signed_distance(5 - 3j, bottom) == 3
    assert signed_distance(5 + 4j, bottom) == -4
    assert signed_distance(42 + 0j, bottom) == 0


def test_closest_point_is_clamped_to_the_wall() -> None:
    bottom = Edge.between(0j, 10 + 0j)
    assert closest_point(4 - 3j, bottom) == 4 + 0j
    assert closest_point(-5 + 2j, bottom) == 0j
    assert closest_point(12 + 2j, bottom) == 10 + 0j


def test_closest_point_keeps_its_inset_from_the_vertices() -> None:
    bottom = Edge.between(0j, 10 + 0j)
    assert closest_point(4 - 3j, bottom, 2) == 4 + 0j
    assert closest_point(-5 + 2j, bottom, 2) == 2 + 0j
    assert closest_point(12 + 2j, bottom, 2) == 8 + 0j


def test_distance_is_measured_to_the_closest_point_of_the_edge() -> None:
    bottom = Edge.between(0j, 10 + 0j)
    assert distance(4 - 3j, bottom) == 3
    assert distance(-3 + 4j, bottom) == 5
    assert distance(13 + 4j, bottom) == 5


@pytest.mark.parametrize("pt", [5 + 5j, 1 + 9j, 10 + 5j, 10 + 10j])
def test_inside_includes_the_boundary(pt: complex) -> None:
    assert is_point_in_polygon(pt, SQUARE)


@pytest.mark.parametrize("pt", [15 + 5j, 5 - 1j, 11 + 11j, -1 + 5j])
def test_outside(pt: complex) -> None:
    assert not is_point_in_polygon(pt, SQUARE)


def test_triangle() -> None:
    triangle = convex_polygon([(0, 0), (10, 0), (5, 10)])
    assert is_point_in_polygon(5 + 2j, triangle)
    assert not is_point_in_polygon(9 + 8j, triangle)


def test_clockwise_ring_has_inward_normals() -> None:
    room = convex_polygon([(0, 0), (0, 10), (10, 10), (10, 0)])
    assert [wall.normal for wall in room.walls] == [1 + 0j, -1j, -1 + 0j, 1j]


def test_nearest_edge_of_two_parallel_edges() -> None:
    near = Edge.between(0j, 10 + 0j)
    far = Edge.between(10j, 10 + 10j)
    assert nearest_edge(5 + 3j, [far, near]) == near


def test_nearest_edge_is_measured_to_its_end_past_it() -> None:
    line_nearer = Edge.between(0j, 10 + 0j)
    end_nearer = Edge.between(14 + 3j, 14 + 10j)
    assert nearest_edge(15 + 1j, [line_nearer, end_nearer]) == end_nearer


def test_bounding_box_holds_every_polygon() -> None:
    sticking_out = convex_polygon([(45, 35), (60, 35), (60, 45), (45, 45)])
    assert bounding_box([OCTAGON, sticking_out]) == (20 + 10j, 60 + 45j)


def test_translate_keeps_distances_to_a_point_moved_alongside() -> None:
    moved = translate(OCTAGON, -20 - 10j)
    pt, moved_pt = 33 + 27j, 13 + 17j
    for edge, moved_edge in zip(
        [*OCTAGON.walls, *OCTAGON.doors], [*moved.walls, *moved.doors], strict=True
    ):
        assert signed_distance(moved_pt, moved_edge) == pytest.approx(signed_distance(pt, edge))
        assert abs(moved_pt - closest_point(moved_pt, moved_edge)) == pytest.approx(
            abs(pt - closest_point(pt, edge))
        )


def test_concave_ring_is_rejected() -> None:
    with pytest.raises(ValueError, match="convex"):
        convex_polygon([(0, 0), (20, 0), (20, 10), (10, 10), (10, 20), (0, 20)])


def test_area_whatever_the_orientation() -> None:
    clockwise = convex_polygon([(0, 0), (0, 10), (10, 10), (10, 0)])
    assert area(SQUARE) == area(clockwise) == 100


def test_area_spans_the_doors() -> None:
    room = convex_polygon([(0, 0), (4, 0), (6, 0), (10, 0), (10, 10), (0, 10)])
    assert area(room) == 100
