# Algorytm Martineza–Ruedy–Feito — opis działania

Dokument opisuje algorytm operacji boolowskich na wielokątach tak, jak jest
zaimplementowany w tym projekcie. Każdy fragment używa tylko pojęć
wprowadzonych wcześniej.

---

## 1. Co algorytm liczy

Dane są dwa wielokąty: **subject** (A) i **clip** (B). Chcemy jeden z czterech
wyników: A ∪ B, A ∩ B, A ∖ B, A ⊕ B. Wielokąty mogą być wklęsłe, wynik może
składać się z kilku części i może mieć dziury.

Algorytm działa w dwóch fazach:

- **SUBDIVIDE** — tnie krawędzie obu wielokątów we wszystkich punktach
  przecięć, aż żaden odcinek nie krzyżuje się z innym, i przy okazji oznacza
  każdy odcinek flagami.
- **CONNECT** — zszywa oznaczone odcinki w wielokąty wynikowe.

Kluczowa własność: **zamiatanie jest identyczne dla wszystkich czterech
operacji.** Różnią się jednym miejscem — regułą oznaczania w punkcie 8.

---

## 2. Dlaczego zamiatanie płaszczyzny

Wyobraź sobie pionową linię — miotłę — jadącą od x = −∞ do x = +∞. W każdej
chwili przecina ona pewien zbiór krawędzi. Ten zbiór, uporządkowany od dołu do
góry, nazywamy **statusem**.

Kiedy status się zmienia? Tylko w trzech sytuacjach:

1. miotła dochodzi do lewego końca krawędzi → krawędź wchodzi do statusu,
2. miotła dochodzi do prawego końca krawędzi → krawędź wychodzi ze statusu,
3. miotła dochodzi do punktu, w którym dwie krawędzie się krzyżują →
   zamieniają się miejscami.

Między takimi punktami status jest stały. Zamiast przetwarzać continuum,
przetwarzamy więc **skończony zbiór punktów, w których coś się dzieje**.
To są zdarzenia.

Druga korzyść jest ważniejsza: **dwie krawędzie mogą się przeciąć tylko wtedy,
gdy w pewnej chwili sąsiadują ze sobą w statusie.** Nie trzeba więc sprawdzać
wszystkich par (to byłoby O(n²)) — wystarczy sprawdzać sąsiadów przy każdej
zmianie. Stąd bierze się złożoność algorytmu.

---

## 3. Zdarzenie, nie odcinek

Podstawowym obiektem nie jest odcinek, tylko **jego koniec**. Jeden odcinek
daje dwa zdarzenia: lewe i prawe. Dziewięć krawędzi daje osiemnaście zdarzeń.

Dlaczego tak? Bo odcinek wchodzi do statusu w jednym momencie, a wychodzi
w innym. To dwa różne wydarzenia i każde wymaga innej obsługi. Jedno zdarzenie
nie może być w kolejce na dwóch pozycjach.

Zdarzenia tej samej krawędzi są połączone polem `other`. Para `(e, e.other)`
opisuje krawędź kompletnie — dlatego w fazie zamiatania osobna klasa `Segment`
nie jest potrzebna; wyprowadza się ją w locie jako `Segment(e.p, e.other.p)`.

Konsekwencja: ponieważ odcinek jest *wyprowadzany* ze zdarzenia, przelutowanie
`other` przy podziale automatycznie sprawia, że status widzi skrócony kawałek.

### Pola zdarzenia

| pole | kiedy ustawiane | po co |
|---|---|---|
| `p` | przy konstrukcji | pozycja; klucz sortowania kolejki |
| `is_left` | przy konstrukcji | rozróżnia „wstaw" od „usuń" |
| `polygon_type` | przy konstrukcji | SUBJECT czy CLIP — bez tego flagi nie mają sensu |
| `other` | przy konstrukcji | drugi koniec tej samej krawędzi |
| `in_out` | przy obsłudze lewego zdarzenia | patrz punkt 6 |
| `inside` | przy obsłudze lewego zdarzenia | patrz punkt 6 |
| `edge_type` | przy wykryciu nakładania | przypadki współliniowe |
| `in_result` | z tablicy operacji | patrz punkt 8 |

---

## 4. Dwie struktury

### Kolejka zdarzeń

