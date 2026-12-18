# Sprawozdanie – Grupa 1, Wywód 1

**Temat:** adaptacja siatki trójkątów algorytmem Newest Vertex Bisection, zapisana jako gramatyka cp-grafów (produkcje P0–P4).

## 1. Cel

Pokazać wywód, w którym łamiemy trójkąt **T5** siatki startowej tak, aby siatka pozostała zgodna (bez hanging nodów). Produkcje P0 i P1 wybieramy ręcznie, a pozostałe wykonuje sterownik (`driver.py`) po compatibility chain.

Kod wywodu: `wywod_grupa1_1.py`. Uruchomienie: `python wywod_grupa1_1.py`. Rysunki trafiają do `demo_output/grupa1_wywod1/`.

## 2. Oznaczenia

- Każdy trójkąt to wierzchołek `T` cp-grafu z trzema bondami (bok = bond).
- Każdy bond ma flagi: `RE` (refinement edge, czyli krawędź dzielona), `BR` (zaznaczona do podziału), `B` (krawędź brzegowa).
- Na rysunkach siatki: czerwone linie to krawędzie podziału (RE), pogrubione to brzeg, a niebieskie kółka to elementy, które powstały w danym kroku.
- Każdy krok ma dwa rysunki: `*_mesh.png` (siatka) i `*_graph.png` (cp-graf).

## 3. Produkcje użyte w wywodzie

| Produkcja | Co robi |
|---|---|
| P0 | zaznacza element do złamania |
| P1 | zaznacza jego refinement edge (`BR=1`) |
| P2 | propagacja: sąsiad, który ma inną refinement edge, dostaje `BR=1` na swojej refinement edge; geometria się nie zmienia |
| P3 | dwa trójkąty ze wspólną refinement edge są łamione jednocześnie (powstają 4 nowe trójkąty) |
| P4 | złamanie trójkąta, którego refinement edge leży na brzegu (nie użyta w tym wywodzie) |

## 4. Definicja grafu startowego

Graf budujemy z 6 trójkątów (T2–T7), podając wierzchołki każdego z nich. `refinement_bond=1` oznacza, że refinement edge to bond 1 (bok naprzeciw pierwszego wierzchołka). Potem `connect_by_geometry()` łączy trójkąty o wspólnych bokach, a `validate()` sprawdza spójność grafu.

```python
def start_graph() -> CPGraph:
    # Współrzędne
    L, R, TOP, BOT = (-3.5, 0.0), (3.5, 0.0), (0.0, 1.7), (0.0, -2.1)
    A, C = (0.1, 0.8), (0.2, -0.1)
    g = CPGraph()

    g.add_element(L, BOT, C, refinement_bond=1, node_id=2)
    g.add_element(R, BOT, C, refinement_bond=1, node_id=3)
    g.add_element(A, TOP, R, refinement_bond=1, node_id=4)
    g.add_element(A, C, R, refinement_bond=1, node_id=5)
    g.add_element(A, L, TOP, refinement_bond=1, node_id=6)
    g.add_element(A, L, C, refinement_bond=1, node_id=7)
    g.connect_by_geometry()
    assert g.validate() == []
    return g
```

![Graf startowy](demo_output/grupa1_wywod1/0_start_mesh.png)

## 5. Sterownik (`driver.py`)

Sterownik realizuje compatibility chain. Składa się z klasy `Step`, metody pomocniczej `_do` i metody `refine`.

### `Step` i `_do`

`Step` opisuje jeden krok wywodu: nazwę produkcji, na jakich wierzchołkach ją zastosowano, kopię grafu po kroku i zbiór nowych wierzchołków. Metoda `_do` jest jedynym miejscem, w którym stosuje się produkcje. Zapamiętuje wierzchołki sprzed kroku, stosuje produkcję (`prod.apply`), zapisuje `Step` (nowe wierzchołki to różnica zbiorów) i wywołuje callback `on_step`, który rysuje rysunki.

```python
@dataclass
class Step:
    production: str
    nodes: tuple[int, ...]
    graph: CPGraph          # kopia grafu PO zastosowaniu produkcji
    created: set[int]       # id wierzchołków powstałych w tym kroku

    ...

    def _do(self, prod, *nodes: int) -> None:
        before = set(self.graph.nodes)
        prod.apply(self.graph, *nodes)
        step = Step(prod.name, nodes, self.graph.copy(), set(self.graph.nodes) - before)
        self.steps.append(step)
        if self.on_step:
            self.on_step(step)
```

### `refine`

Metoda `refine(node_id)` łamie trójkąt tak, aby siatka została zgodna:

