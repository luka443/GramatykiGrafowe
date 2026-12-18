from cpgraph.meshes import square_grid
from cpgraph.visualize import render
from productions.p0 import P0
from productions.p1 import P1

g = square_grid(2)

p0 = P0()
p0.apply(g, 1)

p1 = P1()

target = p1.find_matches(g)[0]
print("P1 pasuje do:", target)

render(g, "demo_output/p1_before", title="Przed P1", highlight=set(target))

p1.apply(g, *target)

render(
    g,
    "demo_output/p1_after",
    title=f"Po P1 na T{target[0]}",
    highlight=set(target)
)

print("Graf poprawny:", g.validate() == [])
print("Rysunki zapisane w demo_output/")