Kopiec minimum po `p`, czyli po `(x, y)`. Wszystkie zdarzenia, które już znamy —
początkowo tylko wierzchołki, w trakcie dochodzą punkty przecięć.

**Wymaga porządku całkowitego**, bo `heapq` opiera się wyłącznie na `__lt__`.
Remisy muszą być rozstrzygane deterministycznie, w ustalonej kolejności:

1. różne punkty → mniejszy `(x, y)` pierwszy,
2. ten sam punkt, różne `is_left` → **prawe przed lewym** (krawędź musi wyjść
   ze statusu, zanim nowa wejdzie),
3. ten sam punkt, oba lewe → **porównanie kierunków odcinków** (niższy pierwszy),
4. dopiero potem `polygon_type`.

Punkt 3 okazał się konieczny dopiero po dodaniu dzielenia: w punkcie podziału
powstają dwa nowe lewe zdarzenia i jeśli pierwsze wejdzie to, które geometrycznie
jest wyżej, to drugie policzy flagi ze złym sąsiadem.

### Status

Uporządkowana lista lewych zdarzeń — krawędzi aktualnie przecinanych przez
miotłę, od dołu do góry.

**Najważniejsza i najtrudniejsza rzecz do zrozumienia:** porządek w statusie
**nie jest stały**. Zależy od pozycji miotły, bo dwie krawędzie mogą się minąć.
Komparator ma postać `compare(s1, s2, at_x)` — z trzecim argumentem.

Z tego wynikają trzy rzeczy:

- **nie da się użyć struktury sortującej po kluczu** (np. `SortedList(key=...)`),
  bo klucz jest cachowany przy wstawieniu, a tu się dezaktualizuje. Efekt to
  cicho zły porządek, bez wyjątku,
- **wstawianie musi porównywać przy bieżącym `at_x`**,
- **gdy dwie krawędzie się miną, muszą zamienić się miejscami** — i to jest
  dokładnie powód, dla którego przecięcie musi stać się zdarzeniem. Bez tego
  status rozjeżdża się po pierwszym skrzyżowaniu i wszystko dalej jest
  niewiarygodne.

Jak porównać dwie krawędzie przy danym `at_x`:

1. policz `y` obu przy `at_x`,
2. różne → niższa jest niżej,
3. równe → krawędzie spotykają się na miotle; rozstrzygasz po **kierunkach**,
   w których odchodzą w prawo (test orientacji, bez dzielenia).

Przypadek 3 to wspólne wierzchołki i przecięcia. Przypadek pionowy wymaga
konwencji, bo `y_at(x)` nie istnieje — tu jest to dolny koniec odcinka.

---

## 5. Główna pętla

```
zainicjuj kolejkę wszystkimi wierzchołkami obu wielokątów
dopóki kolejka niepusta:
    e = zdejmij najmniejsze zdarzenie
    at_x = e.p.x

    jeśli e jest LEWE:
        znajdź pozycję i wstaw e do statusu
        policz flagi e na podstawie sąsiada poniżej            <- punkt 6
        sprawdź przecięcie e z sąsiadem poniżej
        sprawdź przecięcie e z sąsiadem powyżej                <- punkt 7

    jeśli e jest PRAWE:
        znajdź e.other w statusie i usuń je
        sprawdź przecięcie między nowo powstałymi sąsiadami    <- punkt 7
```

Zwróć uwagę na asymetrię: flagi liczone są **tylko przy lewych zdarzeniach**.
Prawe zdarzenie niczego nie wyznacza — tylko usuwa i odsłania jedną nową parę
sąsiadów.

---

## 6. Flagi `in_out` i `inside`

To miejsce wymaga obrazu, nie definicji.

### Obraz

Miotła jest pionowa. Przetnij nią **jeden** wielokąt. Idąc od dołu do góry,
na zmianę jesteś na zewnątrz i wewnątrz:

```
        ^ na zewnątrz
   -----+-----  krawędź 2  -> wychodzisz z wnętrza
        | wewnątrz
   -----+-----  krawędź 1  -> wchodzisz do wnętrza
        v na zewnątrz
```

Każda krawędź przecięta przez miotłę jest albo **wejściem** do wnętrza, albo
**wyjściem** z niego. I to się ściśle alternuje.

