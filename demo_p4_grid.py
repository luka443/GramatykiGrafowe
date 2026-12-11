from cpgraph.meshes import square_grid
from cpgraph.visualize import render
from productions.p4 import P4

g = square_grid(2)

# Do rafinacji oznaczamy brzegowy bok trojkata zawierajacego punkt (0.9, 0.3):
# BR = 1 na bondzie 1, ktory ma juz RE = 1 i B = 1.
marked = next(el for el in g.nodes.values() if el.contains((0.9, 0.3)) and el.bonds[1].B == 1)
marked.bonds[1].BR = 1

p4 = P4()
target = p4.find_matches(g)[0]
print("P4 pasuje do:", target)

render(g, "demo_output/p4_grid_1_before", title="Przed P4 (siatka 2x2)", highlight=set(target))
before = set(g.nodes)
p4.apply(g, *target)
render(g, "demo_output/p4_grid_2_after", title=f"Po P4 na T{target[0]}", highlight=set(g.nodes) - before)

print("Graf poprawny:", g.validate() == [])
print("Rysunki zapisane w demo_output/")
