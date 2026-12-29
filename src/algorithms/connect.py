"""Faza CONNECT: złożenie oznaczonych kawałków w wielokąty wynikowe.

W wierzchołku wyniku schodzą się zwykle dwie krawędzie, więc marsz jest
jednoznaczny. Przy trzech i więcej decyduje porządek kątowy.
"""

import math

from geometry.point import Point
import geometry.predicates as pred
from geometry.polygon import MultiPolygon, Polygon
from algorithms.event import odcinek
from algorithms.trace import Krok, RodzajKroku


def krawedzie_wyniku(kawalki) -> list:
    """Krawędzie z in_result jako nieskierowane pary punktów."""
    krawedzie = []
    for z in kawalki:
        if not z.in_result:
            continue
        a, b = z.p, z.other.p
        if a != b:
            krawedzie.append((a, b))
    return krawedzie


def sasiedztwo(kawalki) -> dict:
    """Wierzchołek do listy sąsiadów. Listy, bo krawędź może wystąpić dwa razy."""
    mapa = {}
    for a, b in krawedzie_wyniku(kawalki):
        mapa.setdefault(a, []).append(b)
        mapa.setdefault(b, []).append(a)
    return mapa


def nastepny_wierzcholek(obecny: Point, poprzedni, kandydaci) -> Point:
    """Pierwszy kandydat napotkany obrotem kierunku powrotnego w prawo."""
    if poprzedni is None or len(kandydaci) == 1:
        return kandydaci[0]
    kat_powrotu = math.atan2(poprzedni.y - obecny.y, poprzedni.x - obecny.x)

    def obrot(k):
        return (kat_powrotu - math.atan2(k.y - obecny.y, k.x - obecny.x)) % (2 * math.pi)

    return min(kandydaci, key=obrot)


def przejdz_pierscien(mapa: dict, start: Point):
    """Jeden łańcuch od startu. Zwraca (pierścień, czy domknięty)."""
    pierscien = [start]
    poprzedni = None
    obecny = start
    while True:
        if poprzedni is not None:
            mapa[obecny].remove(poprzedni)
            mapa[poprzedni].remove(obecny)
        if not mapa[obecny]:
            return pierscien, False
        nastepny = nastepny_wierzcholek(obecny, poprzedni, mapa[obecny])
        poprzedni, obecny = obecny, nastepny
        if obecny == start:
            mapa[poprzedni].remove(obecny)
            mapa[obecny].remove(poprzedni)
            return pierscien, True
        pierscien.append(obecny)


def przejdz_wszystkie(mapa: dict, po_pierscieniu=None) -> list:
    """Wszystkie domknięte pierścienie; po_pierscieniu wołane przy każdym nowym."""
    pierscienie = []
    for start in list(mapa):
        while mapa[start]:
            pierscien, domkniety = przejdz_pierscien(mapa, start)
            if domkniety and len(pierscien) >= 3:
                pierscienie.append(tuple(pierscien))
                if po_pierscieniu is not None:
                    po_pierscieniu(tuple(pierscien))
            if not domkniety:
                break
    return pierscienie


def zloz_wielokaty(pierscienie) -> MultiPolygon:
    """Podział na pierścienie zewnętrzne i dziury po parzystości zagnieżdżenia."""
    ccw = []
    for p in pierscienie:
        if len(set(p)) < 3:
            continue
        ccw.append(p if pred.pole_ze_znakiem(p) > 0 else tuple(reversed(p)))

    glebokosc = []
    for i, p in enumerate(ccw):
        ile = 0
        for j, inny in enumerate(ccw):
            if i != j and pred.punkt_wewnatrz(p[0], inny):
                ile += 1
        glebokosc.append(ile)

    zewnetrzne = [p for p, g in zip(ccw, glebokosc) if g % 2 == 0]
    dziury = [p for p, g in zip(ccw, glebokosc) if g % 2 == 1]

    wielokaty = []
    zajete = set()
    # od najmniejszego, żeby dziura trafiła do najbliższego pierścienia
    for zew in sorted(zewnetrzne, key=lambda p: abs(pred.pole_ze_znakiem(p))):
        moje = []
        for j, d in enumerate(dziury):
            if j not in zajete and pred.punkt_wewnatrz(d[0], zew):
                moje.append(d)
                zajete.add(j)
        wielokaty.append(Polygon(list(zew), [list(d) for d in moje]))
    return MultiPolygon(wielokaty)


def skladanie(kawalki, kroki=None) -> MultiPolygon:
    """Wynik z kawałków po zamiataniu; po drodze dokłada kroki."""
    def dodaj_krok(rodzaj, opis, **reszta):
        if kroki is not None:
            kroki.append(Krok(index=len(kroki), rodzaj=rodzaj, opis=opis, **reszta))

    zebrane = []

    def po_pierscieniu(p):
        zebrane.append(p)
        pole = pred.pole_ze_znakiem(p)
        dodaj_krok(RodzajKroku.PIERSCIEN,
                   f"Pierścień: {len(p)} wierzchołków, pole {abs(pole):.3f}, "
                   f"{'dziura' if pole < 0 else 'zewnętrzny'}.",
                   pierscienie=tuple(zebrane))

    wynik = zloz_wielokaty(przejdz_wszystkie(sasiedztwo(kawalki), po_pierscieniu))
    if wynik.is_empty:
        opis = "Wynik pusty — figury się nie pokrywają."
    else:
        rzeczownik = "wielokąt" if len(wynik.polygons) == 1 else "wielokątów"
        opis = f"Wynik: {len(wynik.polygons)} {rzeczownik}, pole {wynik.area():.4f}."
    dodaj_krok(RodzajKroku.WYNIK, opis, pierscienie=tuple(zebrane), wynik=wynik)
    return wynik
