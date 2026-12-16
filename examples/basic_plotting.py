from _data import sales
from plotlark import Plotter

p = Plotter(sales(), show=False, overwrite=True)
p.plot("line", x="date", y="sales", save="line.png")
p.plot("scatter", x="sales", y="profit", hue="city", save="scatter.png")
p.plot("bubble", x="sales", y="profit", size="customers", save="bubble.png")
p.plot("hexbin", x="sales", y="profit", save="hexbin.png")
p.plot("regression", x="sales", y="profit", save="regression.png")
print(p.recommend(x="date", y="sales"))
