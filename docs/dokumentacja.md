# Część techniczna

## Opis problemu

Dane są dwa wielokąty proste (bez samoprzecięć i bez dziur): **subject** (A)
i **clip** (B). Program wyznacza jedną z czterech figur:

* sumę $A \cup B$,
* przecięcie $A \cap B$,
* różnicę $A \setminus B$,
* różnicę symetryczną $A \oplus B$.

Wymagania, które czynią zadanie nietrywialnym:

* wielokąty mogą być **wklęsłe**,
* wynik może składać się z **kilku rozłącznych części**,
* wynik może mieć **dziury** — nawet gdy oba wejścia ich nie mają
  (suma kształtu U z belką zamykającą wcięcie),
* wynik musi być poprawny także dla figur stykających się wierzchołkiem
  i dla wierzchołka leżącego dokładnie na krawędzi drugiej figury.

Algorytm Martineza–Ruedy–Feito (2009) rozwiązuje wszystkie te przypadki jedną
ścieżką kodu dla czterech operacji; różnią się wyłącznie regułą oznaczania
krawędzi.

## Struktura programu

```
Projket/
├── README.md                  treść zadania
├── docs/
│   ├── algorytm.md            szczegółowy opis działania algorytmu
│   ├── dokumentacja.md        ten plik
│   ├── prezentacja.md         źródło slajdów
│   └── figures/               figury generowane z programu
├── scripts/
│   ├── run_ui.py              uruchomienie okna z katalogu głównego
│   └── export_figures.py      eksport figur do dokumentacji
└── src/
    ├── geometry/              warstwa najniższa — bez wiedzy o algorytmie
    │   ├── point.py           Point: frozen, hashowalny, porównywalny
    │   ├── segment.py         Segment: start/end, y_at(x)
    │   ├── polygon.py         Polygon (z dziurami), MultiPolygon, Ring
    │   └── predicates.py      orientacja, pole, przecięcia, zawieranie
    ├── algorithms/
    │   ├── event.py           SweepEvent, kolejka, podziel, odcinek
    │   ├── trace.py           Krok i RodzajKroku — kontrakt wizualizacji
    │   ├── connect.py         faza CONNECT
    │   └── mrf_algorithm.py   faza SUBDIVIDE + fasada wynik_operacji()
    ├── ui/
    │   ├── ui.py              widok okna (tkinter): widgety i rysowanie
    │   └── app.py             sterownik: mysz, przyciski, wywołania algorytmu
    └── scene.py               sceny: przykłady wbudowane + zapis/odczyt JSON
```

Zasada zależności jest jednostronna:

```
ui ──> algorithms ──> geometry
        │
        └──> scene ──> geometry
```

`geometry` nie importuje niczego z `algorithms` ani z `ui`. Dzięki temu jądro
geometryczne działa bez matplotliba, a predykaty można testować w izolacji.

## Model danych

| typ | pola | rola |
|---|---|---|
| `Point` | `x`, `y` | zamrożony, hashowalny, porównywalny leksykograficznie |
| `Segment` | `start`, `end` | odcinek; `y_at(x)` rzuca wyjątek dla pionowego |
| `Polygon` | `vertices`, `holes`, `edges` | pierścień zewnętrzny CCW, dziury CW |
| `MultiPolygon` | `polygons` | wynik operacji; może być pusty |
| `SweepEvent` | `p`, `is_left`, `polygon_type`, `other`, `in_out`, `inside`, `edge_type`, `in_result` | koniec krawędzi; `other` łączy parę |
| `Step` | `index`, `kind`, `description`, `sweep_x`, `status`, `highlight`, `pieces`, `rings`, `result` | migawka stanu dla wizualizacji |

Trzy decyzje projektowe, które warto uzasadnić:

**`Point` jest hashowalny i porównywalny po wartości.** Faza CONNECT grupuje
krawędzie po wierzchołkach w słowniku; przy haszowaniu po tożsamości dwa punkty
o tych samych współrzędnych byłyby różnymi kluczami i składanie pierścieni by
się rozsypało. Porównanie po wartości jest też warunkiem poprawności
`__hash__`.

**Odcinek jest wyprowadzany ze zdarzenia, nie przechowywany.**
`segment_of(e) = Segment(e.p, e.other.p)`. Dzięki temu podział krawędzi polega
wyłącznie na przelutowaniu pola `other` — status widzi skrócony kawałek
automatycznie i nie ma drugiego źródła prawdy do aktualizacji.

