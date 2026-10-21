"""A layout is drawn anywhere and lands with its bounding box at the origin."""

from crowdmovement.geometry import bounding_box, convex_polygon, is_point_in_polygon
from crowdmovement.layout import Layout, closed

ROOM = convex_polygon([(10, 20), (10, 50), (30, 50), (40, 50), (50, 50), (50, 20)])
PILLAR = convex_polygon([(25, 30), (35, 30), (35, 40), (25, 40)])


def test_layout_spans_its_size_from_the_origin() -> None:
    layout = Layout.of(ROOM, [PILLAR])
    assert bounding_box([layout.room, *layout.obstacles]) == ((0, 0), (40, 30))
    assert (layout.width, layout.height) == (40, 30)


def test_obstacles_keep_their_place_in_the_room() -> None:
    layout = Layout.of(ROOM, [PILLAR])
    assert is_point_in_polygon((20, 15), layout.obstacles[0])
    assert not is_point_in_polygon((10, 15), layout.obstacles[0])


def test_doors_are_gathered_from_every_polygon() -> None:
    gate = convex_polygon([(20, 30), (24, 30), (26, 30), (30, 30), (30, 40), (20, 40)])
    layout = Layout.of(ROOM, [gate])
    assert {(door.start, door.end) for door in layout.doors} == {
        ((20, 30), (30, 30)),
        ((14, 10), (16, 10)),
    }


def test_a_closed_layout_turns_every_door_into_a_wall() -> None:
    gate = convex_polygon([(20, 30), (24, 30), (26, 30), (30, 30), (30, 40), (20, 40)])
    layout = closed(Layout.of(ROOM, [gate]))
    walls = {(wall.start, wall.end) for polygon in layout.polygons for wall in polygon.walls}
    assert layout.doors == []
    assert {((20, 30), (30, 30)), ((14, 10), (16, 10))} <= walls
