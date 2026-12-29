"""Migawki stanu algorytmu do wizualizacji. Każdy krok niesie pełny stan."""

from dataclasses import dataclass
from enum import Enum, auto

from geometry.polygon import MultiPolygon


class RodzajKroku(Enum):
    START = auto()
    ZDARZENIE = auto()
    PRZECIECIE = auto()
    KONIEC_PODZIALU = auto()
    PIERSCIEN = auto()
    WYNIK = auto()


@dataclass(frozen=True)
class Krok:
    index: int
    rodzaj: RodzajKroku
    opis: str
    x_miotly: float | None = None
    status: tuple = ()
    podswietlenie: tuple = ()
    kawalki: tuple = ()
    pierscienie: tuple = ()
    wynik: MultiPolygon | None = None
