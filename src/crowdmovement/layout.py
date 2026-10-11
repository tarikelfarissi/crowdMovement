"""Scenario geometry: the room, its exits, the obstacles and the dodge zones around them."""

from crowdmovement import parameters as params
from crowdmovement.geometry import Edge, Polygon, convex_polygon

room_width = 1000
room_height = int(room_width / 1920 * 1080)

exit_width = room_height // 2
room: Polygon = convex_polygon(
    [
        (0, 0),
        (0, room_height),
        (room_width / 2 - exit_width / 2, room_height),
        (room_width / 2 + exit_width / 2, room_height),
        (room_width, room_height),
        (room_width, 0),
    ]
)

obstacles: list[Polygon] = [convex_polygon([(400, 140), (600, 140), (600, 280), (400, 280)])]
doors: list[Edge] = [door for polygon in (room, *obstacles) for door in polygon.doors]
# people are pushed to the left to avoid the obstacle
left_zones: list[Polygon] = [
    convex_polygon(
        [
            (400 - params.mean_diameter, 140 - 2 * params.mean_diameter),
            (500, 140 - 2 * params.mean_diameter),
            (500, 140),
            (400 - params.mean_diameter, 140),
        ]
    )
]
# people are pushed to the right
right_zones: list[Polygon] = [
    convex_polygon(
        [
            (500, 140 - 2 * params.mean_diameter),
            (600 + params.mean_diameter, 140 - 2 * params.mean_diameter),
            (600 + params.mean_diameter, 140),
            (500, 140),
        ]
    )
]
