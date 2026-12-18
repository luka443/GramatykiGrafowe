"""GRUPA2 - Wywód 1 (Zadanie 1, slajd 10): łamiemy tylko T7, sterownik robi resztę i się zatrzymuje.

python wywod_grupa2_1.py   -> rysunki krok po kroku w demo_output/grupa2_wywod1/
"""

from pathlib import Path

from cpgraph.meshes import grupa2
from cpgraph.visualize import render
from driver import Driver

MARK = (5.10, -1.00)  # punkt leżący wewnątrz T7


def element_at(graph, point):
    hits = [nid for nid, el in graph.nodes.items() if el.contains(point)]
    assert len(hits) == 1, (point, hits)
    return hits[0]


def describe(step):
    return f"{step.production}({', '.join(f'T{n}' for n in step.nodes)})"


def main(out: str = "demo_output/grupa2_wywod1"):
    folder = Path(out)
    folder.mkdir(parents=True, exist_ok=True)
    g = grupa2()
    render(g, folder / "krok_00", title="Graf startowy")

    d = Driver(g)
    marked = element_at(g, MARK)
    assert marked == 7, marked  # punkt ma trafiać w T7
    d.refine(marked)  # jedno łamanie = jeden wywód ze slajdu 10

    for k, s in enumerate(d.steps, start=1):
        title = f"Krok {k}: {describe(s)}"
        # render zapisuje dwa pliki: krok_XX_graph.png (cp-graf) i krok_XX_mesh.png (siatka)
        render(s.graph, folder / f"krok_{k:02d}", title=title, highlight=s.nodes)
        print(f"{k:2d}. {describe(s):14s} nowe: {sorted(s.created)}")
    render(g, folder / "koniec", title="Graf końcowy")

    assert g.validate() == []
    assert len(g) == 11, len(g)  # 7 - 2 + 4 - 2 + 4: stan z ostatniego panelu slajdu 10
    print("zaznaczony element: T%d, elementów na końcu: %d" % (marked, len(g)))
    return d, marked


if __name__ == "__main__":
    main()
