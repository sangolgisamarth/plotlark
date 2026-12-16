import numpy as np
import pandas as pd
from _data import grid
from plotlark import Plotter

g = Plotter(grid(), show=False, overwrite=True)
g.plot("contourf", x="x", y="y", z="z", save="contourf.png")
g.plot("vector_field", x="x", y="y", u="u", v="v", save="vectors.png")
g.plot("streamplot", x="x", y="y", u="u", v="v", save="stream.png")
g.plot("pcolormesh", x="x", y="y", z="z", save="mesh.png")

r = np.random.default_rng(0)
sig = pd.DataFrame({"t": np.arange(400), "signal": np.sin(np.arange(400) / 5) + r.normal(0, 0.2, 400)})
s = Plotter(sig, show=False, overwrite=True)
s.plot("spectrogram", column="signal", fs=10, save="spectrogram.png")
pts = pd.DataFrame({"x": range(10), "y": r.normal(5, 1, 10), "err": r.uniform(0.2, 0.6, 10)})
Plotter(pts, show=False, overwrite=True).plot("errorbar", x="x", y="y", yerr="err", save="errorbar.png")
