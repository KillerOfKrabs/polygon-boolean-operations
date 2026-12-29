# Projekt: Suma i iloczyn (przecięcie) wielokątów

## Cel i zakres projektu
Program realizuje operacje logiczne na wielokątach (zadawanych przez użytkownika):
- wyznaczanie **sumy** wielokątów ($A \cup B$),
- wyznaczanie **iloczynu / przecięcia** wielokątów ($A \cap B$).

### Wymagania funkcjonalne
- Interfejs umożliwiający użytkownikowi odpowiednie zadawanie wielokątów wejściowych.
- **Wizualizacja krok po kroku:** graficzna prezentacja etapów działania algorytmu dla wybranych przykładów (w celach edukacyjnych i objaśniających).
- *(Wersja rozszerzona)* Implementacja i porównanie dwóch różnych algorytmów wyznaczania sumy oraz przecięcia wielokątów.

---

## Kryteria oceny i składowe projektu
Punktacja obejmuje trzy główne elementy:
1. **Program** – poprawność rozwiązania, architektura oraz „podejście do tematu”.
2. **Dokumentacja**.
3. **Prezentacja**.

> **Uwaga:** Brak przygotowanej prezentacji wiąże się z utratą punktów za prezentację oraz dodatkowymi karami.

---

## Wymagania dotyczące dokumentacji
Dokumentacja projektu musi zawierać trzy części:
- **a) Część techniczna (skrótowo):** opis struktury programu, podstawowych modułów oraz wymagań technicznych.
- **b) Część użytkownika:** instrukcja uruchamiania programu oraz korzystania ze wszystkich jego funkcji.
- **c) Sprawozdanie:** opis problemu, przeprowadzone testy oraz uzyskane wyniki.
- **Bibliografia:** wykaz źródeł, z których czerpano wiedzę na temat algorytmów oraz inspiracji programistycznych.

---

## Wymagania dotyczące prezentacji
- **Dane autora:** imię i nazwisko na slajdzie tytułowym.
- **Zakres merytoryczny:** przedstawienie problemu oraz opis algorytmu (na slajdach musi znaleźć się **pełny opis**, choć podczas wystąpienia można go omówić skrótowo).
- **Demo na żywo:** zaprezentowanie działającego programu.
- **Bibliografia:** źródła wiedzy i inspiracji programistycznych (analogicznie jak w dokumentacji).

---

# Implementacja

## Algorytm

Zamiatanie płaszczyzny wg Martineza–Ruedy–Feito (*A new algorithm for computing
Boolean operations on polygons*, Computers & Geosciences, 2009), w dwóch fazach:
SUBDIVIDE (podział krawędzi w przecięciach + flagi) i CONNECT (złożenie
pierścieni). Szczegółowy opis działania, z wyprowadzeniem flag: `docs/algorytm.md`.

Zakres: cztery operacje (UNION, INTERSECTION, DIFFERENCE, XOR), wielokąty
wklęsłe, wynik wieloczęściowy i z dziurami. **Wejście bez dziur** — świadome
ograniczenie zakresu.

## Struktura

```
src/
├── geometry/      Point, Segment, Polygon/MultiPolygon, predykaty (bez wiedzy o algorytmie)
├── algorithms/    event.py (zdarzenia, kolejka, podział), mrf_algorithm.py (zamiatanie),
│                  connect.py (CONNECT), trace.py (ślad kroków)
├── ui/ui.py       widok okna (tkinter)
├── ui/app.py      sterownik: mysz, przyciski, krokowanie
└── scene.py       sceny wbudowane + zapis/odczyt JSON

scripts/
├── run_ui.py          uruchomienie okna
└── export_figures.py  figury do dokumentacji

docs/
├── algorytm.md        szczegółowy opis algorytmu
├── dokumentacja.md    część techniczna + użytkownika + sprawozdanie
├── prezentacja.md     źródło slajdów
└── figures/           wygenerowane figury
```

## Uruchamianie

```bash
python scripts/run_ui.py           # okno interaktywne (tkinter, bez zależności)
python scripts/export_figures.py   # figury do dokumentacji (wymaga matplotlib)
```

## Stan weryfikacji

Weryfikacja: 10 scenariuszy × 4 operacje, tożsamości pól
(włączanie–wyłączanie) oraz próbkowanie punktowe kontra niezależny orakiel
ray-casting — **0 niezgodności**.

Jedyne znane ograniczenie: nakładanie się krawędzi współliniowych. Program
zgłasza wtedy jawny `CollinearOverlapError` zamiast zwrócić cicho błędny wynik.
