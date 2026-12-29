from geometry.point import Point
from geometry.segment import Segment
import geometry.predicates as predicates
import algorithms.event as event

import heapq

def segment_of(e) -> Segment:
    return Segment(e.p, e.other.p)

def _check(aktu_status: list[event.SweepEvent], x: float, i: int, j: int):
    e1, e2 = aktu_status[i], aktu_status[j]
    intersection = predicates.segments_intersect(segment_of(e1), segment_of(e2))
    if intersection is not None and intersection.x >= x:
        return (intersection, e1, e2)
    return None

def check_adding(aktu_status: list[event.SweepEvent], x: float, i: int) -> list[tuple]:
    found = []
    if i>0 and aktu_status[i].polygon_type != aktu_status[i-1].polygon_type:
        found.append(_check(aktu_status, x, i, i-1))
    if i<len(aktu_status)-1 and aktu_status[i].polygon_type != aktu_status[i+1].polygon_type:
        found.append(_check(aktu_status, x, i, i+1))
    return [f for f in found if f is not None]

def check_removing(aktu_status: list[event.SweepEvent], x: float, i: int) -> list[tuple]:
    if i>0 and i<len(aktu_status) and aktu_status[i].polygon_type != aktu_status[i-1].polygon_type:
        found = _check(aktu_status, x, i, i-1)
        return [found] if found is not None else []
    return []

def set_inside_flag(
    le: event.SweepEvent,
    ple: event.SweepEvent | None,
) -> None:
    if ple is None:
        le.inside = le.in_out = False
    elif le.polygon_type == ple.polygon_type:
        le.inside = ple.inside
        le.in_out = not ple.in_out
    else:
        le.inside = not ple.in_out
        le.in_out = ple.inside

def set_in_result(
    le: event.SweepEvent,
    operation: event.BooleanOperations,
    ) -> None:
    match operation:
        case event.BooleanOperations.UNION:
            le.in_result = not le.inside
        case event.BooleanOperations.INTERSECTION:
            le.in_result = le.inside
        case event.BooleanOperations.DIFFERENCE:
            le.in_result = (
                not le.inside
                if le.polygon_type == event.PolygonType.SUBJECT
                else le.inside
            )
        case event.BooleanOperations.XOR:
            le.in_result = True

    if le.other is None:
        raise ValueError("Zdarzenie nie ma sparowanego końca")
    le.other.in_result = le.in_result

def build_events(points: list[Point], polygon_type: event.PolygonType) -> list[event.SweepEvent]:
    """Tworzy parę zdarzeń dla każdej krawędzi pierścienia."""
    events = []
    for i in range(len(points)):
        a, b = points[i-1], points[i]
        left_point, right_point = (a, b) if a < b else (b, a)
        e_left, e_right = event.make_event_pair(left_point, right_point, polygon_type)
        events.append(e_left)
        events.append(e_right)
    return events


def subdivide(
    subject_points: list[Point],
    clip_points: list[Point],
    operation: event.BooleanOperations,
) -> list[event.SweepEvent]:
    """Faza SUBDIVIDE.

    Zwraca wszystkie LEWE zdarzenia po zamiataniu. Każde reprezentuje jeden
    niekrzyżujący się kawałek i ma ustawione `in_out`, `inside` oraz `in_result`.
    To jest wejście fazy CONNECT.

    Zdarzenie, które zostało podzielone, zostaje w wyniku jako lewy kawałek —
    `split_at` przepina jego `other`, więc `segment_of` zwraca już skrócony
    odcinek. Prawy kawałek dochodzi jako osobny element, gdy miotła dojdzie
    do punktu podziału.
    """
    event_queue = (
        build_events(subject_points, event.PolygonType.SUBJECT)
        + build_events(clip_points, event.PolygonType.CLIP)
    )
    heapq.heapify(event_queue)
    aktu_status: list[event.SweepEvent] = []
    pieces: list[event.SweepEvent] = []

    while event_queue:
        e = heapq.heappop(event_queue)
        at_x = e.p.x
        if e.is_left:
            i = 0
            e_segment = segment_of(e)
            while i < len(aktu_status) and predicates.compare_in_status(
                segment_of(aktu_status[i]), e_segment, at_x) < 0:
                i += 1
            aktu_status.insert(i, e)
            ple = aktu_status[i - 1] if i > 0 else None
            set_inside_flag(e, ple)
            set_in_result(e, operation)
            found = check_adding(aktu_status, at_x, i)
            pieces.append(e)
        else:
            i = aktu_status.index(e.other)
            aktu_status.remove(e.other)
            found = check_removing(aktu_status, at_x, i)

        for p, e1, e2 in found:
            for ev in (e1, e2):
                if p == ev.p or p == ev.other.p:
                    continue
                new_right, new_left = event.split_at(ev, p)
                heapq.heappush(event_queue, new_right)
                heapq.heappush(event_queue, new_left)

    return pieces


if __name__ == "__main__":
    points1 = [Point(0, 0), Point(1, 2), Point(2, 5), Point(2, 9), Point(0, 5)]
    points2 = [Point(0.5, 1.5), Point(2, 1), Point(3, 6), Point(-1, 5)]

    for op in event.BooleanOperations:
        pieces = subdivide(points1, points2, op)
        marked = sum(1 for e in pieces if e.in_result)
        print(f'{op.name:13s} kawałków: {len(pieces):3d}   oznaczonych: {marked:3d}')
