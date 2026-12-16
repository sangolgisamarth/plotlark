# Seaborn backend

`p.seaborn(name, x=, y=, hue=, ..., **native_kwargs)` calls Seaborn by its own function name:

Axes-level (return an `Axes`): `scatterplot lineplot histplot kdeplot ecdfplot rugplot boxplot violinplot
boxenplot stripplot swarmplot barplot countplot pointplot regplot residplot heatmap`.
Figure-level (return a grid object): `relplot displot catplot lmplot jointplot pairplot clustermap`.

`heatmap` and `clustermap` accept `data="correlation"` (default) or your own matrix. Figure-level functions
return different objects (`FacetGrid`, `JointGrid`, `PairGrid`, `ClusterGrid`), so they are handled separately:
the figure is `grid.figure`, and `p.save()` works for all of them.

In the unified API, giving `col=` or `row=` to a chart such as `scatter`, `line`, `histogram`, `bar` or `box`
switches to the matching figure-level function automatically (Seaborn backend only).
