from _data import sales
from plotlark import Plotter

p = Plotter(sales(), show=False, overwrite=True)
p.plot("line", x="date", y="sales", save="ts_line.png")
p.plot("rolling", x="date", y="sales", window=7, save="ts_rolling.png")
p.plot("seasonal_decomposition", x="date", y="sales", period=7, save="ts_seasonal.png")
p.plot("forecast", x="date", y="sales", periods=30, save="ts_forecast.png")   # experimental
print(p.time_table("date", "sales", "M").head())