**Wynikiem jest zawsze `MultiPolygon`.** Suma dwóch rozłącznych figur ma dwa
składniki, a różnica kwadratu i kwadratu w nim zawartego ma dziurę. Pojedynczy
`Polygon` nie wyraziłby żadnego z tych przypadków.

**Wejście nie ma dziur.** To świadome ograniczenie zakresu: `Polygon` przyjmuje
dziury tylko jako wynik operacji. Dziury wejściowe wymagałyby walidacji
zagnieżdżenia i orientacji na wejściu, co nie wnosi nic do istoty zadania.

\newpage

## Algorytm

Operacja liczona jest w dwóch fazach. Pełny opis, z wyprowadzeniem flag i
uzasadnieniem każdej struktury, jest w `docs/algorytm.md`; tutaj tylko pojęcia
niezbędne do czytania kodu.

**SUBDIVIDE (zamiatanie).** Pionowa miotła przesuwa się od lewej do prawej.
Kolejka zdarzeń to kopiec po współrzędnych, a status to lista krawędzi aktualnie
przecinanych przez miotłę, uporządkowana od dołu do góry. Kolejność w statusie
liczona jest przy bieżącym położeniu miotły, bo krawędzie mijają się w punktach
przecięć. Jeden odcinek reprezentują dwa zdarzenia spięte polem `other`, a odcinek
jest wyprowadzany ze zdarzenia, więc podział to wyłącznie przepięcie `other`.

Wystarczy sprawdzać pary, które właśnie stały się sąsiednie: dwie przy wstawieniu
lewego zdarzenia, jedną przy usunięciu prawego. Przyjęte przecięcie dzieli obie
krawędzie i dokłada zdarzenia do kolejki.

**Flagi.** Przy wstawianiu lewego zdarzenia, z sąsiada bezpośrednio poniżej,
liczone są dwie wartości: `in_out` (czy krawędź jest wyjściem z własnej figury)
oraz `inside` (czy leży wewnątrz drugiej figury).

**`in_result`.** Kawałek trafia do wyniku, gdy przynależność do wyniku różni się
po jego dwóch stronach. Stąd suma bierze kawałki z `not inside`, przecięcie
z `inside`, różnica z `not inside` dla subjecta i `inside` dla clipa, a xor
wszystkie.

**CONNECT.** Z oznaczonych krawędzi powstaje słownik sąsiedztwa, po którym
przechodzone są łańcuchy aż do domknięcia pierścienia. W położeniu ogólnym w
wierzchołku zostaje jedna krawędź do wyboru; przy większej liczbie decyduje
porządek kątowy. Pierścień jest dziurą, gdy obejmuje go nieparzysta liczba innych
pierścieni. Wynikiem jest `MultiPolygon`.

**Ślad.** Obie fazy dokładają obiekty `Krok` z pełnym stanem geometrii, więc
dowolny krok daje się narysować niezależnie — to obsługuje krok w tył i animację.

## Złożoność obliczeniowa

Oryginał: O((n + k) log n), gdzie n to liczba krawędzi obu figur, a k liczba
przecięć — przy statusie jako zrównoważonym drzewie.

W tej implementacji status jest zwykłą listą, więc wstawienie i `index()` są
O(n). Łącznie O(n² + n·k). Dla danych edukacyjnych (kilkanaście krawędzi) to
mikrosekundy, natomiast ryzyko błędu we własnym drzewie jest duże. Kompromis
jest świadomy i opisany, nie jest niedopatrzeniem.

## Wymagania techniczne

* Python 3.12 lub nowszy,
* tkinter — w bibliotece standardowej, potrzebny do okna interaktywnego,
* matplotlib — tylko dla `scripts/export_figures.py` (figury do dokumentacji),
* wyświetlacz dla trybu interaktywnego.

Okno nie wymaga żadnych zależności spoza biblioteki standardowej.

### Instalacja i uruchomienie

```bash
cd Projket

python scripts/run_ui.py          # okno interaktywne
python scripts/export_figures.py  # figury do dokumentacji (wymaga matplotlib)
pip install matplotlib            # tylko jeśli potrzebujesz figur
```

Alternatywnie, z katalogu `src`: `python -m ui.app`, `python -m algorithms.mrf_algorithm`.

# Część użytkownika

## Uruchomienie i widok okna

Okno jest zbudowane w tkinter. U góry są dwa paski: wybór operacji i edytowanej
figury (menu rozwijane) oraz przyciski przykładów i plików; niżej pasek
krokowania (Uruchom, Następny krok, Poprzedni krok, Auto animacja, Edytuj
figury, Cofnij wierzchołek, Wyczyść). Pod nimi legenda kolorów, etykieta statusu
z opisem bieżącego kroku, płótno 800×800 z siatką, a na samym dole współrzędne
kursora w układzie danych.

