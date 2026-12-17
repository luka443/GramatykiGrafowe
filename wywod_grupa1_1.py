"""GRUPA1 - Wywód 1: łamiemy T5 (P0, P1), reszta wykonuje się sterownikiem."""
from cpgraph import CPGraph
from cpgraph.visualize import render
from driver import Driver


def start_graph() -> CPGraph:
    # Współrzędne odczytane z rysunku (slajd 9 z NewestVertex_part2.pdf).
    L, R, TOP, BOT = (-3.5, 0.0), (3.5, 0.0), (0.0, 1.7), (0.0, -2.1)
    A, C = (0.1, 0.8), (0.2, -0.1)
    g = CPGraph()
    # każdy trójkąt: (peak, ., .) - bond 1 (naprzeciw peaku) jest krawędzią podziału (RE)
    g.add_element(L, BOT, C, refinement_bond=1, node_id=2)
    g.add_element(R, BOT, C, refinement_bond=1, node_id=3)
    g.add_element(A, TOP, R, refinement_bond=1, node_id=4)
    g.add_element(A, C, R, refinement_bond=1, node_id=5)
    g.add_element(A, L, TOP, refinement_bond=1, node_id=6)
    g.add_element(A, L, C, refinement_bond=1, node_id=7)
    g.connect_by_geometry()
    assert g.validate() == []
    return g


def main(out: str = "demo_output/grupa1_wywod1") -> Driver:
    g = start_graph()
    render(g, f"{out}/0_start", title="Graf startowy")
    n = 0

    def on_step(step):
        nonlocal n
        n += 1
        render(step.graph, f"{out}/{n}_{step.production}",
               title=f"{n}. {step.production} na {step.nodes}", highlight=step.created or set(step.nodes))
        print(f"{n}. {step.production}{step.nodes} -> nowe: {sorted(step.created)}")

    d = Driver(g, on_step)
    d.refine(5)
    assert g.validate() == []
    return d


if __name__ == "__main__":
    main()
