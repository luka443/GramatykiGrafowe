# Newest Vertex Bisection – gramatyka cp-grafów

Produkcje P0–P4 realizujące adaptację siatki trójkątów algorytmem
Newest Vertex Bisection. Język: **Python 3.10+**, wizualizacja: **Graphviz**.

## Instalacja

1. Programy Graphviza (`dot`, `neato`) muszą być w PATH:
   - Windows: https://graphviz.org/download/ (podczas instalacji zaznacz „Add Graphviz to the system PATH”)
   - Linux: `sudo apt install graphviz`, macOS: `brew install graphviz`
2. Pakiety Pythona:
   ```
   python -m pip install -r requirements.txt
   ```

## Uruchomienie

```
python -m pytest -v        # testy; rysunki przed/po trafiają do tests/output/
python demo_p0.py          # przykład: siatka 2x2, P0, rysunki w demo_output/
```

## Struktura

```
cpgraph/
  graph.py        model cp-grafu: Element (wierzchołek T), Bond, CPGraph
  production.py   klasa bazowa Production  <- dziedziczą z niej P0..P4
  visualize.py    rysowanie w Graphvizie (widok grafu + widok siatki)
  meshes.py       gotowe siatki testowe (1 trójkąt, 2 trójkąty, kwadrat n x n)
productions/
  p0.py           P0 – oznaczenie elementu do podziału
tests/
  test_graph.py   testy modelu i klasy bazowej
  test_p0.py      testy P0 (wg kryteriów oceniania ze slajdów 31–35)
```

## Konwencje (WAŻNE – wspólne dla wszystkich produkcji)

- Trójkąt = wierzchołek grafu z etykietą `T` i atrybutami `P1, P2, P3` (współrzędne) oraz `R` (1 = do podziału).
- Każdy wierzchołek ma 3 bondy (1, 2, 3) z atrybutami `RE`, `B`, `BR`.
- **Bond `i` to krawędź trójkąta leżąca naprzeciw punktu `Pi`**
  (bond 1 = P2–P3, bond 2 = P3–P1, bond 3 = P1–P2).
  Jeśli bond `i` ma `RE = 1`, to peak trójkąta to `Pi` (`element.peak()`).
- Sąsiednie trójkąty łączy krawędź grafu między ich bondami (`graph.connect(a, bond_a, b, bond_b)`).
  Bond bez sąsiada ma `B = 1`. `connect` i `disconnect` same pilnują atrybutu `B`.
- Po każdej produkcji `graph.validate()` powinno zwracać pustą listę.

## Jak dodać swoją produkcję (P1–P4)

1. Utwórz `productions/pX.py`:

   ```python
   from cpgraph import CPGraph, Production

   class P2(Production):
       name = "P2"
       arity = 2   # liczba wierzchołków T po lewej stronie (1 lub 2)

       def can_apply(self, graph: CPGraph, a: int, b: int) -> bool:
           # izomorfizm z lewą stroną (etykiety, połączenie a-b przez odpowiednie bondy)
           # + predykat stosowalności (atrybuty R, RE, B, BR)
           ...

       def _apply(self, graph: CPGraph, a: int, b: int) -> None:
           # prawa strona: zmiana atrybutów / usunięcie i dodanie elementów,
           # odtworzenie połączeń z sąsiadami (osadzenie)
           ...
   ```

2. Dopisz import w `productions/__init__.py`.
3. Napisz `tests/test_pX.py`. Wzorem jest `tests/test_p0.py`, a testy pogrupuj tak samo jak kryteria oceniania:
   1. czy produkcja dobrze sprawdza, czy da się ją wykonać (dobry graf, złe atrybuty, graf osadzony w większym),
   2. czy wynik jest poprawny (reszta grafu nieuszkodzona, osadzenie, nowe wierzchołki i współrzędne),
   3. czy graf dobrze się rysuje,
   4. różne grafy testowe, w tym niepoprawny (np. brak krawędzi między wierzchołkami).

Wywołanie produkcji:

```python
P2().can_apply(g, a, b)   # czy można
P2().apply(g, a, b)       # wykonaj na konkretnych wierzchołkach (rzuca ProductionNotApplicable)
P2().find_matches(g)      # wszystkie pasujące miejsca
P2().apply_first(g)       # wykonaj w pierwszym pasującym miejscu
```

Przydatne metody grafu: `neighbor(id, bond)`, `neighbors(id)`, `add_element(...)`,
`remove_element(id)`, `connect(...)`, `disconnect(...)`, `snapshot()` (do porównań w testach), `validate()`.

Rysowanie: `render(graph, "sciezka/nazwa", title="...", highlight={id})` zapisuje
`nazwa_graph.png` (cp-graf z atrybutami) i `nazwa_mesh.png` (siatka: czerwone = RE, przerywane = BR, grube = brzeg,
czerwony środek = R = 1).
