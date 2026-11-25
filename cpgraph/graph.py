from __future__ import annotations

import copy
import itertools
from dataclasses import dataclass, field

Point = tuple[float, float]
BondRef = tuple[int, int]

BOND_IDS = (1, 2, 3)


def _close(a: Point, b: Point, eps: float = 1e-9) -> bool:
    return abs(a[0] - b[0]) < eps and abs(a[1] - b[1]) < eps


def _same_segment(s1: tuple[Point, Point], s2: tuple[Point, Point]) -> bool:
    return (_close(s1[0], s2[0]) and _close(s1[1], s2[1])) or (
        _close(s1[0], s2[1]) and _close(s1[1], s2[0])
    )


@dataclass
class Bond:
    RE: int = 0
    B: int = 0
    BR: int = 0


@dataclass
class Element:
    id: int
    P1: Point
    P2: Point
    P3: Point
    R: int = 0
    label: str = "T"
    bonds: dict[int, Bond] = field(default_factory=lambda: {i: Bond() for i in BOND_IDS})

    @property
    def points(self) -> tuple[Point, Point, Point]:
        return (self.P1, self.P2, self.P3)

    def point(self, i: int) -> Point:
        return self.points[i - 1]

    def bond_segment(self, i: int) -> tuple[Point, Point]:
        a, b = [p for k, p in enumerate(self.points, start=1) if k != i]
        return (a, b)

    def centroid(self) -> Point:
        return (
            (self.P1[0] + self.P2[0] + self.P3[0]) / 3,
            (self.P1[1] + self.P2[1] + self.P3[1]) / 3,
        )

    def area(self) -> float:
        (x1, y1), (x2, y2), (x3, y3) = self.points
        return abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)) / 2

    def contains(self, p: Point, eps: float = 1e-12) -> bool:
        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        d1 = cross(self.P1, self.P2, p)
        d2 = cross(self.P2, self.P3, p)
        d3 = cross(self.P3, self.P1, p)
        has_neg = d1 < -eps or d2 < -eps or d3 < -eps
        has_pos = d1 > eps or d2 > eps or d3 > eps
        return not (has_neg and has_pos)

    def refinement_bond(self) -> int | None:
        for i in BOND_IDS:
            if self.bonds[i].RE == 1:
                return i
        return None

    def peak(self) -> Point | None:
        i = self.refinement_bond()
        return None if i is None else self.point(i)


class CPGraph:

    def __init__(self) -> None:
        self.nodes: dict[int, Element] = {}
        self._links: dict[BondRef, BondRef] = {}
        self._next_id = 1

    def add_element(
        self,
        P1: Point,
        P2: Point,
        P3: Point,
        R: int = 0,
        refinement_bond: int | None = None,
        node_id: int | None = None,
    ) -> int:
        if node_id is None:
            node_id = self._next_id
        if node_id in self.nodes:
            raise ValueError(f"Element o id {node_id} już istnieje")
        self._next_id = max(self._next_id, node_id + 1)
        el = Element(node_id, tuple(P1), tuple(P2), tuple(P3), R=R)
        for i in BOND_IDS:
            el.bonds[i].B = 1
        if refinement_bond is not None:
            el.bonds[refinement_bond].RE = 1
        self.nodes[node_id] = el
        return node_id

    def connect(self, a: int, bond_a: int, b: int, bond_b: int) -> None:
        for ref in ((a, bond_a), (b, bond_b)):
            if ref in self._links:
                raise ValueError(f"Bond {ref} jest już połączony")
        self._links[(a, bond_a)] = (b, bond_b)
        self._links[(b, bond_b)] = (a, bond_a)
        self.nodes[a].bonds[bond_a].B = 0
        self.nodes[b].bonds[bond_b].B = 0

    def disconnect(self, a: int, bond_a: int) -> None:
        other = self._links.pop((a, bond_a), None)
        if other is None:
            return
        self._links.pop(other, None)
        self.nodes[a].bonds[bond_a].B = 1
        if other[0] in self.nodes:
            self.nodes[other[0]].bonds[other[1]].B = 1

    def remove_element(self, node_id: int) -> None:
        for i in BOND_IDS:
            self.disconnect(node_id, i)
        del self.nodes[node_id]

    def connect_by_geometry(self) -> None:
        refs = [(nid, i) for nid in self.nodes for i in BOND_IDS if (nid, i) not in self._links]
        for (a, ia), (b, ib) in itertools.combinations(refs, 2):
            if a == b or (a, ia) in self._links or (b, ib) in self._links:
                continue
            if _same_segment(self.nodes[a].bond_segment(ia), self.nodes[b].bond_segment(ib)):
                self.connect(a, ia, b, ib)

    def element(self, node_id: int) -> Element:
        return self.nodes[node_id]

    def neighbor(self, node_id: int, bond: int) -> BondRef | None:
        return self._links.get((node_id, bond))

    def neighbors(self, node_id: int) -> list[int]:
        return [ref[0] for i in BOND_IDS if (ref := self.neighbor(node_id, i))]

    def edges(self) -> list[tuple[BondRef, BondRef]]:
        seen, out = set(), []
        for a, b in self._links.items():
            key = frozenset((a, b))
            if key not in seen:
                seen.add(key)
                out.append(tuple(sorted((a, b))))
        return sorted(out)

    def __len__(self) -> int:
        return len(self.nodes)

    def copy(self) -> "CPGraph":
        return copy.deepcopy(self)

    def snapshot(self) -> dict:
        return {
            "nodes": {
                nid: (el.label, el.points, el.R,
                      tuple((b.RE, b.B, b.BR) for _, b in sorted(el.bonds.items())))
                for nid, el in sorted(self.nodes.items())
            },
            "edges": self.edges(),
        }

    def validate(self) -> list[str]:
        errors = []
        for nid, el in self.nodes.items():
            if el.label != "T":
                errors.append(f"{nid}: etykieta {el.label!r} zamiast 'T'")
            if el.R not in (0, 1):
                errors.append(f"{nid}: R = {el.R}")
            if el.area() <= 0:
                errors.append(f"{nid}: zdegenerowany trójkąt")
            if sorted(el.bonds) != list(BOND_IDS):
                errors.append(f"{nid}: bondy {sorted(el.bonds)}")
                continue
            if sum(b.RE for b in el.bonds.values()) > 1:
                errors.append(f"{nid}: więcej niż jedna krawędź podziału (RE)")
            for i, b in el.bonds.items():
                for name in ("RE", "B", "BR"):
                    if getattr(b, name) not in (0, 1):
                        errors.append(f"{nid}.{i}: {name} = {getattr(b, name)}")
                other = self.neighbor(nid, i)
                if (other is None) != (b.B == 1):
                    errors.append(f"{nid}.{i}: B = {b.B}, a sąsiad = {other}")
                if other is not None:
                    if other[0] not in self.nodes:
                        errors.append(f"{nid}.{i}: sąsiad {other[0]} nie istnieje")
                    elif self.neighbor(*other) != (nid, i):
                        errors.append(f"{nid}.{i}: połączenie niesymetryczne")
                    elif not _same_segment(el.bond_segment(i),
                                           self.nodes[other[0]].bond_segment(other[1])):
                        errors.append(f"{nid}.{i}: wspólny bok ma różne współrzędne")
        return errors

    def __repr__(self) -> str:
        return f"CPGraph({len(self.nodes)} elementów, {len(self.edges())} krawędzi)"
