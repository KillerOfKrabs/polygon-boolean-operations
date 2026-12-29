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

Algorytm działa w dwóch fazach: SUBDIVIDE (zamiatanie i podział) oraz CONNECT
(złożenie pierścieni). Cztery operacje różnią się wyłącznie regułą oznaczania
krawędzi, więc cała geometria liczona jest raz.

### Zamiatanie: co się zmienia i kiedy

Pionowa miotła przesuwa się od lewej do prawej. Zbiór krawędzi przecinanych
przez miotłę, uporządkowany od dołu do góry, nazywamy **statusem**. Status
zmienia się wyłącznie w trzech momentach:

1. miotła dochodzi do lewego końca krawędzi — krawędź wchodzi do statusu,
2. miotła dochodzi do prawego końca — krawędź wychodzi ze statusu,
3. miotła dochodzi do przecięcia — dwie krawędzie zamieniają się kolejnością.

Między tymi punktami status jest stały, więc algorytm zatrzymuje się tylko
w nich. Te punkty to **zdarzenia**.

Druga własność jest ważniejsza: dwie krawędzie mogą się przeciąć tylko wtedy,
gdy w pewnym momencie sąsiadują w statusie. Dlatego przy każdej zmianie
sprawdzane są wyłącznie nowo powstałe pary sąsiadów, a nie wszystkie pary
krawędzi — stąd złożoność zależna od liczby przecięć, a nie od kwadratu liczby
krawędzi.

### Zdarzenia i struktury

Jeden odcinek daje dwa zdarzenia — lewy i prawy koniec — spięte polem `other`.
Para `(e, e.other)` opisuje krawędź kompletnie, więc odcinek jest wyprowadzany
ze zdarzenia (`Segment(e.p, e.other.p)`), a nie przechowywany obok niego.
Dzięki temu podział krawędzi polega wyłącznie na zmianie pola `other`
i status widzi skrócony kawałek bez żadnej dodatkowej aktualizacji.

**Kolejka zdarzeń** to kopiec minimum po `(x, y)`, do którego w trakcie biegu
dochodzą nowo znalezione przecięcia. Remisy muszą być rozstrzygane
deterministycznie, w kolejności: prawe przed lewym (krawędź musi wyjść
ze statusu, zanim nowa wejdzie), potem kierunek odcinka (przy dwóch lewych
zdarzeniach w punkcie podziału najpierw ten niżej), na końcu typ figury.

**Status** to lista lewych zdarzeń sortowana przy bieżącym `x`. Porządek zależy
od położenia miotły, bo krawędzie się mijają — dlatego nie można użyć struktury
sortującej po stałym kluczu: klucz dezaktualizuje się w trakcie biegu i porządek
cicho przestaje być prawdziwy.

### Flagi `in_out` i `inside`

Miotła przecinająca jeden wielokąt wchodzi do jego wnętrza i wychodzi z niego
na zmianę, więc każda przecięta krawędź jest albo wejściem, albo wyjściem.

* `in_out[e]` dotyczy **własnej** figury `e`: `True` znaczy, że `e` jest
  wyjściem (pod spodem wnętrze, nad `e` już nie).
* `inside[e]` dotyczy **drugiej** figury: `True` znaczy, że krawędź `e` leży
  w jej wnętrzu.

Obie opisują stan przy **lewym końcu** krawędzi. Dopóki krawędź nie jest
podzielona, może być częściowo w środku i częściowo na zewnątrz — flaga opisuje
początek, a po podziale każdy kawałek dostaje własną.

Flagi wylicza się raz, przy wstawianiu lewego zdarzenia, z najbliższego zdarzenia
poniżej (`prev`):

* brak `prev`: `in_out = False`, `inside = False` — pod spodem nie ma nic, więc
  jesteśmy na zewnątrz obu figur;
* `prev` z tej samej figury: `in_out = not prev.in_out`, bo wejścia i wyjścia
  własnej figury się alternują, oraz `inside = prev.inside`, bo druga figura się
  nie zmieniła;
* `prev` z drugiej figury: `inside = not prev.in_out`, bo wyjście z drugiej
  figury oznacza, że nad nim jesteśmy na zewnątrz, oraz `in_out = prev.inside`,
  bo jeśli sąsiad leży wewnątrz mojej figury, to ja jestem wyjściem.

### Przecięcia i podział krawędzi

