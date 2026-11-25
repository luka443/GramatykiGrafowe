# Newest Vertex Bisection – gramatyka cp-grafów

Produkcje P0–P4 realizujące adaptację siatki trójkątów algorytmem
Newest Vertex Bisection.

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


