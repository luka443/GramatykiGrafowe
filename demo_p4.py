from cpgraph import CPGraph
from cpgraph.visualize import render
from productions.p4 import P4

g = CPGraph()
g.add_element((0.0, 1.0), (0.0, 0.0), (2.0, 0.0), refinement_bond=1)
g.nodes[1].bonds[1].BR = 1
g.add_element((0.0, 1.0), (-1.0, 1.0), (0.0, 0.0))
g.add_element((0.0, 1.0), (2.0, 0.0), (1.0, 2.0))
g.connect_by_geometry()

p4 = P4()
target = p4.find_matches(g)[0]
print("P4 pasuje do:", target)

render(g, "demo_output/p4_1_before", title="Przed P4", highlight=set(target))
p4.apply(g, *target)
new = set(g.nodes) - {2, 3}
render(g, "demo_output/p4_2_after", title=f"Po P4 na T{target[0]}", highlight=new)

print("Graf poprawny:", g.validate() == [])
