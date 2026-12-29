"""Faza SUBDIVIDE (zamiatanie) i wywołanie całego algorytmu."""

import heapq

from geometry.point import Point
import geometry.predicates as pred
import algorithms.event as ev
from algorithms.event import odcinek
from algorithms.connect import skladanie
from algorithms.trace import Krok, RodzajKroku


class CollinearOverlapError(ValueError):
    """Krawędzie obu figur leżą na jednej prostej i się pokrywają."""


def litera(z) -> str:
    """S dla subjecta, C dla clipa."""
    return 'S' if z.polygon_type is ev.PolygonType.SUBJECT else 'C'


def przeciecie_pary(status, x, i, j):
    """Przecięcie krawędzi na pozycjach i oraz j, jeśli leży na prawo od miotły."""
    z1, z2 = status[i], status[j]
    o1, o2 = odcinek(z1), odcinek(z2)
    if pred.nakladaja_sie(o1, o2):
        raise CollinearOverlapError(
            f"krawędzie {o1} i {o2} leżą na jednej prostej i się pokrywają")
    p = pred.punkt_przeciecia(o1, o2)
    if p is not None and p.x >= x:
        return p, z1, z2
    return None


def sprawdz_po_wstawieniu(status, x, i) -> list:
    """Pary sąsiadów powstałe po wstawieniu na pozycję i."""
    znalezione = []
    if i > 0 and status[i].polygon_type != status[i-1].polygon_type:
        para = przeciecie_pary(status, x, i, i-1)
        if para:
            znalezione.append(para)
    if i < len(status) - 1 and status[i].polygon_type != status[i+1].polygon_type:
        para = przeciecie_pary(status, x, i, i+1)
        if para:
            znalezione.append(para)
    return znalezione


def sprawdz_po_usunieciu(status, x, i) -> list:
    """Para, która stała się sąsiednia po usunięciu pozycji i."""
    if i > 0 and i < len(status) and status[i].polygon_type != status[i-1].polygon_type:
        para = przeciecie_pary(status, x, i, i-1)
        if para:
            return [para]
    return []


def ustaw_flagi(z, sasied):
    """in_out i inside z najbliższego zdarzenia poniżej w statusie."""
    if sasied is None:
        z.inside = False
        z.in_out = False
    elif z.polygon_type == sasied.polygon_type:
        z.inside = sasied.inside
        z.in_out = not sasied.in_out
    else:
        z.inside = not sasied.in_out
        z.in_out = sasied.inside


def ustaw_w_wyniku(z, operacja):
    """Flaga in_result z inside i typu figury."""
    if operacja is ev.BooleanOperations.UNION:
        z.in_result = not z.inside
    elif operacja is ev.BooleanOperations.INTERSECTION:
        z.in_result = z.inside
    elif operacja is ev.BooleanOperations.DIFFERENCE:
        if z.polygon_type is ev.PolygonType.SUBJECT:
            z.in_result = not z.inside
        else:
            z.in_result = z.inside
    else:
        z.in_result = True
    z.other.in_result = z.in_result


def zdarzenia_z_figury(punkty, figura) -> list:
    """Para zdarzeń dla każdej krawędzi listy punktów."""
    zdarzenia = []
    for i in range(len(punkty)):
        a, b = punkty[i-1], punkty[i]
        lewy, prawy = (a, b) if a < b else (b, a)
        zdarzenia += list(ev.para_zdarzen(lewy, prawy, figura))
    return zdarzenia


