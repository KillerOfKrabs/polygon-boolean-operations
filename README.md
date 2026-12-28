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

## Kontekst dla asystenta AI (instrukcje implementacyjne)
Jeśli pomagasz w rozwoju tego repozytorium:
- Priorytetem jest poprawność geometryczna operacji $\cup$ i $\cap$ oraz obsługa przypadków brzegowych.
- Kod powinien być podzielony na czytelne moduły (logika algorytmu oddzielona od warstwy GUI/wizualizacji), aby ułatwić późniejsze opisanie ich w części technicznej dokumentacji.
- Krokowa wizualizacja musi pozwalać na wyraźne pokazanie pośrednich stanów algorytmu (np. punkty przecięcia krawędzi, klasyfikacja odcinków/wierzchołków, budowa wielokąta wynikowego).