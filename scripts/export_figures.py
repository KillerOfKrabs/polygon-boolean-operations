from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

import matplotlib.pyplot as plt

from algorithms.mrf_algorithm import wynik_operacji
from algorithms.trace import RodzajKroku
from scene import get_sample

KOLOR = {
    "subject": "#1E62D0",
    "clip": "#D93025",
    "wynik": "#188038",
    "miotla": "#E37400",
    "status": "#8E24AA",
    "odrzucone": "#bbbbbb",
}

# (scena, rodzaj kroku, pierwszy/ostatni taki krok, nazwa pliku)
JOBS = [
    ("dwa kwadraty nachodzace", RodzajKroku.START, "first", "01_start_zamiatania"),
    ("dwa kwadraty nachodzace", RodzajKroku.PRZECIECIE, "first", "02_przeciecie"),
    ("dwa kwadraty nachodzace", RodzajKroku.KONIEC_PODZIALU, "first", "03_podzial_kawalki"),
    ("dwa kwadraty nachodzace", RodzajKroku.WYNIK, "last", "04_wynik_suma"),
    ("dwa kwadraty - przeciecie", RodzajKroku.WYNIK, "last", "05_wynik_przeciecie"),
    ("U + belka (suma z dziura)", RodzajKroku.WYNIK, "last", "06_wynik_z_dziura"),
    ("jeden w drugim", RodzajKroku.WYNIK, "last", "07_wynik_roznica"),
    ("krzyz + romb", RodzajKroku.KONIEC_PODZIALU, "first", "08_podzial_krzyz"),
]


def obrys(ax, punkty, kolor, lw, alpha=1.0):
    if len(punkty) < 2:
        return
    xs = [p.x for p in punkty] + [punkty[0].x]
    ys = [p.y for p in punkty] + [punkty[0].y]
    ax.plot(xs, ys, "-", color=kolor, lw=lw, alpha=alpha)


def wypelnij(ax, pierscienie, kolor, alpha):
    from matplotlib.path import Path as MplPath
    from matplotlib.patches import PathPatch
    verts, codes = [], []
    for r in pierscienie:
        if len(r) < 3:
            continue
        verts += [(p.x, p.y) for p in r] + [(r[0].x, r[0].y)]
        codes += [MplPath.MOVETO] + [MplPath.LINETO] * (len(r) - 1) + [MplPath.CLOSEPOLY]
    if verts:
        ax.add_patch(PathPatch(MplPath(verts, codes), facecolor=kolor,
                               alpha=alpha, edgecolor="none"))


def narysuj(ax, scena, krok):
    ax.clear()
    ax.set_aspect("equal")
    ax.grid(alpha=0.25, lw=0.6)

    if krok.wynik is not None and not krok.wynik.is_empty:
        for poly in krok.wynik.polygons:
            wypelnij(ax, poly.rings(), KOLOR["wynik"], 0.30)
        for poly in krok.wynik.polygons:
            obrys(ax, poly.vertices, KOLOR["wynik"], 2.2)
            for h in poly.holes:
                obrys(ax, h, KOLOR["wynik"], 2.2)

    for pierscien in krok.pierscienie:
        obrys(ax, pierscien, KOLOR["wynik"], 2.0, 0.9)

    for a, b, kto, w_wyniku in krok.kawalki:
        kolor = KOLOR["wynik"] if w_wyniku else KOLOR["odrzucone"]
        ax.plot([a.x, b.x], [a.y, b.y], "-", color=kolor,
                lw=2.0 if w_wyniku else 1.1)

    for a, b, kto in krok.status:
        ax.plot([a.x, b.x], [a.y, b.y], "-", color=KOLOR["status"], lw=1.6, alpha=0.85)

    if krok.x_miotly is not None:
        y0, y1 = ax.get_ylim()
        ax.plot([krok.x_miotly, krok.x_miotly], [y0, y1], "-",
                color=KOLOR["miotla"], lw=1.3, alpha=0.85)

    obrys(ax, scena.subject, KOLOR["subject"], 1.1, 0.4)
    obrys(ax, scena.clip, KOLOR["clip"], 1.1, 0.4)

    if krok.podswietlenie:
        ax.plot([p.x for p in krok.podswietlenie], [p.y for p in krok.podswietlenie],
                "o", color=KOLOR["miotla"], ms=11, mfc="none", mew=2.4)

    ax.set_title(krok.opis, fontsize=8)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path,
                        default=Path(__file__).resolve().parent.parent / "docs" / "figures")
    parser.add_argument("--dpi", type=int, default=200)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    for nazwa, rodzaj, ktory, plik in JOBS:
        scena = get_sample(nazwa)
        kroki = []
        wynik_operacji(list(scena.subject), list(scena.clip), scena.op, kroki)
        indeksy = [i for i, k in enumerate(kroki) if k.rodzaj is rodzaj]
        i = indeksy[0] if ktory == "first" else indeksy[-1]

        fig, ax = plt.subplots(figsize=(7, 6))
        narysuj(ax, scena, kroki[i])
        fig.savefig(args.out / f"{plik}.png", dpi=args.dpi, bbox_inches="tight")
        plt.close(fig)
        print(f"  {plik + '.png':28s} krok {i + 1}/{len(kroki)}  ({rodzaj.name})")

    print(f"\nZapisano {len(JOBS)} figur do {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
