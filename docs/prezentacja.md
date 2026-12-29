---
title: "Operacje boolowskie na wielokątach"
subtitle: "Algorytm Martineza–Ruedy–Feito z wizualizacją krok po kroku"
author: "Piotr Herbuś"
date: \today
---

# Problem i wymagania

Dwa wielokąty proste, **subject** A i **clip** B. Wynik: $A \cup B$, $A \cap B$,
$A \setminus B$, $A \oplus B$.

Trudności, które wykluczają proste metody:

* wielokąty **wklęsłe**,
* wynik z **kilku rozłącznych części**,
* wynik **z dziurą**, choć wejścia dziur nie mają,
* styki, wierzchołki na krawędziach, krawędzie pionowe.

# Dlaczego nie metody proste

* **Naiwnie** (przecinaj wszystkie pary krawędzi i składaj): $\mathcal{O}(n^2)$
  porównań i brak informacji, które krawędzie tworzą granicę wyniku.
* **Sutherland–Hodgman**: clipper musi być **wypukły**, wynik zawsze jednym
  wielokątem — nie wyrazi rozłącznej sumy ani dziury.
* **Zamiatanie (Martínez–Rueda–Feito)**: $\mathcal{O}((n+k)\log n)$, dowolne
  wielokąty proste, wynik wieloczęściowy i z dziurami, cztery operacje z jednej
  pętli.

# Pomysł: zamiatanie płaszczyzny

Pionowa miotła jedzie od lewej do prawej. Krawędzie, które przecina,
uporządkowane od dołu do góry, to **status**.

Status zmienia się tylko w trzech momentach: lewy koniec krawędzi (wchodzi),
prawy koniec (wychodzi) i przecięcie (zamiana kolejności). Między nimi nic się
nie dzieje, więc przetwarzamy skończony zbiór punktów — **zdarzeń**.

Kluczowa obserwacja: dwie krawędzie przecinają się **tylko wtedy, gdy sąsiadują
w statusie**. Zamiast wszystkich par sprawdzamy sąsiadów przy zmianie.

# Zdarzenia i dwie struktury

Jeden odcinek = **dwa zdarzenia** (lewy i prawy koniec), spięte polem `other`.
Odcinek wchodzi do statusu i wychodzi z niego w różnych momentach, więc jedno
zdarzenie nie może być w kolejce dwa razy.

**Kolejka zdarzeń** — kopiec po `(x, y)`, do którego w trakcie dochodzą nowo
znalezione przecięcia.

**Status** — lista lewych zdarzeń od dołu do góry, porządkowana **przy bieżącym
`x`**, bo krawędzie się mijają. Struktura sortująca po stałym kluczu byłaby tu
błędna: klucz dezaktualizuje się w trakcie biegu.

# Porządek zdarzeń: remisy muszą być rozstrzygnięte

Kopiec porównuje tylko przez `<`, więc porządek musi być **całkowity**.
Przy równych punktach rozstrzygamy kolejno:

1. **prawe przed lewym** — krawędź musi wyjść ze statusu, zanim nowa wejdzie,
   inaczej porównywalibyśmy w statusie dwie krawędzie przez ten sam punkt,
2. **kierunek odcinka** — przy dwóch lewych zdarzeniach w punkcie podziału
   najpierw wstawiamy ten niżej; inaczej górne policzyłoby flagi ze złego
   sąsiada,
3. dopiero na końcu typ figury.

Bez punktu 2 flagi `inside` wychodziły źle dokładnie w punktach przecięć —
to był realny błąd znaleziony w implementacji.

# Flagi: co to jest (obraz)

Miotła przecina **jeden** wielokąt. Idąc od dołu, na zmianę jesteś na zewnątrz
i wewnątrz:

```
        ^ na zewnątrz
   -----+-----   wyjście z wnętrza
        | wewnątrz
   -----+-----   wejście do wnętrza
        v na zewnątrz
```

Każda przecięta krawędź jest albo **wejściem**, albo **wyjściem**, i to się
ściśle alternuje.

# Flagi: definicje

**`in_out[e]`** — dotyczy **własnej** figury `e`.
`True`: `e` jest wyjściem (pod spodem wnętrze, nad `e` już nie).
`False`: `e` jest wejściem.

**`inside[e]`** — dotyczy **drugiej** figury.
`True`: krawędź `e` leży we wnętrzu tej drugiej figury.

Obie opisują stan **przy lewym końcu** krawędzi, nie na całej długości. Dopóki
krawędź nie jest podzielona, może być częściowo w środku i częściowo na
zewnątrz — flaga opisuje początek.

# Flagi: trzy reguły wyliczania

