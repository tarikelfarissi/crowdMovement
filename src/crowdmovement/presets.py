"""Ready-made layouts, by name."""

from crowdmovement.geometry import convex_polygon
from crowdmovement.layout import Layout


def _central_obstacle() -> Layout:
    width = 1000
    height = int(width / 1920 * 1080)
    exit_width = height // 2
    room = convex_polygon(
        [
            (0, 0),
            (0, height),
            (width / 2 - exit_width / 2, height),
            (width / 2 + exit_width / 2, height),
            (width, height),
            (width, 0),
        ]
    )
    obstacle_width = 200
    obstacle_height = 140
    obstacle_x = width / 2 - obstacle_width / 2
    obstacle_y = 140
    obstacle = convex_polygon(
        [
            (obstacle_x, obstacle_y),
            (obstacle_x + obstacle_width, obstacle_y),
            (obstacle_x + obstacle_width, obstacle_y + obstacle_height),
            (obstacle_x, obstacle_y + obstacle_height),
        ]
    )
    return Layout.of(room, [obstacle])


def _empty_room() -> Layout:
    side = 800
    door_width = 200
    room = convex_polygon(
        [
            (0, 0),
            (0, side),
            (side / 2 - door_width / 2, side),
            (side / 2 + door_width / 2, side),
            (side, side),
            (side, 0),
        ]
    )
    return Layout.of(room, [])


def _bottleneck() -> Layout:
    width = 1200
    height = 500
    door_width = 90
    room = convex_polygon(
        [
            (0, 0),
            (0, height),
            (width / 2 - door_width / 2, height),
            (width / 2 + door_width / 2, height),
            (width, height),
            (width, 0),
        ]
    )
    return Layout.of(room, [])


def _exit_pillar() -> Layout:
    side = 800
    corner_cut = 240
    door_width = 200
    room = convex_polygon(
        [
            (corner_cut, 0),
            (0, corner_cut),
            (0, side - corner_cut),
            (corner_cut, side),
            (side / 2 - door_width / 2, side),
            (side / 2 + door_width / 2, side),
            (side - corner_cut, side),
            (side, side - corner_cut),
            (side, corner_cut),
            (side - corner_cut, 0),
        ]
    )
    pillar_side = 60
    gap_to_door = 100
    off_centre = 40
    pillar_x = side / 2 - pillar_side / 2 + off_centre
    pillar_y = side - gap_to_door - pillar_side
    pillar = convex_polygon(
        [
            (pillar_x, pillar_y),
            (pillar_x + pillar_side, pillar_y),
            (pillar_x + pillar_side, pillar_y + pillar_side),
            (pillar_x, pillar_y + pillar_side),
        ]
    )
    return Layout.of(room, [pillar])


def _two_doors() -> Layout:
    width = 1400
    height = 400
    door_width = 200
    room = convex_polygon(
        [
            (0, 0),
            (0, height / 2 - door_width / 2),
            (0, height / 2 + door_width / 2),
            (0, height),
            (width, height),
            (width, height / 2 + door_width / 2),
            (width, height / 2 - door_width / 2),
            (width, 0),
        ]
    )
    return Layout.of(room, [])


def _funnel() -> Layout:
    wide_width = 1000
    narrow_width = 400
    length = 700
    door_width = 200
    centre = wide_width / 2
    room = convex_polygon(
        [
            (0, 0),
            (centre - narrow_width / 2, length),
            (centre - door_width / 2, length),
            (centre + door_width / 2, length),
            (centre + narrow_width / 2, length),
            (wide_width, 0),
        ]
    )
    return Layout.of(room, [])


def _stairwell() -> Layout:
    width = 1200
    height = 700
    room = convex_polygon([(0, 0), (0, height), (width, height), (width, 0)])
    stairwell_width = 300
    stairwell_height = 240
    door_width = 120
    stairwell_x = width / 2 - stairwell_width / 2
    stairwell_y = height / 2 - stairwell_height / 2
    door_y = stairwell_y + stairwell_height
    stairwell = convex_polygon(
        [
            (stairwell_x, stairwell_y),
            (stairwell_x + stairwell_width, stairwell_y),
            (stairwell_x + stairwell_width, door_y),
            (width / 2 + door_width / 2, door_y),
            (width / 2 - door_width / 2, door_y),
            (stairwell_x, door_y),
        ]
    )
    return Layout.of(room, [stairwell])


def _triangle_stairwell() -> Layout:
    width = 1200
    height = 700
    room = convex_polygon([(0, 0), (0, height), (width, height), (width, 0)])
    base = 300
    depth = 240
    door_width = 120
    apex_y = height / 2 - depth / 2
    door_y = apex_y + depth
    stairwell = convex_polygon(
        [
            (width / 2, apex_y),
            (width / 2 + base / 2, door_y),
            (width / 2 + door_width / 2, door_y),
            (width / 2 - door_width / 2, door_y),
            (width / 2 - base / 2, door_y),
        ]
    )
    return Layout.of(room, [stairwell])


PRESETS: dict[str, Layout] = {
    "central-obstacle": _central_obstacle(),
    "empty-room": _empty_room(),
    "bottleneck": _bottleneck(),
    "exit-pillar": _exit_pillar(),
    "two-doors": _two_doors(),
    "funnel": _funnel(),
    "stairwell": _stairwell(),
    "triangle-stairwell": _triangle_stairwell(),
}
