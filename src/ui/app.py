"""Sterownik okna: stan figur, mysz, przyciski i wywoływanie algorytmu.

Uruchamianie: python scripts/run_ui.py  albo  cd src && python -m ui.app
"""

from tkinter import Tk, filedialog
from pathlib import Path

from geometry.point import Point
from algorithms.event import BooleanOperations
from algorithms.mrf_algorithm import wynik_operacji, CollinearOverlapError
from scene import SAMPLES, Scene, load_scene, save_scene
from ui.ui import OknoBoolowskie, PROMIEN

PROMIEN_CHWYTANIA = PROMIEN + 4
CO_AUTO_MS = 300


class Sterownik:
    def __init__(self, window: Tk):
        self.ui = OknoBoolowskie(window)
        self.window = window

        przyklad = SAMPLES[0]
        self.subject = list(przyklad.subject)
        self.clip = list(przyklad.clip)
        self.nr_przykladu = 0

        self.kroki = []
        self.indeks = 0
        self.gra = False
        self.przeciagany = None
        self._after = None

        self.ui.canvas.bind("<Button-1>", self.klikniecie)
        self.ui.canvas.bind("<B1-Motion>", self.ruch_przy_trzymaniu)
        self.ui.canvas.bind("<ButtonRelease-1>", self.koniec_przeciagania)
        self.ui.canvas.bind("<Button-3>", lambda e: self.cofnij())
        self.ui.canvas.bind("<Motion>", self.ruch)

        self.ui.uruchom_btn.config(command=self.uruchom)
        self.ui.krok_btn.config(command=self.nastepny_krok)
        self.ui.wstecz_btn.config(command=self.poprzedni_krok)
        self.ui.auto_btn.config(command=self.przelacz_auto)
        self.ui.edytuj_btn.config(command=self.edytuj)
        self.ui.cofnij_btn.config(command=self.cofnij)
        self.ui.wyczysc_btn.config(command=self.wyczysc)
        self.ui.przyklad_btn.config(command=self.nastepny_przyklad)
        self.ui.zapisz_btn.config(command=self.zapisz)
        self.ui.wczytaj_btn.config(command=self.wczytaj)
        self.ui.wybrana_operacja.trace_add("write", self.zmieniono_cos)
        self.ui.wybrana_figura.trace_add("write", self.zmieniono_cos)

        self.odswiez()

    # ----------------------------------------------------------- pomocnicze

    def figura(self):
        """Figura wybrana w menu — czytana w chwili użycia, nie z kopii."""
        if self.ui.wybrana_figura.get() == "clip":
            return self.clip
        return self.subject

    def zmieniono_cos(self, *args):
        self.zatrzymaj_auto()
        self.gra = False
        self.kroki = []
        self.indeks = 0
        self.odswiez()

    def odswiez(self):
        self.ui.ustaw_zakres(self.subject + self.clip)
        krok = self.kroki[self.indeks] if self.gra and self.kroki else None
        self.ui.odswiez_scene(self.subject, self.clip,
                              self.ui.wybrana_figura.get(), self.gra, krok)
        if krok is not None:
            self.ui.ustaw_status(f"[{krok.index + 1}/{len(self.kroki)}] {krok.opis}")

    # ------------------------------------------------------------------ mysz

    def trafiony_wierzcholek(self, mx, my):
        for i, p in enumerate(self.figura()):
            ex, ey = self.ui.na_ekran(p)
            if (ex - mx) ** 2 + (ey - my) ** 2 <= PROMIEN_CHWYTANIA ** 2:
                return i
        return None

    def klikniecie(self, event):
        if self.gra:
            return
        idx = self.trafiony_wierzcholek(event.x, event.y)
        if idx is not None:
            self.przeciagany = idx
        else:
            x, y = self.ui.na_dane(event.x, event.y)
            self.figura().append(Point(x, y))
            self.odswiez()

    def ruch(self, event):
        x, y = self.ui.na_dane(event.x, event.y)
        self.ui.ustaw_wspolrzedne(x, y)

    def ruch_przy_trzymaniu(self, event):
        if self.przeciagany is None or self.gra:
            return
        x, y = self.ui.na_dane(event.x, event.y)
        figura = self.figura()
        if 0 <= self.przeciagany < len(figura):
            figura[self.przeciagany] = Point(x, y)
            self.odswiez()

    def koniec_przeciagania(self, event):
        self.przeciagany = None

    # -------------------------------------------------------------- przyciski

    def uruchom(self):
        self.zatrzymaj_auto()
        if len(self.subject) < 3 or len(self.clip) < 3:
            self.ui.ustaw_status(
                "Każda figura musi mieć co najmniej 3 wierzchołki "
                f"(subject: {len(self.subject)}, clip: {len(self.clip)}).", "#D93025")
            return
        operacja = BooleanOperations[self.ui.wybrana_operacja.get()]
        kroki = []
        try:
            wynik_operacji(self.subject, self.clip, operacja, kroki)
        except CollinearOverlapError as blad:
            self.ui.ustaw_status(f"Nie można policzyć: {blad}", "#D93025")
            return
        except ValueError as blad:
            self.ui.ustaw_status(f"Błąd danych: {blad}", "#D93025")
            return
        self.kroki = kroki
        self.indeks = 0
        self.gra = True
        self.odswiez()

    def nastepny_krok(self):
        if self.gra and self.indeks < len(self.kroki) - 1:
            self.indeks += 1
            self.odswiez()

    def poprzedni_krok(self):
        if self.gra and self.indeks > 0:
            self.indeks -= 1
            self.odswiez()

    def przelacz_auto(self):
        if self._after is not None:
            self.zatrzymaj_auto()
            return
        if not self.gra:
            self.uruchom()
            if not self.gra:
                return
        if self.indeks >= len(self.kroki) - 1:
            self.indeks = 0          # na końcu zaczynamy animację od nowa
        self.ui.auto_btn.config(text="Zatrzymaj")
        self._petla_auto()

    def _petla_auto(self):
        if self.indeks < len(self.kroki) - 1:
            self.indeks += 1
            self.odswiez()
            self._after = self.window.after(CO_AUTO_MS, self._petla_auto)
        else:
            self.zatrzymaj_auto()

    def zatrzymaj_auto(self):
        if self._after is not None:
            self.window.after_cancel(self._after)
            self._after = None
        self.ui.auto_btn.config(text="Auto animacja")

    def edytuj(self):
        self.zatrzymaj_auto()
        self.gra = False
        self.kroki = []
        self.indeks = 0
        self.ui.ustaw_status("Tryb edycji — klikaj LPM, aby dodawać wierzchołki.")
        self.odswiez()

    def cofnij(self):
        if self.gra:
            return
        if self.figura():
            self.figura().pop()
            self.odswiez()

    def wyczysc(self):
        if self.gra:
            return
        self.figura().clear()
        self.odswiez()

    def nastepny_przyklad(self):
        self.nr_przykladu = (self.nr_przykladu + 1) % len(SAMPLES)
        self.wczytaj_scene(SAMPLES[self.nr_przykladu])

    def wczytaj_scene(self, scena: Scene):
        self.zatrzymaj_auto()
        self.subject = list(scena.subject)
        self.clip = list(scena.clip)
        self.gra = False
        self.kroki = []
        self.indeks = 0
        self.ui.wybrana_operacja.set(scena.op.name)
        self.ui.ustaw_status(f"Wczytano przykład: {scena.name}")
        self.odswiez()

    def zapisz(self):
        sciezka = filedialog.asksaveasfilename(defaultextension=".json",
                                               filetypes=[("JSON", "*.json")])
        if not sciezka:
            return
        scena = Scene(name="scena z okna", subject=tuple(self.subject),
                      clip=tuple(self.clip),
                      op=BooleanOperations[self.ui.wybrana_operacja.get()])
        save_scene(scena, Path(sciezka))
        self.ui.ustaw_status(f"Zapisano: {sciezka}")

    def wczytaj(self):
        sciezka = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not sciezka:
            return
        try:
            self.wczytaj_scene(load_scene(Path(sciezka)))
        except Exception as blad:                        # noqa: BLE001
            self.ui.ustaw_status(f"Nie udało się wczytać: {blad}", "#D93025")


def main() -> int:
    window = Tk()
    Sterownik(window)
    window.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
