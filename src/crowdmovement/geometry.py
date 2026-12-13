from dataclasses import dataclass
from typing import Self

type Segment = tuple[complex, complex]

TOLERANCE = 1e-9  # m


@dataclass(frozen=True)
class Edge:
    """Oriented segment with its unit normal on the right: outward for a counter-clockwise ring."""

    start: complex
    end: complex
    normal: complex
    offset: float
    span: complex
    squared_length: float

    @classmethod
    def between(cls, start: complex, end: complex) -> Self:
        span = end - start
        normal = complex(span.imag, -span.real) / abs(span)
        return cls(start, end, normal, dot(normal, start), span, dot(span, span))


@dataclass(frozen=True)
class Polygon:
    """Convex ring; an edge between two aligned vertices is a door, left open."""

    walls: list[Edge]
    doors: list[Edge]


def dot(a: complex, b: complex) -> float:
    return a.real * b.real + a.imag * b.imag


def cross(a: complex, b: complex) -> float:
    return a.real * b.imag - a.imag * b.real


def signed_distance(pt: complex, edge: Edge) -> float:
    """Distance to the edge's line, positive on the normal's side."""
    return dot(pt, edge.normal) - edge.offset


def closest_point(pt: complex, edge: Edge) -> complex:
    """Closest point of the edge: one of its vertices when the projection falls outside it."""
    along = dot(pt - edge.start, edge.span) / edge.squared_length
    if along <= 0:
        return edge.start
    if along >= 1:
        return edge.end
    return edge.start + along * edge.span


def nearest_edge(pt: complex, edges: list[Edge]) -> Edge:
    """The edge with the closest point to pt."""
    return min(edges, key=lambda edge: abs(pt - closest_point(pt, edge)))


def closest_point_inset(pt: complex, edge: Edge, inset: float) -> complex:
    """Closest point of the edge kept at least inset away from its vertices.

    The edge must be longer than twice the inset.
    """
    length = abs(edge.span)
    along = dot(pt - edge.start, edge.span) / edge.squared_length
    along = min(1 - inset / length, max(inset / length, along))
    return edge.start + along * edge.span


def convex_polygon(vertices: list[tuple[float, float]]) -> Polygon:
    """Build a polygon from its vertices, listed as (x, y) with the people on the right of each edge.

    A room is listed clockwise and an obstacle counter-clockwise, so every normal points
    toward the people. Right and clockwise are meant with y pointing up; the window draws
    y pointing down. Two consecutive aligned vertices mark a door: the edge between them
    is left open. Raises ValueError for a concave or flat ring, a zero-length edge, or an
    aligned vertex that does not belong to a door.
    """
    n = len(vertices)
    points = [complex(x, y) for x, y in vertices]
    edges = list(zip(points, points[1:] + points[:1], strict=True))
    lengths = [abs(b - a) for a, b in edges]
    if min(lengths) <= TOLERANCE:
        raise ValueError("Polygon has a zero-length edge")
    # turns[v] is at vertex v, between edges[v - 1] and edges[v]
    turns = [
        cross(b - a, c - b) for (a, b), (_, c) in zip(edges[-1:] + edges[:-1], edges, strict=True)
    ]
    straight = [abs(turn) <= TOLERANCE for turn in turns]
    corners = [turn for turn, flat in zip(turns, straight, strict=True) if not flat]
    if not corners:
        raise ValueError("Polygon must have corners")
    if any(turn < 0 for turn in corners) and any(turn > 0 for turn in corners):
        raise ValueError("Polygon must be convex")
    # Aligned vertices pair up along the ring from a corner; each pair spans a door
    is_door = [False] * n
    first_corner = straight.index(False)
    for k in range(n):
        e = (first_corner + k) % n
        is_door[e] = straight[e] and straight[(e + 1) % n] and not is_door[e - 1]
    if any(flat and not (is_door[v - 1] or is_door[v]) for v, flat in enumerate(straight)):
        raise ValueError("Aligned vertices must pair into doors")
    return Polygon(
        walls=[Edge.between(a, b) for (a, b), door in zip(edges, is_door, strict=True) if not door],
        doors=[Edge.between(a, b) for (a, b), door in zip(edges, is_door, strict=True) if door],
    )


def bounding_box(polygons: list[Polygon]) -> tuple[complex, complex]:
    """Smallest axis-aligned box holding the polygons, as its min and max corners."""
    edges = [edge for polygon in polygons for edge in (*polygon.walls, *polygon.doors)]
    xs = [point.real for edge in edges for point in (edge.start, edge.end)]
    ys = [point.imag for edge in edges for point in (edge.start, edge.end)]
    return complex(min(xs), min(ys)), complex(max(xs), max(ys))


def _translate_edge(edge: Edge, offset: complex) -> Edge:
    return Edge.between(edge.start + offset, edge.end + offset)


def translate(polygon: Polygon, offset: complex) -> Polygon:
    """The same polygon moved by the offset."""
    return Polygon(
        walls=[_translate_edge(wall, offset) for wall in polygon.walls],
        doors=[_translate_edge(door, offset) for door in polygon.doors],
    )


def vertices(polygon: Polygon) -> list[complex]:
    """The corners of the ring, in the order it is listed."""
    following = {edge.start: edge.end for edge in (*polygon.walls, *polygon.doors)}
    ring = [next(iter(following))]
    while len(ring) < len(following):
        ring.append(following[ring[-1]])
    return ring


def signed_area(polygon: Polygon) -> float:
    """Area of the ring, positive when it is listed counter-clockwise."""
    edges = [*polygon.walls, *polygon.doors]
    return sum(cross(edge.start, edge.end) for edge in edges) / 2


def area(polygon: Polygon) -> float:
    """Area of the ring, whatever its orientation."""
    return abs(signed_area(polygon))


def is_point_in_polygon(pt: complex, polygon: Polygon) -> bool:
    """Left of or on every wall of a counter-clockwise ring."""
    return all(signed_distance(pt, wall) <= 0 for wall in polygon.walls)