Niech `prev` będzie zdarzeniem bezpośrednio **poniżej** `e` w statusie.
Liczone raz, przy wstawianiu `e` (lewym zdarzeniu).

* **brak `prev`** — nic pod spodem, więc na zewnątrz obu figur:
  `in_out = False`, `inside = False`.
* **`prev` z tej samej figury** — zmienia stan własnej figury, nie drugiej:
  `in_out = not prev.in_out` (alternacja), `inside = prev.inside` (bez zmian).
* **`prev` z drugiej figury** — zmienia stan drugiej figury, nie własnej:
  `inside = not prev.in_out`, `in_out = prev.inside`.

# Flagi na przykładzie

Kwadraty A = (0,0)-(4,4) i B = (2,2)-(6,6), miotła przy x = 3.
Status od dołu i flagi wyliczone regułami:

| krawędź | y | in_out | inside | skąd się wzięło |
|---|---:|---|---|---|
| dół A | 0 | False | False | brak sąsiada poniżej |
| dół B | 2 | False | True | `inside = not in_out[dół A]` |
| góra A | 4 | True | True | `in_out = inside[dół B]` |
| góra B | 6 | True | False | `inside = not in_out[góra A]` |

`inside = True` znaczy „krawędź siedzi wewnątrz drugiej figury" — to właśnie ta
flaga rozdziela sumę od przecięcia.

# Główna pętla

```
dopóki kolejka niepusta:
    e = zdejmij najmniejsze zdarzenie
    jeśli e lewe:
        wstaw e do statusu
        policz flagi e z sąsiada poniżej      <- reguły z poprzednich slajdów
        sprawdź przecięcia z oboma sąsiadami
    jeśli e prawe:
        usuń e.other ze statusu
        sprawdź przecięcie nowo powstałych sąsiadów
```

# Anatomia lewego zdarzenia

1. znajdź pozycję `i` liniowym skanem z `porownaj_w_statusie(..., at_x)`,
2. wstaw `e` na `i`,
3. `prev = status[i-1]` i z niego reguły flag,
4. z flag i operacji wyznacz `in_result`,
5. sprawdź przecięcie z `status[i-1]` i z `status[i+1]` — tylko te dwie pary
   są **nowe**, reszta sąsiedztw się nie zmieniła,
6. każde przyjęte przecięcie dzieli krawędzie i dokłada zdarzenia do kolejki.

# Anatomia prawego zdarzenia

1. znajdź indeks `i` usuwanego `e.other`,
2. usuń je ze statusu,
3. teraz `status[i-1]` i `status[i]` (czyli dawni sąsiedzi usuniętego) stają się
   parą — **tylko tę jedną parę** trzeba sprawdzić,
4. niczego się nie wylicza: prawe zdarzenie nie ma flag.

Stąd maksymalnie trzy sprawdzenia przecięć na zdarzenie, a nie $\mathcal{O}(n)$.

# Przecięcia: kiedy przyjmujemy

Znalezione przecięcie `p` przyjmujemy tylko, gdy:

* `p.x >= at_x` — to, co za miotłą, jest już obsłużone; przyjęcie punktu
  z przeszłości wpadłoby do kolejki przed bieżące zdarzenie i zapętliłoby pętlę,
* krawędzie są z **różnych** figur — sąsiednie krawędzie jednej figury mają
  wspólny wierzchołek i `segments_intersect` zwróciłby go jako „przecięcie",
* `p` nie jest końcem żadnej z krawędzi — nie ma wtedy czego dzielić.

Trzeci warunek daje przy okazji deduplikację: po podziale `other.p == p`,
więc ponowne wykrycie nie dzieli drugi raz.

# Dzielenie: co dzieje się ze zdarzeniami

Podział `a_L -> a_R` w `p` daje kawałki `a_L -> p` i `p -> a_R`. Nie tworzy się
czterech odcinków od zera — **przepina się `other`**:

| zdarzenie | przed | po |
|---|---|---|
| przy `a_L` (lewe) | `other` -> przy `a_R` | `other` -> **nowe** przy `p` (prawe) |
| **nowe** przy `p` (prawe) | — | `other` -> przy `a_L` |
| **nowe** przy `p` (lewe) | — | `other` -> przy `a_R` |
| przy `a_R` (prawe) | `other` -> przy `a_L` | `other` -> **nowe** przy `p` (lewe) |

Dwa nowe zdarzenia przy `p` **nie są parą** — `other` zawsze łączy końce jednego
kawałka.

# Dlaczego podział jest konieczny

Bez podziału status **rozjeżdża się po pierwszym skrzyżowaniu**: dwie krawędzie,
które się minęły, zostają w starej kolejności, bo miotła nigdy się nie zatrzymała
w punkcie przecięcia.

