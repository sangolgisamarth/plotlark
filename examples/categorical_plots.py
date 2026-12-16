from _data import sales
from plotlark import Plotter

p = Plotter(sales(), show=False, overwrite=True)
p.plot("bar", x="city", y="sales", save="bar.png")
p.plot("count", x="city", hue="channel", save="count.png")
p.plot("strip", x="city", y="sales", save="strip.png")
p.plot("grouped_bar", x="city", y="sales", hue="channel", save="grouped.png")
p.plot("stacked_bar", x="city", y="sales", hue="channel", save="stacked.png")
p.plot("donut", labels="city", values="sales", save="donut.png")
p.plot("cat", x="city", y="sales", kind="violin", save="cat.png")
