from __future__ import annotations
from dataclasses import dataclass
import enum

from geometry.point import Point

class PolygonType(enum.Enum):
    SUBJECT = enum.auto()
    CLIP = enum.auto()

class EdgeType(enum.Enum):
    NORMAL = enum.auto()
    NON_CONTRIBUTING = enum.auto()
    SAME_TRANSITION = enum.auto()
    DIFFERENT_TRANSITION = enum.auto()

@dataclass(eq=False)
class SweepEvent:
    p: Point
    is_left: bool
    polygon_type: PolygonType
    other: SweepEvent | None = None
    in_out: bool = False
    inside: bool = False
    edge_type: EdgeType = EdgeType.NORMAL

    def __lt__(self, other: SweepEvent) -> bool:
        if self.p != other.p:
            return self.p < other.p
        if self.is_left != other.is_left:
            return not self.is_left
        if self.polygon_type != other.polygon_type:
            return self.polygon_type == PolygonType.SUBJECT
        return False

    def __repr__(self):
        return f"Left point : {self.p}, Right point : {self.other.p}, Polygon : {self.polygon_type}"
    
def make_event_pair(left_point, right_point, polygon_type) -> tuple[SweepEvent, SweepEvent]:
    e_left = SweepEvent(left_point, True, polygon_type, None, False, False, edge_type=EdgeType.NORMAL)
    e_right = SweepEvent(right_point, False, polygon_type, None, False, False, edge_type=EdgeType.NORMAL)
    e_left.other = e_right
    e_right.other = e_left
    return e_left, e_right

def split_at(e_left: SweepEvent, p: Point) -> tuple[SweepEvent, SweepEvent]:
    e_right = e_left.other
    new_right = SweepEvent(p, False, e_left.polygon_type, e_left, edge_type=e_left.edge_type)
    new_left = SweepEvent(p, True, e_left.polygon_type, e_right, edge_type=e_right.edge_type)
    e_left.other = new_right
    e_right.other = new_left
    return new_right, new_left