Wtedy każde kolejne wstawianie trafia w złe miejsce, a przecięcia zależne od
sąsiedztwa giną. W implementacji objawiało się to zgubionym przecięciem
`(2; 5.75)` mimo że detektor je widział.

Po podziale, gdy miotła dojdzie do `p`: najpierw wychodzą dwa dolne kawałki
(prawe zdarzenia), potem wchodzą dwa górne (lewe) — już w zamienionej kolejności.

# `inResult`: co znaczy „być granicą"

Kawałek krawędzi dzieli otoczenie na dwie strony. Żeby był **granicą wyniku**,
po jednej stronie wynik musi być, a po drugiej nie może go być.

Weźmy kawałek krawędzi figury A. Po jednej stronie jesteśmy wewnątrz A, po
drugiej poza A. A co z figurą B?

**Kluczowe:** po podziale ten kawałek nie przecina B, więc po obu jego stronach
jest tak samo — albo oba wewnątrz B, albo oba na zewnątrz.

Oznaczmy tę jedną wartość jako `s = inside`. Zostają dwie strony:

| | inA | inB |
|---|---|---|
| strona wewnątrz A | True | `s` |
| strona poza A | False | `s` |

# `inResult`: podstawienie i sprawdzenie na liczbach

Wstawiamy te dwie pary do wzoru operacji i pytamy, czy wyniki się **różnią**:

| operacja | strona wewnątrz A | strona poza A | różne, gdy | wniosek |
|---|---|---|---|---|
| suma (inA lub inB) | True | `s` | `s = False` | bierzemy, gdy nie w środku |
| przecięcie (inA i inB) | `s` | False | `s = True` | bierzemy, gdy w środku |
| różnica (inA i nie inB) | nie `s` | False | `s = False` | bierzemy, gdy nie w środku |
| xor (inA != inB) | nie `s` | `s` | zawsze | bierzemy wszystko |

Sprawdzenie na kawałku górnej krawędzi A od `(2,4)` do `(4,4)`, gdzie `s = True`:

* pod nim punkt `(3; 3.9)`: w A i w B — suma **TAK**, przecięcie **TAK**
* nad nim punkt `(3; 4.1)`: poza A, w B — suma **TAK**, przecięcie **NIE**

Suma daje TAK po obu stronach, więc ten kawałek **nie jest** granicą sumy —
zgadza się z tabelą, bo suma bierze tylko `s = False`. Przecięcie daje TAK i NIE,
więc **jest** granicą przecięcia — też zgadza się z tabelą.

# `inResult`: kawałki B i tabela końcowa

Dla krawędzi figury B rozumowanie jest identyczne, tylko role `inA` i `inB` się
zamieniają. Jedyna asymetria wychodzi w różnicy: strona wewnętrzna B jest zawsze
poza wynikiem, a zewnętrzna zależy od tego, czy B siedzi w A — więc clip zostaje
w wyniku, gdy **jest** w środku.

| operacja | kawałek SUBJECT | kawałek CLIP |
|---|---|---|
| UNION | `not inside` | `not inside` |
| INTERSECTION | `inside` | `inside` |
| DIFFERENCE | `not inside` | `inside` |
| XOR | zawsze | zawsze |

Test: UNION i INTERSECTION zawsze uzupełniają się do wszystkich kawałków, bo
jedno bierze `inside`, a drugie jego przeczenie.

# CONNECT: zbieranie krawędzi

Po zamiataniu mamy kawałki z flagą `in_result`. CONNECT bierze tylko oznaczone.

1. z każdego kawałka nieskierowana para punktów `(a, b)`,
2. słownik sąsiedztwa: `wierzchołek -> lista sąsiadów`; tu płaci się
   hashowalność `Point` — bez niej dwa punkty o tych samych współrzędnych
   byłyby różnymi kluczami i składanie by się rozsypało,
3. listy, nie zbiory: krawędź występująca dwa razy musi dać się zużyć dwa razy.

# CONNECT: chodzenie po łańcuchach

Idziemy krawędzią od `u` do `v` i w `v` musimy wybrać, którą krawędź iść dalej.

**Zasada wyboru:** stań w `v` i patrz z powrotem na `u`, skąd przyszedłeś.
Obracaj ten kierunek patrzenia **w prawo**, aż trafisz na pierwszą dostępną
krawędź — to jest następny krok.

* w położeniu ogólnym w `v` zostaje dokładnie **jedna** nieużyta krawędź, więc
  wybór w ogóle nie zachodzi,
