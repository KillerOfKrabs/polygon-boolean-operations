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

points1 = [Point(0, 0), Point(1, 2), Point(2, 5), Point(2,9), Point(0,5)]
points2 = [Point(0.5, 1.5), Point(2, 1), Point(3, 6), Point(-1,5)]
event_queue = []
aktu_status = []

for i in range(len(points1)):
    a, b = points1[i-1], points1[i]
    left_point, right_point = (a, b) if a < b else (b, a)
    e_left, e_right = event.make_event_pair(left_point, right_point, event.PolygonType.SUBJECT)
    event_queue.append(e_left)
    event_queue.append(e_right)

for i in range(len(points2)):
    a, b = points2[i-1], points2[i]
    left_point, right_point = (a, b) if a < b else (b, a)
    e_left, e_right = event.make_event_pair(left_point, right_point, event.PolygonType.CLIP)
    event_queue.append(e_left)
    event_queue.append(e_right)


heapq.heapify(event_queue)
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
        found = check_adding(aktu_status, at_x, i)
    else:
        i = aktu_status.index(e.other)
        aktu_status.remove(e.other)
        found = check_removing(aktu_status, at_x, i)

    for p, e1, e2 in found:
        print(f'przecięcie {p}: {segment_of(e1)}  x  {segment_of(e2)}')
        for ev in (e1, e2):
            if p == ev.p or p == ev.other.p:
                continue    # p jest końcem tego odcinka — nie ma czego dzielić
            new_right, new_left = event.split_at(ev, p)
            heapq.heappush(event_queue, new_right)
            heapq.heappush(event_queue, new_left)
