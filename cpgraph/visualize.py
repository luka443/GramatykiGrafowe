from __future__ import annotations

import math
from pathlib import Path

import graphviz

from .graph import BOND_IDS, CPGraph

RED = "#d62728"
RED_FILL = "#f8c9c9"
BR_FILL = "#ffe08a"
HIGHLIGHT = "#1f77b4"


def _fmt(p) -> str:
    return f"({p[0]:g}, {p[1]:g})"


def _auto_scale(graph: CPGraph, min_gap_inch: float) -> float:
    cs = [el.centroid() for el in graph.nodes.values()]
    if len(cs) < 2:
        return 1.0
    dmin = min(math.dist(a, b) for i, a in enumerate(cs) for b in cs[i + 1:])
    return min_gap_inch / dmin if dmin > 0 else 1.0


def _node_label(el, highlighted: bool) -> str:
    head_bg = RED_FILL if el.R == 1 else "#eeeeee"
    border = HIGHLIGHT if highlighted else "black"
    rows = [
        f'<TR><TD COLSPAN="4" BGCOLOR="{head_bg}"><B>T{el.id}</B>  R={el.R}</TD></TR>',
        f'<TR><TD COLSPAN="4"><FONT POINT-SIZE="8">P1={_fmt(el.P1)} P2={_fmt(el.P2)} '
        f"P3={_fmt(el.P3)}</FONT></TD></TR>",
        '<TR><TD><FONT POINT-SIZE="8">bond</FONT></TD><TD><FONT POINT-SIZE="8">RE</FONT></TD>'
        '<TD><FONT POINT-SIZE="8">B</FONT></TD><TD><FONT POINT-SIZE="8">BR</FONT></TD></TR>',
    ]
    for i in BOND_IDS:
        b = el.bonds[i]
        bg = BR_FILL if b.BR else "white"
        re_txt = f'<FONT COLOR="{RED}"><B>1</B></FONT>' if b.RE else "0"
        rows.append(
            f'<TR><TD PORT="b{i}" BGCOLOR="{bg}">{i}</TD><TD BGCOLOR="{bg}">{re_txt}</TD>'
            f'<TD BGCOLOR="{bg}">{b.B}</TD><TD BGCOLOR="{bg}">{b.BR}</TD></TR>'
        )
    return (
        f'<<TABLE BORDER="{3 if highlighted else 1}" COLOR="{border}" CELLBORDER="1" '
        f'CELLSPACING="0" CELLPADDING="2" BGCOLOR="white">' + "".join(rows) + "</TABLE>>"
    )


def graph_to_dot(graph: CPGraph, title: str = "", highlight=(), scale: float | None = None) -> graphviz.Graph:
    scale = scale or _auto_scale(graph, min_gap_inch=3.0)
    dot = graphviz.Graph(engine="neato")
    dot.attr(label=title, labelloc="t", fontsize="16", overlap="true", splines="true", outputorder="edgesfirst")
    dot.attr("node", shape="plaintext", fontsize="10", fontname="Helvetica")
    for nid, el in sorted(graph.nodes.items()):
        cx, cy = el.centroid()
        dot.node(str(nid), label=_node_label(el, nid in highlight), pos=f"{cx * scale:.3f},{cy * scale:.3f}!")
    for (a, ba), (b, bb) in graph.edges():
        dot.edge(f"{a}:b{ba}", f"{b}:b{bb}", color="#555555", penwidth="1.5")
    return dot


def mesh_to_dot(graph: CPGraph, title: str = "", highlight=(), scale: float | None = None) -> graphviz.Graph:
    if scale is None:
        xs = [p[0] for el in graph.nodes.values() for p in el.points]
        ys = [p[1] for el in graph.nodes.values() for p in el.points]
        span = max(max(xs) - min(xs), max(ys) - min(ys)) or 1.0
        scale = 6.0 / span
    dot = graphviz.Graph(engine="neato")
    dot.attr(label=title, labelloc="t", fontsize="16", overlap="true", splines="false", outputorder="edgesfirst")

    point_ids: dict[tuple, str] = {}

    def pid(p):
        key = (round(p[0], 9), round(p[1], 9))
        if key not in point_ids:
            point_ids[key] = f"p{len(point_ids)}"
            dot.node(point_ids[key], label="", shape="point", width="0.06",
                     pos=f"{p[0] * scale:.3f},{p[1] * scale:.3f}!")
        return point_ids[key]

    segs: dict[frozenset, dict] = {}
    for el in graph.nodes.values():
        for i in BOND_IDS:
            a, b = el.bond_segment(i)
            key = frozenset((pid(a), pid(b)))
            s = segs.setdefault(key, {"RE": 0, "BR": 0, "B": 0})
            bond = el.bonds[i]
            s["RE"] |= bond.RE
            s["BR"] |= bond.BR
            s["B"] |= bond.B
    for key, s in segs.items():
        a, b = sorted(key)
        dot.edge(a, b,
                 color=RED if s["RE"] else "black",
                 style="dashed" if s["BR"] else "solid",
                 penwidth="3" if s["B"] else "1.3")

    for nid, el in sorted(graph.nodes.items()):
        cx, cy = el.centroid()
        dot.node(f"T{nid}", label=f"T{nid}", shape="circle", fontsize="9", width="0.3", fixedsize="true",
                 style="filled", fillcolor=RED_FILL if el.R else "white",
                 color=HIGHLIGHT if nid in highlight else "gray40",
                 penwidth="2.5" if nid in highlight else "1",
                 pos=f"{cx * scale:.3f},{cy * scale:.3f}!")
    return dot


def render(graph: CPGraph, filename: str | Path, title: str = "", highlight=(), fmt: str = "png") -> list[Path]:
    filename = Path(filename)
    filename.parent.mkdir(parents=True, exist_ok=True)
    out = []
    for suffix, fn in (("graph", graph_to_dot), ("mesh", mesh_to_dot)):
        dot = fn(graph, title=title, highlight=highlight)
        path = dot.render(filename=f"{filename}_{suffix}", format=fmt, cleanup=True)
        out.append(Path(path))
    return out