## Rysowanie wielokątów myszą

1. Wybierz figurę w panelu **Edytuj figurę** (`subject` lub `clip`).
2. Klikaj **lewym przyciskiem** na płótnie — każdy klik dodaje wierzchołek.
   Wielokąt jest domykany automatycznie, gdy ma co najmniej trzy wierzchołki.
3. **Przeciągnij** istniejący wierzchołek, żeby go przesunąć (chwytanie działa
   w promieniu kilku pikseli, niezależnie od powiększenia).
4. **Prawy przycisk** cofa ostatni wierzchołek; przycisk **Wyczyść figurę**
   usuwa całą aktywną figurę.

W każdej chwili można wrócić do edycji przyciskiem **Edytuj** lub klawiszem Esc.

## Wybór operacji i uruchomienie

Operację wybiera się w panelu **Operacja**: UNION, INTERSECTION, DIFFERENCE,
XOR. Przycisk **Uruchom** (albo Enter) liczy wynik i przechodzi do trybu
krokowania.

Jeżeli krawędzie obu figur leżą na jednej prostej i nakładają się, program nie
zwróci błędnego wyniku — pokaże komunikat, których krawędzi dotyczy problem,
i poprosi o przesunięcie jednej z figur.

## Krokowanie po algorytmie

* **Następny krok** / **Poprzedni krok** — pojedynczy krok w przód i w tył,
* **Auto animacja** — odtwarza kroki co 0,3 s; ponowne kliknięcie zatrzymuje,
  a kliknięcie na ostatnim kroku zaczyna od nowa,
* **Edytuj figury** — powrót do rysowania myszą,
* pasek statusu nad płótnem opisuje po polsku, co wydarzyło się w danym kroku,
  wraz z numerem kroku i ich łączną liczbą.

Co widać na rysunku w poszczególnych fazach:

| element rysunku | znaczenie |
|---|---|
| pomarańczowa przerywana linia | pozycja miotły |
| fioletowe odcinki | zawartość statusu (krawędzie przecinane teraz) |
| zielone odcinki | kawałki oznaczone jako należące do wyniku |
| szare odcinki | kawałki odrzucone dla tej operacji |
| pomarańczowy okrąg | punkt wyróżniony w tym kroku (przecięcie, wstawienie) |
| zielone wypełnienie | gotowy wynik, z dziurami |

## Przykłady i pliki JSON

Przycisk **Następny przykład** przewija dziesięć wbudowanych scenariuszy,
w tym sumę z dziurą i przypadki styku.

Scenę można zapisać i wczytać przyciskami **Zapisz JSON** / **Wczytaj JSON**.
Format:

```json
{
  "name": "dwa kwadraty",
  "op": "UNION",
  "subject": [[0, 0], [4, 0], [4, 4], [0, 4]],
  "clip":    [[2, 2], [6, 2], [6, 6], [2, 6]]
}
```

Pierścień jest otwarty — pierwszy wierzchołek nie jest powtarzany na końcu.

# Sprawozdanie

## Opis problemu i podejścia

Trudność zadania nie leży w geometrii analitycznej, tylko w liczbie przypadków
brzegowych: wklęsłość, wiele składników wyniku, dziury powstające z figur bez
dziur, styki i współliniowość. Naiwne podejścia (np. Sutherlanda–Hodgmana)
wymagają wypukłego clippera i nie dają dziur, dlatego wybrano algorytm
zamiatania płaszczyzny Martineza–Ruedy–Feito.

Najważniejsze decyzje i ich konsekwencje:

* **zdarzenia zamiast odcinków** — krawędź wchodzi do statusu i wychodzi z niego
  w różnych momentach, więc musi być dwoma obiektami w kolejce,
* **status porządkowany przy bieżącym `x`** — porządek zmienia się w trakcie
  biegu, dlatego nie można użyć struktury sortującej po stałym kluczu,
* **dzielenie krawędzi w punkcie przecięcia** — bez tego status rozjeżdża się po
  pierwszym skrzyżowaniu i wszystkie późniejsze wyniki są błędne,
* **pełne migawki stanu w śladzie** — cena to pamięć O(kroki × krawędzie),
  zysk to swobodne krokowanie w obie strony.

## Scenariusze testowe i uzyskane wyniki

Weryfikacja sprawdza każdą scenę i każdą operację na dwa
niezależne sposoby:

