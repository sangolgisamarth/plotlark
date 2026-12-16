from _data import grid
from plotlark import Plotter

p = Plotter(grid(), show=False, overwrite=True)
p.plot("3d_scatter", x="x", y="y", z="z", save="3d_scatter.png")
p.plot("3d_surface", x="x", y="y", z="z", save="3d_surface.png")
p.plot("3d_wireframe", x="x", y="y", z="z", save="3d_wire.png")
p.plot("3d_contour", x="x", y="y", z="z", save="3d_contour.png")
p.plot("3d_bar", x="x", y="y", z="z", save="3d_bar.png")
ax = p.last                       # a real Axes3D: rotate the camera with native Matplotlib
ax.view_init(elev=30, azim=45)
