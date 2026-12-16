from _data import sales
from plotlark import Plotter

p = Plotter(sales(), show=False, overwrite=True)
p.plot("histogram", column="sales", bins=30, save="hist.png")
p.plot("box", x="city", y="sales", save="box.png")
p.plot("violin", x="city", y="sales", save="violin.png")
p.plot("correlation", save="corr.png")
p.plot("pairplot", columns=["sales", "profit", "customers"], save="pair.png")
p.plot("jointplot", x="sales", y="profit", save="joint.png")
p.plot("residual", x="sales", y="profit", save="resid.png")
p.compare("city", "sales")
print(p.stats)                       # test name, statistic, p-value
print(p.regression_summary("sales", "profit"))
