# Matplotlib backend

`p.matplotlib(name, x=, y=, z=, column=, labels=, values=, ..., **native_kwargs)` calls the Matplotlib method
with columns converted to arrays. Nothing is aggregated or restyled by plotlark; native keyword arguments
go straight to Matplotlib and an invalid one raises `InvalidOptionError`.

Supported names: `plot scatter bar barh step stem hexbin hist2d fill_between hist boxplot violinplot pie imshow
stackplot errorbar quiver streamplot contour contourf pcolormesh eventplot specgram scatter3D plot3D
plot_trisurf plot_surface plot_wireframe contour3D`.

```python
ax = p.matplotlib("scatter", x="sales", y="profit", marker="x", s=60)
ax.annotate("peak", (120, 40)); ax.set_title("mine")      # normal Matplotlib from here
fig = ax.figure
fig, axes = plt.subplots(1, 2)
p.matplotlib("hist", column="sales", ax=axes[0])           # draw into your own subplots
```
Returned objects are real `Axes` / `Figure`, so subplots, colorbars, annotations, axis scales, tick
formatting, 3D axes and `savefig` all work as usual.
