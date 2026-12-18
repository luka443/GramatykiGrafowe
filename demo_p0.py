from cpgraph.meshes import square_grid
from cpgraph.visualize import render
from productions.p4 import P4, contains_point

g = square_grid(2)
p4 = P4(contains_point((0.9, 0.3)))

target = p4.find_matches(g)[0]
print("P0 pasuje do:", target)

render(g, "demo_output/1_before", title="Przed P0", highlight=set(target))
p4.apply(g, *target)
render(g, "demo_output/2_after", title=f"Po P0 na T{target[0]}", highlight=set(target))

print("Graf poprawny:", g.validate() == [])
print("Rysunki zapisane w demo_output/")
