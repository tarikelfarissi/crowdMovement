from dataclasses import dataclass
from math import sqrt
from typing import Self

# TODO replace Vec and helpers with complex lib
type Vec = tuple[float, float]
type Segment = tuple[Vec, Vec]

TOLERANCE = 1e-9  # m


@dataclass(frozen=True)
class Edge:
    """Oriented segment with its unit normal on the right: outward for a counter-clockwise ring."""

    start: Vec
    end: Vec
    normal: Vec
    offset: float
    span: Vec
    squared_length: float

    @classmethod
    def between(cls, start: Vec, end: Vec) -> Self:
        span = sub(end, start)
        d_x, d_y = span
        normal = scale(1 / distance(start, end), (d_y, -d_x))
        return cls(start, end, normal, dot(normal, start), span, dot(span, span))


@dataclass(frozen=True)
class Polygon:
    """Convex ring; an edge between two aligned vertices is a door, left open."""

    walls: list[Edge]
    doors: list[Edge]


def norm(a: Vec) -> float:
    x, y = a
    return sqrt(x * x + y * y)


def distance(a: Vec, b: Vec) -> float:
    return sqrt(squared_distance(a, b))


def squared_distance(a: Vec, b: Vec) -> float:
    a_x, a_y = a
    b_x, b_y = b
    d_x = a_x - b_x
    d_y = a_y - b_y
    return d_x * d_x + d_y * d_y


def dot(a: Vec, b: Vec) -> float:
    a_x, a_y = a
    b_x, b_y = b
    return a_x * b_x + a_y * b_y


def add(a: Vec, b: Vec) -> Vec:
    a_x, a_y = a
    b_x, b_y = b
    return (a_x + b_x, a_y + b_y)


def sub(a: Vec, b: Vec) -> Vec:
    a_x, a_y = a
    b_x, b_y = b
    return (a_x - b_x, a_y - b_y)


def scale(k: float, a: Vec) -> Vec:
    x, y = a
    return (k * x, k * y)


def cross(a: Vec, b: Vec) -> float:
    a_x, a_y = a
    b_x, b_y = b
    return a_x * b_y - a_y * b_x


def signed_distance(pt: Vec, edge: Edge) -> float:
    """Distance to the edge's line, positive on the normal's side."""
    return dot(pt, edge.normal) - edge.offset


def closest_point(pt: Vec, edge: Edge) -> Vec:
    """Closest point of the edge: one of its vertices when the projection falls outside it."""
    along = dot(sub(pt, edge.start), edge.span) / edge.squared_length
    if along <= 0:
        return edge.start
    if along >= 1:
        return edge.end
    return add(edge.start, scale(along, edge.span))


def nearest_edge(pt: Vec, edges: list[Edge]) -> Edge:
    """The edge with the closest point to pt."""
    return min(edges, key=lambda edge: squared_distance(pt, closest_point(pt, edge)))


def closest_point_inset(pt: Vec, edge: Edge, inset: float) -> Vec:
    """Closest point of the edge kept at least inset away from its vertices.

    The edge must be longer than twice the inset.
    """
    length = sqrt(edge.squared_length)
    along = dot(sub(pt, edge.start), edge.span) / edge.squared_length
    along = min(1 - inset / length, max(inset / length, along))
    return add(edge.start, scale(along, edge.span))


def convex_polygon(vertices: list[Vec]) -> Polygon:
    """Build a polygon from its vertices, listed with the people on the right of each edge.

    A room is listed clockwise and an obstacle counter-clockwise, so every normal points
    toward the people. Right and clockwise are meant with y pointing up; the window draws
    y pointing down. Two consecutive aligned vertices mark a door: the edge between them
    is left open. Raises ValueError for a concave or flat ring, a zero-length edge, or an
    aligned vertex that does not belong to a door.
    """
    n = len(vertices)
    edges = list(zip(vertices, vertices[1:] + vertices[:1], strict=True))
    lengths = [distance(a, b) for a, b in edges]
    if min(lengths) <= TOLERANCE:
        raise ValueError("Polygon has a zero-length edge")
    # turns[v] is at vertex v, between edges[v - 1] and edges[v]
    turns = [
        cross(sub(b, a), sub(c, b))
        for (a, b), (_, c) in zip(edges[-1:] + edges[:-1], edges, strict=True)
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


def bounding_box(polygons: list[Polygon]) -> tuple[Vec, Vec]:
    """Smallest axis-aligned box holding the polygons, as its min and max corners."""
    edges = [edge for polygon in polygons for edge in (*polygon.walls, *polygon.doors)]
    xs = [x for edge in edges for x, _ in (edge.start, edge.end)]
    ys = [y for edge in edges for _, y in (edge.start, edge.end)]
    return (min(xs), min(ys)), (max(xs), max(ys))


def _translate_edge(edge: Edge, offset: Vec) -> Edge:
    return Edge.between(add(edge.start, offset), add(edge.end, offset))


def translate(polygon: Polygon, offset: Vec) -> Polygon:
    """The same polygon moved by the offset."""
    return Polygon(
        walls=[_translate_edge(wall, offset) for wall in polygon.walls],
        doors=[_translate_edge(door, offset) for door in polygon.doors],
    )


def vertices(polygon: Polygon) -> list[Vec]:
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


def is_point_in_polygon(pt: Vec, polygon: Polygon) -> bool:
    """Left of or on every wall of a counter-clockwise ring."""
    return all(signed_distance(pt, wall) <= 0 for wall in polygon.walls)