1. **tożsamości na polach** — $|A \cup B| + |A \cap B| = |A| + |B|$,
   $|A \setminus B| = |A| - |A \cap B|$, $|A \oplus B| = |A| + |B| - 2|A \cap B|$,
2. **próbkowanie punktowe** — dla siatki punktów przynależność do wyniku jest
   porównywana z oraklem ray-casting liczonym wprost na figurach wejściowych,
   bez udziału algorytmu Martineza.

Łącznie 144 000 próbek punktowych oraz dodatkowe 100 000 w tabeli poniżej;
**zero niezgodności**.

\begin{figure}[H]
\centering
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/01_start_zamiatania.png}
  \caption{Start zamiatania: kolejka zdarzeń i pusty status.}
\end{minipage}\hfill
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/02_przeciecie.png}
  \caption{Wykryte przecięcie i podział obu krawędzi.}
\end{minipage}
\end{figure}

\begin{figure}[H]
\centering
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/03_podzial_kawalki.png}
  \caption{Kawałki po podziale: zielone w wyniku, szare odrzucone.}
\end{minipage}\hfill
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/04_wynik_suma.png}
  \caption{Złożony wynik sumy.}
\end{minipage}
\end{figure}

\newpage

| scenariusz | operacja | wielokątów | dziur | pole | niezgodności |
|---|---|---:|---:|---:|---:|
| dwa kwadraty nachodzące | UNION | 1 | 0 | 28.0000 | 0 / 2500 |
| dwa kwadraty nachodzące | INTERSECTION | 1 | 0 | 4.0000 | 0 / 2500 |
| dwa kwadraty nachodzące | DIFFERENCE | 1 | 0 | 12.0000 | 0 / 2500 |
| dwa kwadraty nachodzące | XOR | 2 | 0 | 24.0000 | 0 / 2500 |
| rozłączne | UNION | 2 | 0 | 8.0000 | 0 / 2500 |
| rozłączne | INTERSECTION | 0 | 0 | 0.0000 | 0 / 2500 |
| rozłączne | DIFFERENCE | 1 | 0 | 4.0000 | 0 / 2500 |
| rozłączne | XOR | 2 | 0 | 8.0000 | 0 / 2500 |
| jeden w drugim | UNION | 1 | 0 | 64.0000 | 0 / 2500 |
| jeden w drugim | INTERSECTION | 1 | 0 | 16.0000 | 0 / 2500 |
| jeden w drugim | DIFFERENCE | 1 | 1 | 48.0000 | 0 / 2500 |
| jeden w drugim | XOR | 1 | 1 | 48.0000 | 0 / 2500 |
| U + belka | UNION | 1 | 1 | 18.0000 | 0 / 2500 |
| U + belka | INTERSECTION | 2 | 0 | 2.0000 | 0 / 2500 |
| U + belka | DIFFERENCE | 1 | 0 | 8.0000 | 0 / 2500 |
| U + belka | XOR | 2 | 0 | 16.0000 | 0 / 2500 |
| wklęsłe L + trójkąt | UNION | 1 | 0 | 58.3667 | 0 / 2500 |
| wklęsłe L + trójkąt | INTERSECTION | 1 | 0 | 26.6333 | 0 / 2500 |
| wklęsłe L + trójkąt | DIFFERENCE | 3 | 0 | 12.3667 | 0 / 2500 |
| wklęsłe L + trójkąt | XOR | 5 | 0 | 31.7333 | 0 / 2500 |
| sześciokąt + czworokąt | UNION | 1 | 0 | 15.6131 | 0 / 2500 |
| sześciokąt + czworokąt | INTERSECTION | 1 | 0 | 5.6369 | 0 / 2500 |
| sześciokąt + czworokąt | DIFFERENCE | 2 | 0 | 3.8631 | 0 / 2500 |
| sześciokąt + czworokąt | XOR | 4 | 0 | 9.9762 | 0 / 2500 |
| krzyż + romb | UNION | 1 | 0 | 62.0667 | 0 / 2500 |
| krzyż + romb | INTERSECTION | 1 | 0 | 43.4333 | 0 / 2500 |
| krzyż + romb | DIFFERENCE | 6 | 0 | 1.5667 | 0 / 2500 |
| krzyż + romb | XOR | 2 | 0 | 18.6333 | 0 / 2500 |
| styk wierzchołkiem | UNION | 2 | 0 | 8.0000 | 0 / 2500 |
| styk wierzchołkiem | INTERSECTION | 0 | 0 | 0.0000 | 0 / 2500 |
| styk wierzchołkiem | DIFFERENCE | 1 | 0 | 4.0000 | 0 / 2500 |
| styk wierzchołkiem | XOR | 2 | 0 | 8.0000 | 0 / 2500 |
| wierzchołek na krawędzi | UNION | 1 | 0 | 16.0000 | 0 / 2500 |
| wierzchołek na krawędzi | INTERSECTION | 1 | 0 | 1.0000 | 0 / 2500 |
| wierzchołek na krawędzi | DIFFERENCE | 1 | 0 | 15.0000 | 0 / 2500 |
| wierzchołek na krawędzi | XOR | 1 | 0 | 15.0000 | 0 / 2500 |