### Definicje

**`in_out[e]`** — dotyczy **własnej** figury `e`. `True` znaczy: `e` jest
wyjściem (pod `e` jest wnętrze, nad `e` już nie). `False` znaczy: `e` jest
wejściem.

**`inside[e]`** — dotyczy **drugiej** figury. `True` znaczy: krawędź `e` leży
we wnętrzu tej drugiej figury.

Obie opisują stan **przy lewym końcu** krawędzi, nie na całej jej długości.
To ważne: zanim krawędź zostanie podzielona, może być częściowo w środku
i częściowo na zewnątrz — flaga opisuje tylko początek.

### Wyprowadzenie trzech reguł

Niech `prev` oznacza zdarzenie bezpośrednio **poniżej** `e` w statusie.

**Przypadek 1: `prev` nie istnieje** — `e` jest najniższą krawędzią w całym
statusie.

Pod `e` nie ma nic, więc jesteś na zewnątrz obu figur. `e` jest wejściem do
własnej figury, czyli `in_out = False`. I nie leży wewnątrz drugiej figury,
czyli `inside = False`.

**Przypadek 2: `prev` należy do TEJ SAMEJ figury co `e`.**

Przejście przez `prev` zmienia stan względem własnej figury, ale **nie zmienia**
stanu względem drugiej.

- `in_out[e] = not in_out[prev]` — bo wejścia i wyjścia własnej figury się
  alternują.
- `inside[e] = inside[prev]` — bo między `prev` a `e` nie przekroczyłeś żadnej
  krawędzi drugiej figury, więc przynależność do jej wnętrza się nie zmieniła.

**Przypadek 3: `prev` należy do DRUGIEJ figury.**

Teraz odwrotnie: przejście przez `prev` zmienia stan względem drugiej figury,
a nie zmienia względem własnej.

- `inside[e] = not in_out[prev]`. Jeśli `prev` było **wyjściem** z drugiej
  figury (`in_out = True`), to nad nim jesteś już na zewnątrz, czyli
  `inside[e] = False`. Jeśli było **wejściem** (`False`), to nad nim jesteś
  w środku, czyli `inside[e] = True`.
- `in_out[e] = inside[prev]`. Tu `inside[prev]` znaczy „czy `prev` leży
  we wnętrzu **mojej** figury" (bo dla `prev` drugą figurą jest moja). Jeśli
  tak, to tuż nad `prev` jestem wewnątrz własnej figury, więc `e` jest wyjściem
  i `in_out = True`. Jeśli nie, to jestem na zewnątrz i `e` jest wejściem,
  czyli `in_out = False`.

Stąd dokładnie ta implementacja:

```python
if ple is None:
    le.inside = le.in_out = False
elif le.polygon_type == ple.polygon_type:
    le.inside = ple.inside
    le.in_out = not ple.in_out
else:
    le.inside = not ple.in_out
    le.in_out = ple.inside
```

### Warunek poprawności

Całe to rozumowanie zakłada, że `prev` jest **już w statusie i ma policzone
flagi**. Dlatego kolejność przetwarzania zdarzeń w tym samym punkcie musi być
geometryczna, a nie dowolna — stąd krok 3 tie-breaka w `__lt__`.

---

## 7. Przecięcia i dzielenie

Przy każdej zmianie statusu powstają nowe pary sąsiadów i **tylko je** się
sprawdza:

- przy wstawieniu `e` na pozycję `i`: pary `(i−1, i)` oraz `(i, i+1)`,
- przy usunięciu elementu z pozycji `i`: para `(i−1, i)` **po** usunięciu, bo ci
  dwaj właśnie stali się sąsiadami.

To maksymalnie trzy sprawdzenia na zdarzenie, zamiast O(n).

Znalezione przecięcie przyjmujemy tylko, gdy spełnia warunki:

- leży na prawo od miotły albo dokładnie na niej (`p.x >= at_x`) — to, co za
  miotłą, jest już obsłużone,
- dotyczy krawędzi **różnych** figur — sąsiednie krawędzie jednej figury mają
  wspólny wierzchołek i `segments_intersect` zwróci go jako „przecięcie",
- nie jest końcem żadnego z odcinków — bo wtedy nie ma czego dzielić.

