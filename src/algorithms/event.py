from __future__ import annotations

import enum
from dataclasses import dataclass

from geometry.point import Point
from geometry.segment import Segment
import geometry.predicates as pred


class PolygonType(enum.Enum):
    SUBJECT = enum.auto()
    CLIP = enum.auto()


class EdgeType(enum.Enum):
    NORMAL = enum.auto()
    NON_CONTRIBUTING = enum.auto()
    SAME_TRANSITION = enum.auto()
    DIFFERENT_TRANSITION = enum.auto()


class BooleanOperations(enum.Enum):
    UNION = enum.auto()
    INTERSECTION = enum.auto()
    DIFFERENCE = enum.auto()
    XOR = enum.auto()


@dataclass(eq=False)
class SweepEvent:
    """Koniec krawędzi. Para zdarzeń spięta polem other opisuje jedną krawędź."""

    p: Point
    is_left: bool
    polygon_type: PolygonType
    other: SweepEvent | None = None
    in_out: bool = False
    inside: bool = False
    edge_type: EdgeType = EdgeType.NORMAL
    in_result: bool = False

    def __lt__(self, other: SweepEvent) -> bool:
        if self.p != other.p:
            return self.p < other.p
        # w tym samym punkcie najpierw koniec krawedzi, pozniej jej poczatek
        if self.is_left != other.is_left:
            return not self.is_left
        if self.is_left:
            kierunek = pred.porownaj_kierunki(self.p, self.other.p, other.other.p)
            if kierunek != 0:
                return kierunek < 0
        return self.polygon_type == PolygonType.SUBJECT

    def __repr__(self):
        lewy, prawy = (self.p, self.other.p) if self.is_left else (self.other.p, self.p)
        litera = 'S' if self.polygon_type is PolygonType.SUBJECT else 'C'
        return f"{litera}[{lewy}->{prawy}]"


def odcinek(z: SweepEvent) -> Segment:
    """Odcinek wyprowadzony ze zdarzenia."""
    return Segment(z.p, z.other.p)


def para_zdarzen(lewy: Point, prawy: Point, figura: PolygonType):
    """Dwa zdarzenia jednej krawędzi, wzajemnie przez other."""
    a = SweepEvent(lewy, True, figura)
    b = SweepEvent(prawy, False, figura)
    a.other = b
    b.other = a
    return a, b


def podziel(z_lewe: SweepEvent, p: Point):
    """Dzieli krawędź w punkcie p, przepinając other. Zwraca dwa nowe zdarzenia."""
    z_prawe = z_lewe.other
    nowe_prawe = SweepEvent(p, False, z_lewe.polygon_type, z_lewe, edge_type=z_lewe.edge_type)
    nowe_lewe = SweepEvent(p, True, z_lewe.polygon_type, z_prawe, edge_type=z_prawe.edge_type)
    z_lewe.other = nowe_prawe
    z_prawe.other = nowe_lewe
    nowe_prawe.in_result = z_lewe.in_result
    return nowe_prawe, nowe_lewe
