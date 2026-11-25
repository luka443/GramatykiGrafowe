from cpgraph.meshes import square_grid
from cpgraph.visualize import render
from productions.p0 import P0, contains_point

g = square_grid(2)
p0 = P0(contains_point((0.9, 0.3)))

target = p0.find_matches(g)[0]
print("P0 pasuje do:", target)

render(g, "demo_output/1_before", title="Przed P0", highlight=set(target))
p0.apply(g, *target)
render(g, "demo_output/2_after", title=f"Po P0 na T{target[0]}", highlight=set(target))

print("Graf poprawny:", g.validate() == [])
print("Rysunki zapisane w demo_output/")