Trzeci warunek załatwia przy okazji **deduplikację**: po podziale
`ev.other.p == p`, więc ponowne wykrycie tego samego punktu nie dzieli drugi raz.

### Sam podział

Odcinek `a_L -> a_R` przecięty w `p` daje dwa kawałki: `a_L -> p` i `p -> a_R`.

Nie tworzy się czterech nowych odcinków od zera. **Skraca się istniejące
i dokłada nowe**, przepinając `other`:

| zdarzenie | przed | po |
|---|---|---|
| przy `a_L` (lewe) | `other` -> przy `a_R` | `other` -> **nowe** przy `p` (prawe) |
| **nowe** przy `p` (prawe) | — | `other` -> przy `a_L` |
| **nowe** przy `p` (lewe) | — | `other` -> przy `a_R` |
| przy `a_R` (prawe) | `other` -> przy `a_L` | `other` -> **nowe** przy `p` (lewe) |

Dwa nowe zdarzenia na odcinek. **Nie są one parą** — `other` zawsze łączy końce
jednego kawałka, więc prawe zdarzenie pierwszego kawałka patrzy na `a_L`, a lewe
zdarzenie drugiego patrzy na `a_R`.

Oba nowe trafiają do kolejki. Gdy miotła dojdzie do `p`:

- najpierw zostaną wyjęte zdarzenia **prawe** — oba dolne kawałki wyjdą ze
  statusu,
- potem **lewe** — oba górne kawałki wejdą, w kolejności geometrycznej, czyli
  zamienione miejscami.

To jest dokładnie ten moment, w którym status się naprawia.

---

## 8. `inResult`

Po zamiataniu mamy wszystkie kawałki obu figur, niekrzyżujące się, każdy
z flagami. `in_result` odpowiada na pytanie: **czy ten kawałek jest częścią
granicy wyniku?**

Dla `edge_type == NORMAL`:

| operacja | kawałek SUBJECT | kawałek CLIP |
|---|---|---|
| `UNION` | `not inside` | `not inside` |
| `INTERSECTION` | `inside` | `inside` |
| `DIFFERENCE` | `not inside` | `inside` |
| `XOR` | zawsze | zawsze |

Uzasadnienie, nie zapamiętywanie:

- **Suma** — granicą wyniku jest to, czego druga figura nie przykrywa. Kawałek
  w środku znika.
- **Przecięcie** — zostaje tylko to, co jest wewnątrz drugiej figury.
- **Różnica** A ∖ B — z A zostaje to nieprzykryte; ale brzeg wyciętej dziury
  **też jest brzegiem wyniku**, więc z B zostaje to, co leży wewnątrz A.
  Te kawałki trzeba potem obejść **w przeciwnym kierunku**.
- **XOR** — wszystko, co nie jest wspólne.

**Darmowy test:** `UNION` i `INTERSECTION` muszą się uzupełniać do liczby
wszystkich kawałków, bo jedno bierze `inside`, a drugie `not inside`.

Dla `edge_type` innych niż `NORMAL` reguły są inne i należy je przepisać
z artykułu źródłowego, nie z tego dokumentu.

---

## 9. Faza CONNECT

Mamy worek kawałków z `in_result == True`. Trzeba z nich złożyć wielokąty.

**Krok 1 — zgrupuj po punktach.** Każdy kawałek ma dwa końce; w każdym końcu
może się schodzić kilka kawałków. Tu przydaje się hashowalny `Point`, choć da
się to też zrobić sortowaniem i indeksami — tak robi oryginalna implementacja.

**Krok 2 — porządek kątowy.** W punkcie, gdzie schodzą się więcej niż dwa
kawałki, musisz wiedzieć, w którą stronę skręcić. Zasada: przychodząc krawędzią
`u -> v`, wybierasz spośród krawędzi wychodzących z `v` tę, która jest
**najbardziej zgodnie z ruchem wskazówek zegara** względem kierunku powrotnego
`v -> u`.

Intuicja: idziesz brzegiem obszaru i na każdym rozgałęzieniu skręcasz najbardziej
w prawo. To gwarantuje, że obchodzisz granicę spójnego obszaru, zamiast
przeciąć na wprost przez skrzyżowanie.