```python
    def refine(self, node_id: int) -> None:
        """Łamie trójkąt node_id tak, żeby siatka pozostała zgodna (bez hanging nodów)."""
        g = self.graph
        self._do(self.p0, node_id)          # zaznaczenie elementu do złamania
        self._do(self.p1, node_id)          # zaznaczenie jego refinement edge
        stack = [node_id]                   # compatibility chain
        while stack:
            t = stack[-1]
            el = g.nodes[t]
            i = next(i for i in (1, 2, 3) if el.bonds[i].RE == 1 and el.bonds[i].BR == 1)
            nb = g.neighbor(t, i)
            if nb is None:                  # krawędź brzegowa
                self._do(self.p4, t)
                stack.pop()
            elif g.nodes[nb[0]].bonds[nb[1]].RE == 1:   # sąsiad dzieli tę samą refinement edge
                self._do(self.p3, nb[0], t)
                stack.pop()
            else:                           # propagacja w głąb łańcucha
                self._do(self.p2, t, nb[0])
                stack.append(nb[0])
```

Działanie:

1. P0 i P1 zaznaczają trójkąt i jego refinement edge, a trójkąt trafia na stos.
2. Dla trójkąta `t` ze szczytu stosu bierzemy jego refinement edge (`RE==1` i `BR==1`) i sąsiada `nb` za tą krawędzią.
3. Trzy przypadki:
    - brak sąsiada (krawędź brzegowa): **P4**, zdjęcie ze stosu;
    - sąsiad ma tę samą refinement edge: **P3** na obu trójkątach, zdjęcie ze stosu;
    - sąsiad ma inną refinement edge: **P2** (propagacja), sąsiad trafia na stos.
4. Pętla kończy się, gdy stos jest pusty.

Łamiemy trójkąt T5: `Driver(g, on_step).refine(5)`.

## 6. Przebieg wywodu

Sterownik utrzymuje stos (compatibility chain). Zaczyna od `[5]`.

| Krok | Produkcja | Opis | Nowe elementy |
|---|---|---|---|
| 1 | P0(5) | zaznaczenie T5 do złamania | – |
| 2 | P1(5) | zaznaczenie refinement edge T5 | – |
| 3 | P2(5, 3) | refinement edge T5 prowadzi do T3, który ma inną refinement edge, więc propagacja: `BR=1` dla T3, na stos trafia T3 | – |
| 4 | P3(2, 3) | T3 i T2 mają wspólną refinement edge, więc łamiemy oba naraz; T3 schodzi ze stosu | 8, 9, 10, 11 |
| 5 | P3(11, 5) | po kroku 4 sąsiadem T5 jest nowy T11 ze wspólną refinement edge, więc łamiemy T11 i T5; stos pusty | 12, 13, 14, 15 |

Dla każdego kroku podajemy widok siatki (`mesh`) i widok cp-grafu (`graph`). W grafie każdy wierzchołek to trójkąt z tabelą bondów (`RE`, `B`, `BR`), a elementy zmienione w danym kroku są wyróżnione niebieską ramką.

### Graf startowy

Siatka:

![Graf startowy – siatka](demo_output/grupa1_wywod1/0_start_mesh.png)

Cp-graf:

![Graf startowy – graf](demo_output/grupa1_wywod1/0_start_graph.png)

### Krok 1 – P0(5)

Siatka:

![Krok 1 – P0(5) – siatka](demo_output/grupa1_wywod1/1_P0_mesh.png)

Cp-graf:

![Krok 1 – P0(5) – graf](demo_output/grupa1_wywod1/1_P0_graph.png)

### Krok 2 – P1(5)

Siatka:

![Krok 2 – P1(5) – siatka](demo_output/grupa1_wywod1/2_P1_mesh.png)

Cp-graf:

![Krok 2 – P1(5) – graf](demo_output/grupa1_wywod1/2_P1_graph.png)

### Krok 3 – P2(5, 3), propagacja

Siatka:

![Krok 3 – P2(5, 3), propagacja – siatka](demo_output/grupa1_wywod1/3_P2_mesh.png)

Cp-graf:

![Krok 3 – P2(5, 3), propagacja – graf](demo_output/grupa1_wywod1/3_P2_graph.png)

### Krok 4 – P3(2, 3)

Siatka:

![Krok 4 – P3(2, 3) – siatka](demo_output/grupa1_wywod1/4_P3_mesh.png)

Cp-graf:

![Krok 4 – P3(2, 3) – graf](demo_output/grupa1_wywod1/4_P3_graph.png)

### Krok 5 – P3(11, 5), siatka końcowa

Siatka:

![Krok 5 – P3(11, 5), siatka końcowa – siatka](demo_output/grupa1_wywod1/5_P3_mesh.png)

Cp-graf:

![Krok 5 – P3(11, 5), siatka końcowa – graf](demo_output/grupa1_wywod1/5_P3_graph.png)

## 7. Wnioski

- Złamanie jednego trójkąta wymusiło złamanie jego sąsiadów (T3, T2). Robi to propagacja P2 razem z P3.
- Po ostatnim kroku `graph.validate()` zwraca pustą listę, czyli graf jest spójny. Nie ma hanging nodów i stos jest pusty.
- Łańcuch zakończył się na parze ze wspólną refinement edge (P3). Gdyby trafił na brzeg, zakończyłby go P4.