Przy wstawieniu sprawdzane są pary `(i-1, i)` oraz `(i, i+1)`; przy usunięciu
elementu z pozycji `i` — para `(i-1, i)` po usunięciu, bo ci dwaj właśnie stali
się sąsiadami. Znalezione przecięcie `p` jest przyjmowane tylko, gdy leży na
prawo od miotły lub na niej, dotyczy różnych figur i nie jest końcem odcinka.

Podział odcinka `a_L -> a_R` w `p` daje kawałki `a_L -> p` i `p -> a_R`.
Przepinane jest pole `other` w istniejących zdarzeniach i dokładane są dwa nowe;
nowe zdarzenia przy `p` nie są swoją parą, bo `other` zawsze łączy końce jednego
kawałka. Warunek „`p` nie jest końcem odcinka" daje przy okazji deduplikację:
po podziale `other.p == p`, więc ponowne wykrycie nie dzieli drugi raz.

Bez podziału status rozjeżdża się po pierwszym skrzyżowaniu: krawędzie, które
się minęły, zostają w starej kolejności, bo miotła nigdy nie zatrzymała się
w punkcie przecięcia, a przecięcia zależne od sąsiedztwa giną.

### `in_result`: zasada dwóch stron

Kawałek granicy należy do wyniku wtedy i tylko wtedy, gdy przynależność do
wyniku różni się po jego dwóch stronach. Dla kawałka figury A o `inside = s`
wartość `inB` jest po obu stronach taka sama (kawałek nie przecina B), a `inA`
po jednej stronie `True`, po drugiej `False`; zostaje porównać `f(True, s)`
z `f(False, s)` dla danej operacji `f`:

| operacja | strona wewnętrzna A | strona zewnętrzna A | różne, gdy |
|---|---|---|---|
| UNION | `True` | `s` | `s = False` |
| INTERSECTION | `s` | `False` | `s = True` |
| DIFFERENCE | `not s` | `False` | `s = False` |
| XOR | `not s` | `s` | zawsze |

Dla kawałków B role się zamieniają; jedyna asymetria to DIFFERENCE, gdzie clip
zostaje w wyniku, gdy `inside`. Stąd tabela końcowa:

| operacja | kawałek SUBJECT | kawałek CLIP |
|---|---|---|
| UNION | `not inside` | `not inside` |
| INTERSECTION | `inside` | `inside` |
| DIFFERENCE | `not inside` | `inside` |
| XOR | zawsze | zawsze |

### CONNECT: od kawałków do pierścieni

1. Z kawałków z `in_result` budowane jest sąsiedztwo
   `wierzchołek -> lista sąsiadów`. Tu płaci się hashowalność `Point`: bez
   równości i hasza po wartości dwa punkty o tych samych współrzędnych byłyby
   różnymi kluczami.
2. Łańcuchy przechodzone są od dowolnego wierzchołka z nieużytą krawędzią.
   W wierzchołku wyniku schodzą się zwykle dokładnie dwie krawędzie, więc wybór
   jest jednoznaczny; przy czterech (styk figur, XOR) rozstrzyga obrót zgodny
   z ruchem wskazówek od kierunku powrotnego.
3. Kierunek marszu bywa różny, więc orientację pierścienia ustala pole ze
   znakiem dopiero po domknięciu; wszystkie pierścienie normalizowane są do CCW.
4. Dziura to pierścień otoczony nieparzystą liczbą innych pierścieni
   (głębokość zagnieżdżenia); przypisywana jest najmniejszemu pierścieniowi,
   który ją zawiera.
5. Wynikiem jest `MultiPolygon` — lista wielokątów, każdy z pierścieniem
   zewnętrznym i listą dziur.

### Ślad kroków

Każdy krok obu faz dokłada obiekt `Krok` do śladu. Ślad niesie **pełny stan
geometrii**, nie deltę, więc dowolny krok można wyrenderować niezależnie — to
umożliwia krok w tył i auto-animację bez odtwarzania historii.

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

1. F. Martínez, A. Rueda, F. R. Feito, *A new algorithm for computing Boolean
   operations on polygons*, Computers & Geosciences, 2009.
2. Dokumentacja matplotlib, rozdział *Event handling and picking* — obsługa
   zdarzeń myszy i widgetów.
3. J. O'Rourke, *Computational Geometry in C*, Cambridge University Press —
   predykaty orientacji i testy zawierania punktu.
