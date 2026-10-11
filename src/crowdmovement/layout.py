"""Scenario geometry: the room, its doors and the obstacles."""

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