**Krok 3 — domknij pierścienie.** Idziesz tak długo, aż wrócisz do punktu
startowego. Każdy kawałek zużywasz raz.

**Krok 4 — orientacja i dziury.** Dla każdego pierścienia liczysz pole ze
znakiem. Dodatnie (CCW) — pierścień zewnętrzny. Ujemne (CW) — dziura.

**Krok 5 — przypisanie dziur.** Każdą dziurę przypisujesz do tego pierścienia
zewnętrznego, który ją zawiera. Przy zagnieżdżeniu wielopoziomowym (dziura
w wyspie w dziurze) sprawdzasz **zagnieżdżenie**, a nie „pierwszy zawierający".

**Krok 6 — różnica.** Kawałki clipa oznaczone przy `DIFFERENCE` odwracasz, bo
brzeg dziury obchodzi się w drugą stronę.

Wynik to `MultiPolygon` — lista wielokątów, każdy z pierścieniem zewnętrznym
i listą dziur. Nie pojedynczy wielokąt, bo suma dwóch rozłącznych figur daje dwa
składniki.

---

## 10. Przypadki degeneracyjne

To jest miejsce, w którym implementacje się wykładają:

| przypadek | dlaczego trudny |
|---|---|
| **krawędź pionowa** | `y_at(x)` nie istnieje; wchodzi i wychodzi ze statusu przy tym samym `x`; przecięcie z nią leży dokładnie na miotle |
| **współliniowe nakładające się** | `segments_intersect` zwraca `None` (mianownik ≈ 0); nieskończenie wiele punktów wspólnych; obsługa przez `edge_type` |
| **wspólny wierzchołek obu figur** | przecięcie pokrywa się z końcem odcinka — nie dzielimy, ale flagi muszą pozostać spójne |
| **wierzchołek jednej figury na krawędzi drugiej** | jw., plus `compare_in_status` dostaje `y1 == y2` |
| **wynik z punktem, gdzie schodzą się 4 kawałki** | CONNECT musi wybrać właściwy z czterech kierunków |
| **pusty wynik** | przecięcie dwóch rozłącznych figur; CONNECT musi zwrócić pusty `MultiPolygon`, nie crash |

---

## 11. Złożoność

Oryginał: **O((n + k) log n)**, gdzie `n` to liczba krawędzi obu figur, a `k`
liczba przecięć — przy statusie jako zrównoważonym drzewie.

W tej implementacji jest inaczej: status to zwykła lista, więc wstawienie
i `index()` są O(n), a sortowanie przy każdym zdarzeniu odpada, bo wstawia się
w miejsce. Łącznie wychodzi O(n² + n·k). Dla danych edukacyjnych (kilkanaście
krawędzi) to mikrosekundy, a ryzyko błędu w drzewie jest duże. To świadomy
kompromis, nie niedopatrzenie.

---

## 12. Mapa na kod

| sekcja | gdzie to jest |
|---|---|
| Punkt 3 — zdarzenia | `algorithms/event.py`: `SweepEvent`, `make_event_pair` |
| Punkt 4 — kolejka | `heapq` + `SweepEvent.__lt__` |
| Punkt 4 — status | `aktu_status` (lista) + `geometry/predicates.py`: `compare_in_status`, `_status_y`, `compare_direction` |
| Punkt 5 — pętla | `mrf_algorithm.py`, pętla `while event_queue` |
| Punkt 6 — flagi | `set_inside_flag` |
| Punkt 7 — dzielenie | `event.split_at`, `_check`, `check_adding`, `check_removing` |
| Punkt 8 — `inResult` | brak |
| Punkt 9 — CONNECT | brak |
| Punkt 4 — geometria | `geometry/point.py`, `segment.py`, `polygon.py` |

Fazy 1–7 są zaimplementowane i zweryfikowane na zestawie testowym: 4 z 4
przecięć znalezionych, 8 podziałów, flagi `in_out` i `inside` zgodne
z niezależnym orakłem (ray casting), status pusty na końcu przebiegu.

---

## Bibliografia

1. F. Martínez, A. Rueda, F. R. Feito, *A new algorithm for computing Boolean
   operations on polygons*, Computers & Geosciences, 2009.

   Numery tomu, strony i DOI należy zweryfikować z oryginalną publikacją przed
   oddaniem dokumentacji.