Wiersze z dziurami potwierdzają dwa nietrywialne przypadki: różnica kwadratu
i kwadratu w nim zawartego daje pierścień, a suma kształtu U z belką zamyka
wcięcie w dziurę — mimo że żadne z wejść dziury nie ma.

\begin{figure}[H]
\centering
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/05_wynik_przeciecie.png}
  \caption{Wynik przecięcia sześciokąta z czworokątem.}
\end{minipage}\hfill
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/06_wynik_z_dziura.png}
  \caption{Suma kształtu U z belką: dziura z figur bez dziur.}
\end{minipage}
\end{figure}

\begin{figure}[H]
\centering
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/07_wynik_roznica.png}
  \caption{Różnica: kwadrat z kwadratem w środku daje pierścień.}
\end{minipage}\hfill
\begin{minipage}{0.48\textwidth}
  \centering
  \includegraphics[width=\textwidth]{figures/08_podzial_krzyz.png}
  \caption{Podział krzyża z rombem: wiele przecięć naraz.}
\end{minipage}
\end{figure}

\newpage

## Przypadki degeneracyjne

| przypadek | zachowanie programu |
|---|---|
| figury rozłączne | poprawny wynik, w tym pusty dla przecięcia |
| styk wierzchołkiem | poprawny wynik; porządek kątowy w CONNECT rozstrzyga cztery krawędzie w punkcie styku |
| wierzchołek na krawędzi | poprawny wynik dla wszystkich czterech operacji |
| krawędź pionowa | poprawny wynik; konwencja pozycji pionowej w statusie to jej dolny koniec |
| **nakładanie się krawędzi współliniowych** | **nieobsłużone** — zgłaszany `CollinearOverlapError` z nazwami krawędzi zamiast cicho błędnego wyniku |

Ostatni wiersz jest jedyną luką funkcjonalną. Obsługa wymaga pola `edge_type`
(SAME_TRANSITION / DIFFERENT_TRANSITION / NON_CONTRIBUTING) i osobnej gałęzi
tablicy `in_result`; wykrywanie już istnieje (`predicates.collinear_overlap`),
brak decyzji o oznaczeniu.

## Ograniczenia i możliwy rozwój

* nakładanie współliniowe — jak wyżej,
* dziury w danych wejściowych — świadomie poza zakresem,
* status jako lista daje O(n² + n·k); zrównoważone drzewo z komparatorem
  zależnym od `x` obniżyłoby to do O((n + k) log n),
* brak deduplikacji identycznych scen w śladzie — przy bardzo dużych figurach
  pamięć śladu rośnie liniowo z liczbą kroków.

# Bibliografia

## Źródła wiedzy o algorytmie

1. F. Martínez, A. Rueda, F. R. Feito, *A new algorithm for computing Boolean
   operations on polygons*, Computers & Geosciences, 2009.
   *(tom, zeszyt, strony i DOI uzupełnić z oryginalnej publikacji)*
2. J. O'Rourke, *Computational Geometry in C*, Cambridge University Press —
   predykaty orientacji, pole ze znakiem i test zawierania punktu.

## Inspiracje programistyczne

3. Własna implementacja algorytmu Bentleya-Ottmanna do wyznaczania przecięć
   odcinków (ćwiczenie 4 z przedmiotu Algorytmy Geometryczne) — stąd struktura
   miotły, kolejka zdarzeń na kopcu i porządek w statusie zależny od położenia
   miotły. Niniejszy projekt rozszerza ją o pary zdarzeń spięte wskazaniem,
   flagi wejścia/wyjścia i decyzję o przynależności do wyniku.
4. Dokumentacja tkinter — obsługa zdarzeń myszy, `Canvas`, widgety.
5. Dokumentacja matplotlib — rysowanie figur do tego dokumentu
   (`scripts/export_figures.py`), używana wyłącznie do eksportu obrazów.
