from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from geometry.point import Point
from algorithms.event import BooleanOperations

Ring = tuple[Point, ...]


@dataclass(frozen=True)
class Scene:
    name: str
    subject: Ring
    clip: Ring
    op: BooleanOperations = BooleanOperations.UNION


def _ring(coords) -> Ring:
    return tuple(Point(float(x), float(y)) for x, y in coords)


def _scene(name, subject, clip, op=BooleanOperations.UNION) -> Scene:
    return Scene(name, _ring(subject), _ring(clip), op)


SAMPLES: tuple[Scene, ...] = (
    _scene("dwa kwadraty nachodzace",
           [(0, 0), (4, 0), (4, 4), (0, 4)],
           [(2, 2), (6, 2), (6, 6), (2, 6)],
           BooleanOperations.UNION),

    _scene("dwa kwadraty - przeciecie",
           [(0, 0), (4, 0), (4, 4), (0, 4)],
           [(2, 2), (6, 2), (6, 6), (2, 6)],
           BooleanOperations.INTERSECTION),

    _scene("rozlaczne",
           [(0, 0), (2, 0), (2, 2), (0, 2)],
           [(5, 5), (7, 5), (7, 7), (5, 7)],
           BooleanOperations.UNION),

    _scene("jeden w drugim",
           [(0, 0), (8, 0), (8, 8), (0, 8)],
           [(2, 2), (6, 2), (6, 6), (2, 6)],
           BooleanOperations.DIFFERENCE),

    _scene("U + belka (suma z dziura)",
           [(0, 0), (4, 0), (4, 4), (3, 4), (3, 1), (1, 1), (1, 4), (0, 4)],
           [(-0.5, 3), (4.5, 3), (4.5, 5), (-0.5, 5)],
           BooleanOperations.UNION),

    _scene("wklesle L + trojkat",
           [(0, 0), (8, 0), (8, 3), (3, 3), (3, 8), (0, 8)],
           [(2, -2), (10, 4), (0, 8)],
           BooleanOperations.INTERSECTION),

    _scene("szesciokat + czworokat",
           [(0, 0), (1, 2), (2, 5), (2, 9), (0, 5)],
           [(0.5, 1.5), (2, 1), (3, 6), (-1, 5)],
           BooleanOperations.UNION),

    _scene("krzyz + romb",
           [(3, 0), (6, 0), (6, 3), (9, 3), (9, 6), (6, 6),
            (6, 9), (3, 9), (3, 6), (0, 6), (0, 3), (3, 3)],
           [(4, -1), (10, 4), (4, 10), (-1, 4)],
           BooleanOperations.INTERSECTION),

    _scene("styk wierzcholkiem",
           [(0, 0), (2, 0), (2, 2), (0, 2)],
           [(2, 2), (4, 2), (4, 4), (2, 4)],
           BooleanOperations.UNION),

    _scene("wierzcholek na krawedzi",
           [(0, 0), (4, 0), (4, 4), (0, 4)],
           [(2, 0), (3, 1), (1, 1)],
           BooleanOperations.DIFFERENCE),
)


# Sceny z krawędziami współliniowymi i nachodzącymi — nieobsłużone,
# trzymane osobno, żeby nie były proponowane w oknie.
KNOWN_LIMITATION_SCENES: tuple[Scene, ...] = (
    _scene("wspolna krawedz",
           [(0, 0), (2, 0), (2, 2), (0, 2)],
           [(2, 0), (4, 0), (4, 2), (2, 2)],
           BooleanOperations.UNION),

    _scene("czesciowe nakladanie krawedzi",
           [(0, 0), (4, 0), (4, 4), (0, 4)],
           [(2, 0), (6, 0), (6, 2), (2, 2)],
           BooleanOperations.UNION),
)


def sample_names() -> list[str]:
    return [s.name for s in SAMPLES]


def get_sample(name: str) -> Scene:
    for s in SAMPLES:
        if s.name == name:
            return s
    raise KeyError(f"nie ma przykładu o nazwie {name!r}; dostępne: {sample_names()}")


def scene_to_dict(s: Scene) -> dict:
    return {
        "name": s.name,
        "op": s.op.name,
        "subject": [[p.x, p.y] for p in s.subject],
        "clip": [[p.x, p.y] for p in s.clip],
    }


def scene_from_dict(d: dict) -> Scene:
    return Scene(
        name=d.get("name", "bez nazwy"),
        subject=_ring(d["subject"]),
        clip=_ring(d["clip"]),
        op=BooleanOperations[d.get("op", "UNION")],
    )


def save_scene(s: Scene, path: Path) -> None:
    path.write_text(json.dumps(scene_to_dict(s), indent=2), encoding="utf-8")


def load_scene(path: Path) -> Scene:
    return scene_from_dict(json.loads(Path(path).read_text(encoding="utf-8")))
