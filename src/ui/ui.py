"""Widok okna w tkinter: widgety i rysowanie, bez logiki algorytmu."""

from tkinter import *

SZEROKOSC = 800
WYSOKOSC = 800
MARGINES = 50
PROMIEN = 5

KOLOR_TLA = "#D9DAD5"
KOLOR_PLOTNA = "#F2F2EE"
KOLOR_SIATKI = "#E0E0DA"
FONT_MALY = ("Courier", 12, "bold")
FONT_DUZY = ("Courier", 18, "bold")

KOLORY = [
    ("#1E62D0", "subject (A)"),
    ("#D93025", "clip (B)"),
    ("#188038", "wynik"),
    ("#E37400", "miotła"),
    ("#8E24AA", "status"),
    ("#D93025", "przecięcie"),
]


def _xy(p):
    """Współrzędne punktu — przyjmuje Point albo parę (x, y)."""
    return (p.x, p.y) if hasattr(p, "x") else (p[0], p[1])


class OknoBoolowskie:
    def __init__(self, window: Tk):
        self.window = window
        self.window.title("Suma i przecięcie wielokątów — algorytm zamiatania")
        self.window.config(padx=25, pady=12, bg=KOLOR_TLA)

        self.skala = 1.0
        self.x_min = 0.0
        self.y_min = 0.0

        self.gorny_pasek = Frame(self.window, bg=KOLOR_TLA)
        self.gorny_pasek.grid(row=0, column=0, pady=(0, 4))

        Label(self.gorny_pasek, text="Operacja:", font=FONT_MALY,
              bg=KOLOR_TLA).pack(side=LEFT, padx=(4, 2))
        self.wybrana_operacja = StringVar(value="UNION")
        self.menu_operacji = OptionMenu(
            self.gorny_pasek, self.wybrana_operacja,
            "UNION", "INTERSECTION", "DIFFERENCE", "XOR")
        self.menu_operacji.config(font=FONT_MALY, width=13)
        self.menu_operacji.pack(side=LEFT, padx=(0, 10))

        Label(self.gorny_pasek, text="Edytuj:", font=FONT_MALY,
              bg=KOLOR_TLA).pack(side=LEFT, padx=(4, 2))
        self.wybrana_figura = StringVar(value="subject")
        self.menu_figury = OptionMenu(self.gorny_pasek, self.wybrana_figura,
                                      "subject", "clip")
        self.menu_figury.config(font=FONT_MALY, width=8)
        self.menu_figury.pack(side=LEFT, padx=(0, 10))

        self.przyklad_btn = Button(self.gorny_pasek, text="Następny przykład",
                                   font=FONT_MALY)
        self.przyklad_btn.pack(side=LEFT, padx=3)
        self.wczytaj_btn = Button(self.gorny_pasek, text="Wczytaj plik", font=FONT_MALY)
        self.wczytaj_btn.pack(side=LEFT, padx=3)
        self.zapisz_btn = Button(self.gorny_pasek, text="Zapisz plik", font=FONT_MALY)
        self.zapisz_btn.pack(side=LEFT, padx=3)

        self.pasek_krokow = Frame(self.window, bg=KOLOR_TLA)
        self.pasek_krokow.grid(row=1, column=0, pady=(0, 4))

        self.uruchom_btn = Button(self.pasek_krokow, text="Uruchom", font=FONT_MALY)
        self.uruchom_btn.pack(side=LEFT, padx=3)
        self.krok_btn = Button(self.pasek_krokow, text="Następny krok", font=FONT_MALY)
        self.krok_btn.pack(side=LEFT, padx=3)
        self.wstecz_btn = Button(self.pasek_krokow, text="Poprzedni krok", font=FONT_MALY)
        self.wstecz_btn.pack(side=LEFT, padx=3)
        self.auto_btn = Button(self.pasek_krokow, text="Auto animacja", font=FONT_MALY)
        self.auto_btn.pack(side=LEFT, padx=3)
        self.edytuj_btn = Button(self.pasek_krokow, text="Edytuj figury", font=FONT_MALY)
        self.edytuj_btn.pack(side=LEFT, padx=3)
        self.cofnij_btn = Button(self.pasek_krokow, text="Cofnij wierzchołek",
                                 font=FONT_MALY)
        self.cofnij_btn.pack(side=LEFT, padx=3)
        self.wyczysc_btn = Button(self.pasek_krokow, text="Wyczyść", font=FONT_MALY)
        self.wyczysc_btn.pack(side=LEFT, padx=3)

        self.pasek_legendy = Frame(self.window, bg=KOLOR_TLA)
        self.pasek_legendy.grid(row=2, column=0, pady=(0, 4))
        for kolor, etykieta in KOLORY:
            c = Canvas(self.pasek_legendy, width=14, height=14, bg=KOLOR_TLA,
                       highlightthickness=0)
            c.create_oval(2, 2, 12, 12, fill=kolor, outline="white")
            c.pack(side=LEFT, padx=(6, 2))
            Label(self.pasek_legendy, text=etykieta, font=("Courier", 11, "bold"),
                  bg=KOLOR_TLA).pack(side=LEFT, padx=(0, 6))

        self.status_label = Label(
            self.window,
            text="Klikaj LPM na płótnie, aby dodać wierzchołki. "
                 "Wybierz figurę w menu „Edytuj”.",
            font=FONT_MALY, bg=KOLOR_TLA, wraplength=820, justify=LEFT)
        self.status_label.grid(row=3, column=0, pady=(2, 5))

        self.canvas = Canvas(self.window, width=SZEROKOSC, height=WYSOKOSC,
                             bg=KOLOR_PLOTNA, highlightthickness=2,
                             highlightbackground="#888888")
        self.canvas.grid(row=4, column=0)

        self.wspolrzedne_label = Label(self.window, text="Współrzędne kursora: (0, 0)",
                                       font=("Courier", 11), bg=KOLOR_TLA)
        self.wspolrzedne_label.grid(row=5, column=0, pady=(4, 0))

        self._rysuj_siatke()

    # ------------------------------------------------------------ pomocnicze

    def _rysuj_siatke(self):
        self.canvas.delete("siatka")
        for x in range(100, SZEROKOSC, 100):
            self.canvas.create_line(x, 0, x, WYSOKOSC, fill=KOLOR_SIATKI, tags="siatka")
        for y in range(100, WYSOKOSC, 100):
            self.canvas.create_line(0, y, SZEROKOSC, y, fill=KOLOR_SIATKI, tags="siatka")

    def ustaw_zakres(self, punkty):
        """Dopasowuje przelicznik współrzędnych danych do płótna."""
        if len(punkty) < 2:
            self.skala, self.x_min, self.y_min = 20.0, -10.0, -10.0
            return
        xs, ys = [], []
        for p in punkty:
            x, y = _xy(p)
            xs.append(x)
            ys.append(y)
        rozmiar = SZEROKOSC - 2 * MARGINES
        sx = rozmiar / max(max(xs) - min(xs), 1e-6)
        sy = rozmiar / max(max(ys) - min(ys), 1e-6)
        self.skala = min(sx, sy)
        self.x_min = min(xs)
        self.y_min = min(ys)

    def na_ekran(self, p):
        x, y = _xy(p)
        ex = MARGINES + (x - self.x_min) * self.skala
        ey = WYSOKOSC - MARGINES - (y - self.y_min) * self.skala
        return ex, ey

    def na_dane(self, ex, ey):
        x = self.x_min + (ex - MARGINES) / self.skala
        y = self.y_min + (WYSOKOSC - MARGINES - ey) / self.skala
        return x, y

    def ustaw_status(self, tekst, kolor="#1A1A1A"):
        self.status_label.config(text=tekst, fg=kolor)

    def ustaw_wspolrzedne(self, x, y):
        self.wspolrzedne_label.config(text=f"Współrzędne kursora: ({x:.2f}, {y:.2f})")

    # ------------------------------------------------------------ rysowanie

    def _linia(self, a, b, kolor, grubosc, przerywana=False):
        ea, eb = self.na_ekran(a), self.na_ekran(b)
        self.canvas.create_line(ea[0], ea[1], eb[0], eb[1], fill=kolor,
                                width=grubosc, dash=(6, 4) if przerywana else (),
                                tags="scena")

    def _kropka(self, p, kolor, promien=PROMIEN, obrys="white"):
        ex, ey = self.na_ekran(p)
        self.canvas.create_oval(ex - promien, ey - promien, ex + promien, ey + promien,
                                fill=kolor, outline=obrys, width=1.5, tags="scena")

    def _obrys(self, punkty, kolor, grubosc):
        for i in range(len(punkty)):
            self._linia(punkty[i-1], punkty[i], kolor, grubosc)

    def _wypelnij(self, punkty, kolor):
        if len(punkty) < 3:
            return
        plaskie = []
        for p in punkty:
            plaskie += list(self.na_ekran(p))
        self.canvas.create_polygon(*plaskie, fill=kolor, outline="", tags="scena")

    def odswiez_scene(self, subject, clip, aktywna, gra, krok=None):
        self.canvas.delete("scena")

        if gra and krok is not None:
            self._rysuj_krok(subject, clip, krok)
        else:
            self._rysuj_figury(subject, clip, aktywna)

    def _rysuj_figury(self, subject, clip, aktywna):
        self._wypelnij(subject, "#DCE8F2")
        self._wypelnij(clip, "#F2DCDC")
        self._obrys(subject, "#1E62D0", 3)
        self._obrys(clip, "#D93025", 3)
        for i, p in enumerate(subject):
            r = PROMIEN + 2 if aktywna == "subject" else PROMIEN
            self._kropka(p, "#1E62D0", r)
            self._podpis(p, f"A{i}", "#1E62D0")
        for i, p in enumerate(clip):
            r = PROMIEN + 2 if aktywna == "clip" else PROMIEN
            self._kropka(p, "#D93025", r)
            self._podpis(p, f"B{i}", "#D93025")

    def _podpis(self, p, tekst, kolor):
        ex, ey = self.na_ekran(p)
        self.canvas.create_text(ex + 12, ey - 10, text=tekst,
                                font=("Courier", 10, "bold"), fill=kolor, tags="scena")

    def _rysuj_krok(self, subject, clip, krok):
        self._obrys(subject, "#9aa7b8", 1.5)
        self._obrys(clip, "#c8a0a0", 1.5)

        if krok.wynik is not None and not krok.wynik.is_empty:
            for poly in krok.wynik.polygons:
                self._wypelnij(poly.vertices, "#BFE3C0")
                for h in poly.holes:
                    self._wypelnij(h, KOLOR_PLOTNA)      # dziura = zamaluj tłem
                self._obrys(poly.vertices, "#188038", 3)
                for h in poly.holes:
                    self._obrys(h, "#188038", 3)

        for pierscien in krok.pierscienie:
            self._obrys(pierscien, "#188038", 2.5)

        for a, b, kto, w_wyniku in krok.kawalki:
            if w_wyniku:
                self._linia(a, b, "#188038", 3.5)
            else:
                self._linia(a, b, "#bbbbbb", 1.5)

        for a, b, kto in krok.status:
            self._linia(a, b, "#8E24AA", 2.5)

        if krok.x_miotly is not None:
            ex, _ = self.na_ekran((krok.x_miotly, 0))
            self.canvas.create_line(ex, 0, ex, WYSOKOSC, fill="#E37400", width=2.5,
                                    dash=(8, 4), tags="scena")
            self.canvas.create_text(min(SZEROKOSC - 40, ex + 30), 16,
                                    text=f"x={krok.x_miotly:g}",
                                    font=("Courier", 10, "bold"), fill="#E37400",
                                    tags="scena")

        for p in krok.podswietlenie:
            ex, ey = self.na_ekran(p)
            self.canvas.create_oval(ex - 9, ey - 9, ex + 9, ey + 9, fill="",
                                    outline="#E37400", width=2.5, tags="scena")