* trzy albo więcej zdarza się tylko przy styku figur i przy xorze,
* krawędzie zużywamy parami, więc marsz sam domyka pierścień,
* pętla zewnętrzna powtarza, aż zabraknie krawędzi — stąd wynik z kilku części
  bez żadnej specjalnej obsługi,
* obrót „w prawo" zamiast „w lewo" nie zmienia wyniku: zmienia tylko to, którą
  stronę krawędzi obchodzimy, a orientację i tak normalizujemy po domknięciu.

# CONNECT: orientacja i dziury

* kierunek marszu bywa różny, więc orientację ustalamy **po** domknięciu,
  przez pole ze znakiem,
* wszystkie pierścienie normalizujemy do jednego kierunku (CCW),
* **jak liczę, czy pierścień jest dziurą:** biorę jeden jego wierzchołek i
  sprawdzam testem zawierania, ile **innych** pierścieni ten punkt obejmuje.
  Parzyście — to pierścień zewnętrzny, nieparzyście — dziura,
* dziurę przypisuję najmniejszemu pierścieniowi, który ją zawiera,
* wynik to `MultiPolygon`: lista wielokątów, każdy z pierścieniem zewnętrznym
  i listą dziur.

Dlaczego parzystość: każdy pierścień, który nas obejmuje, to jedna granica
„wewnątrz / na zewnątrz". Przechodząc przez nią zmieniamy stronę, więc liczba
obejmujących pierścieni mówi, ile razy przeszliśmy na drugą stronę względem
nieskończoności.

# Przypadki degeneracyjne i jak je wykrywamy

| przypadek | jak go rozpoznajemy | zachowanie |
|---|---|---|
| figury rozłączne | brak zdarzeń przecięcia | poprawny wynik, pusty dla przecięcia |
| styk wierzchołkiem | punkt przecięcia równy końcom **obu** krawędzi | poprawny — wybór kierunkowy rozstrzyga cztery krawędzie |
| wierzchołek na krawędzi | punkt równy końcowi **jednej** krawędzi | poprawny — dzielimy tylko drugą |
| krawędź pionowa | `start.x == end.x` | poprawny — pozycja w statusie to dolny koniec |
| **współliniowe nachodzenie** | oba końce drugiej krawędzi mają orientację zero względem pierwszej, a ich rzuty na dłuższą oś nachodzą na siebie na dodatniej długości | **błąd z komunikatem**, nie cicho zły wynik |

Dlaczego ostatni przypadek wymaga osobnego testu: przecięcie liczę z iloczynu
wektorowego w mianowniku, a dla odcinków równoległych jest on zerowy. Zero w
mianowniku znaczy „nie ma jednego punktu wspólnego", nie „nie ma przecięcia" —
takie odcinki mogą mieć ich nieskończenie wiele. Dlatego po stwierdzeniu
równoległości sprawdzam osobno, czy rzuty rzeczywiście się pokrywają. Nieobsłużona
jest decyzja, które z takich kawałków idą do wyniku.

# Weryfikacja

Dwa niezależne sprawdziany dla każdej sceny i operacji:

* **tożsamości pól**: $|A \cup B| + |A \cap B| = |A| + |B|$ oraz pochodne,
* **próbkowanie punktowe**: przynależność do wyniku kontra orakiel ray-casting
  liczony wprost na wejściach.

Wynik: **10 scenariuszy × 4 operacje, 100 000 próbek, 0 niezgodności.**

Dziury pojawiają się tam, gdzie powinny: różnica kwadratu i kwadratu
w nim zawartego oraz suma kształtu U z belką.

![Suma z dziurą](figures/06_wynik_z_dziura.png)

# Demo na żywo

1. `python scripts/run_ui.py`
2. narysować dwie figury myszą (lewy klik = wierzchołek, przeciągnięcie = ruch),
3. wybrać operację i figurę w menu, **Uruchom**,
4. krokować przyciskami albo puścić auto-animację — widać miotłę, status,
   podział i wynik,
5. pokazać scenę „U + belka": suma **z dziurą** z figur bez dziur.

# Bibliografia

## Wiedza o algorytmie

1. F. Martínez, A. Rueda, F. R. Feito, *A new algorithm for computing Boolean
   operations on polygons*, Computers & Geosciences, 2009.
2. J. O'Rourke, *Computational Geometry in C*, Cambridge University Press.

## Inspiracje programistyczne

3. Własna implementacja zamiatania Bentleya-Ottmanna z ćwiczenia 4
   (przecięcia odcinków) — struktura miotły, kolejka zdarzeń, porządek w statusie.
4. Dokumentacja tkinter — zdarzenia myszy, `Canvas`, widgety.
