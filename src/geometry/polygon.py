from geometry.point import Point
from geometry.segment import Segment
import geometry.predicates as predicates

Ring = tuple[Point, ...]   # krotka wierzchołków, domknięta implicite


def _normalizuj_dziure(ring) -> Ring | None:
    """Dziura ma być CW i bez powtórzonego pierwszego wierzchołka."""
    ring = tuple(ring)
    if len(ring) >= 2 and ring[0] == ring[-1]:
        ring = ring[:-1]
    if len(ring) < 3 or len(set(ring)) < 3:
        return None
    return ring if predicates.pole_ze_znakiem(ring) < 0 else ring[::-1]


class Polygon:
    """Wielokąt: pierścień zewnętrzny CCW i opcjonalne dziury CW."""

    def __init__(self, vertices: list[Point], holes=None) -> None:
        vertices = self.check_geometry(vertices)
        vertices = vertices[::-1] if predicates.pole_ze_znakiem(tuple(vertices)) <0 else vertices
        self.vertices: Ring = tuple(vertices)
        self.edges = tuple(self.create_edges(vertices))
        self.holes: tuple[Ring, ...] = tuple(
            h for h in (_normalizuj_dziure(r) for r in (holes or ())) if h is not None
        )

    def check_geometry(self, vertices: list[Point]):
        self.check(vertices)
        correct_vertices: list[Point] = [vertices[0]]
        for i in range(1, len(vertices)):
            if not vertices[i] == vertices[i-1]:
               correct_vertices.append(vertices[i])
        if correct_vertices[0]==correct_vertices[-1]:
            correct_vertices.pop(-1)
        self.check(correct_vertices)
        return correct_vertices

    def check(self, vertices):
        if len(vertices) < 3:
            raise ValueError("Wielokąt musi mieć co najmniej 3 wierzchołki.")

        if not all(isinstance(vertex, Point) for vertex in vertices):
            raise TypeError("Każdy wierzchołek musi być obiektem Point.")


    def create_edges(self, vertices):
        edges : list[Segment] = []
        for i in range(len(vertices)):
            new_segment = Segment(vertices[i], vertices[i-1])
            edges.append(new_segment)
        return edges

    def rings(self) -> tuple[Ring, ...]:
        """Pierścień zewnętrzny plus dziury."""
        return (self.vertices,) + self.holes

    def area(self) -> float:
        """Pole z uwzględnieniem dziur."""
        return abs(predicates.pole_ze_znakiem(self.vertices)) - sum(
            abs(predicates.pole_ze_znakiem(h)) for h in self.holes
        )

    def contains(self, p: Point) -> bool:
        """Czy punkt leży wewnątrz wielokąta (dziury się nie liczą)."""
        return predicates.punkt_wewnatrz(p, self.vertices) and not any(
            predicates.punkt_wewnatrz(p, h) for h in self.holes
        )

    def __repr__(self) -> str:
        return (f"Polygon(wierzcholki={len(self.vertices)}, dziury={len(self.holes)}, "
                f"pole={self.area():.4f})")


class MultiPolygon:
    def __init__(self, polygons=()) -> None:
        self.polygons: tuple[Polygon, ...] = tuple(polygons)

    @property
    def is_empty(self) -> bool:
        return not self.polygons

    def area(self) -> float:
        return sum(p.area() for p in self.polygons)

    def contains(self, p: Point) -> bool:
        return any(poly.contains(p) for poly in self.polygons)

    def rings(self) -> tuple[Ring, ...]:
        return tuple(r for poly in self.polygons for r in poly.rings())

    def __repr__(self) -> str:
        return f"MultiPolygon(wielokaty={len(self.polygons)}, pole={self.area():.4f})"