def zamiatanie(punkty_a, punkty_b, operacja, kroki=None) -> list:
    """Faza SUBDIVIDE. Zwraca lewe zdarzenia, czyli kawałki z ustawionymi flagami."""
    kolejka = zdarzenia_z_figury(punkty_a, ev.PolygonType.SUBJECT) \
        + zdarzenia_z_figury(punkty_b, ev.PolygonType.CLIP)
    heapq.heapify(kolejka)
    status = []
    kawalki = []

    def dodaj_krok(rodzaj, opis, **reszta):
        if kroki is not None:
            kroki.append(Krok(index=len(kroki), rodzaj=rodzaj, opis=opis, **reszta))

    def migawka_statusu():
        return tuple((z.p, z.other.p, litera(z)) for z in status)

    def migawka_kawalkow():
        return tuple((z.p, z.other.p, litera(z), z.in_result) for z in kawalki)

    dodaj_krok(RodzajKroku.START, f"Start zamiatania: {len(kolejka)} zdarzeń w kolejce.")

    while kolejka:
        z = heapq.heappop(kolejka)
        x = z.p.x
        if z.is_left:
            i = 0
            o = odcinek(z)
            while i < len(status) and pred.porownaj_w_statusie(odcinek(status[i]), o, x) < 0:
                i += 1
            status.insert(i, z)
            ustaw_flagi(z, status[i-1] if i > 0 else None)
            ustaw_w_wyniku(z, operacja)
            znalezione = sprawdz_po_wstawieniu(status, x, i)
            kawalki.append(z)
            dodaj_krok(RodzajKroku.ZDARZENIE,
                       f"x={x:g}: wstawianie {litera(z)} {o} na pozycję {i} "
                       f"(in_out={z.in_out}, inside={z.inside}).",
                       x_miotly=x, status=migawka_statusu(), podswietlenie=(z.p,))
        else:
            i = status.index(z.other)
            status.remove(z.other)
            znalezione = sprawdz_po_usunieciu(status, x, i)
            dodaj_krok(RodzajKroku.ZDARZENIE,
                       f"x={x:g}: usuwanie {litera(z)} {odcinek(z.other)} z pozycji {i}.",
                       x_miotly=x, status=migawka_statusu(), podswietlenie=(z.p,))

        for p, z1, z2 in znalezione:
            dodaj_krok(RodzajKroku.PRZECIECIE,
                       f"x={x:g}: przecięcie {p} między {litera(z1)} a {litera(z2)}, "
                       f"podział obu krawędzi.",
                       x_miotly=x, status=migawka_statusu(), podswietlenie=(p,))
            for zz in (z1, z2):
                if p == zz.p or p == zz.other.p:
                    continue
                nowe_prawe, nowe_lewe = ev.podziel(zz, p)
                heapq.heappush(kolejka, nowe_prawe)
                heapq.heappush(kolejka, nowe_lewe)

    ile_w_wyniku = sum(1 for z in kawalki if z.in_result)
    dodaj_krok(RodzajKroku.KONIEC_PODZIALU,
               f"Zakończenie podziału: {len(kawalki)} kawałków, w wyniku {ile_w_wyniku}.",
               kawalki=migawka_kawalkow())
    return kawalki


def wynik_operacji(punkty_a, punkty_b, operacja, kroki=None):
    """Cały algorytm: najpierw zamiatanie, potem składanie."""
    kawalki = zamiatanie(punkty_a, punkty_b, operacja, kroki)
    return skladanie(kawalki, kroki)


if __name__ == "__main__":
    figura_a = [Point(0, 0), Point(1, 2), Point(2, 5), Point(2, 9), Point(0, 5)]
    figura_b = [Point(0.5, 1.5), Point(2, 1), Point(3, 6), Point(-1, 5)]

    pole_a = abs(pred.pole_ze_znakiem(figura_a))
    pole_b = abs(pred.pole_ze_znakiem(figura_b))
    print(f"|A| = {pole_a:.4f}   |B| = {pole_b:.4f}\n")

    wyniki = {}
    for operacja in ev.BooleanOperations:
        kroki = []
        wynik = wynik_operacji(figura_a, figura_b, operacja, kroki)
        wyniki[operacja] = wynik
        print(f"{operacja.name:13s} wielokątów: {len(wynik.polygons)}   "
              f"pole: {wynik.area():8.4f}   kroków: {len(kroki)}")

    suma = wyniki[ev.BooleanOperations.UNION].area()
    czesc = wyniki[ev.BooleanOperations.INTERSECTION].area()
    print(f"\n|A u B| + |A n B| = {suma + czesc:.6f}")
    print(f"|A| + |B|         = {pole_a + pole_b:.6f}")
