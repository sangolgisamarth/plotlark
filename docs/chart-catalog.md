# Chart catalog

Generated from the chart registry (`plotlark --catalog-md`). A chart is listed as **tested** only when automated tests cover it.

## Categorical

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `bar` |  | seaborn, matplotlib | tested | Average (or other summary) of a value for each category |
| `count` |  | seaborn, matplotlib | tested | Number of rows in each category |
| `strip` |  | seaborn | tested | Every observation, jittered, per category |
| `swarm` |  | seaborn | tested | Every observation, non-overlapping, per category |
| `point` |  | seaborn | tested | Mean with confidence interval per category |
| `cat` | `catplot` | seaborn | tested | Any categorical chart on a Seaborn grid (kind=, col=, row=) |

## Composition

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `pie` |  | matplotlib | tested | Share of each category in a whole |
| `donut` |  | matplotlib | tested | Pie chart with a hole |
| `stacked_bar` | `stacked` | matplotlib | tested | Parts of a total stacked within each category |
| `grouped_bar` |  | seaborn, matplotlib | tested | Side-by-side bars for each group within a category |
| `area` |  | matplotlib | tested | Filled trend, stacked by group when hue is given |
| `stackplot` |  | matplotlib | tested | Several columns stacked over x |

## Distribution

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `histogram` | `hist` | seaborn, matplotlib | tested | Frequency distribution |
| `kde` |  | seaborn | tested | Smoothed distribution |
| `ecdf` |  | seaborn, matplotlib | tested | Cumulative distribution |
| `rug` |  | seaborn | tested | Individual observation positions |
| `box` |  | seaborn, matplotlib | tested | Quartiles and outliers |
| `violin` |  | seaborn, matplotlib | tested | Distribution shape |
| `boxen` |  | seaborn | tested | Distribution across many quantiles |
| `hist2d` |  | seaborn, matplotlib | tested | Joint frequency distribution of two variables |
| `kde2d` |  | seaborn | tested | Two-variable density |

## Matrix

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `heatmap` |  | seaborn, matplotlib | tested | Colour-coded table: correlation (default) or a pivot of x, y and values |
| `matrix` |  | matplotlib | tested | Plain matrix display (matshow) of correlation or your own matrix |
| `imshow` |  | matplotlib | tested | Display an image or a 2D array |
| `pcolormesh` |  | matplotlib | tested | Colour-filled grid cells from x, y, z on a regular grid |
| `clustermap` |  | seaborn | tested | Heatmap with rows and columns clustered by similarity |

## Relational

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `scatter` |  | seaborn, matplotlib | tested | Relationship between two variables |
| `line` |  | seaborn, matplotlib | tested | Trends and continuous values |
| `bubble` |  | seaborn, matplotlib | tested | Two variables plus a third shown as marker size |
| `hexbin` |  | matplotlib | tested | Dense two-dimensional observations in hexagonal bins |
| `regression` | `reg` | seaborn, matplotlib | tested | Relationship with a fitted regression line |

## Scientific

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `errorbar` |  | matplotlib | tested | Values with error bars |
| `stem` |  | matplotlib | tested | Discrete values drawn as stems |
| `quiver` |  | matplotlib | tested | Arrows showing direction and size at each point |
| `vector_field` |  | matplotlib | tested | Unit arrows coloured by vector magnitude |
| `streamplot` |  | matplotlib | tested | Streamlines of a vector field on a regular grid |
| `contour` |  | matplotlib | tested | Contour lines of z over x and y |
| `contourf` |  | matplotlib | tested | Filled contours of z over x and y |
| `eventplot` |  | matplotlib | tested | Tick marks at event times (one row per group) |
| `spectrogram` |  | matplotlib | tested | Frequency content of a signal over time |

## Statistical

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `residual` | `resid` | seaborn, matplotlib | tested | Residuals of a linear fit (should look random) |
| `correlation` |  | seaborn, matplotlib | tested | Correlation matrix of numeric columns (not proof of cause) |
| `pairplot` |  | seaborn | tested | Every numeric pair as scatter plots with distributions on the diagonal |
| `jointplot` |  | seaborn | tested | Two variables with their individual distributions |
| `lmplot` |  | seaborn | tested | Linear model plot, optionally split into panels |
| `relplot` |  | seaborn | tested | Scatter or line plot on a grid of panels (col=, row=) |
| `displot` |  | seaborn | tested | Histogram, KDE or ECDF on a grid of panels (col=, row=) |
| `distribution` |  | seaborn | tested | Compare distributions of several columns, or of one column by group |

## Three_D

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `3d_scatter` | `scatter3d` | matplotlib | tested | Points in 3D space |
| `3d_line` |  | matplotlib | tested | A path through 3D space (points joined in data order) |
| `3d_surface` |  | matplotlib | tested | A surface z(x, y); scattered points are triangulated |
| `3d_wireframe` |  | matplotlib | tested | Wireframe of z on a regular x/y grid |
| `3d_contour` |  | matplotlib | tested | Contour lines of z drawn in 3D on a regular grid |
| `3d_bar` |  | matplotlib | tested | Bars rising from the x/y plane to z |

## Time_Series

| Chart | Aliases | Backends | Status | Purpose |
| --- | --- | --- | --- | --- |
| `step` |  | seaborn, matplotlib | tested | Values that hold until the next change |
| `rolling` |  | matplotlib | tested | Raw values with a rolling average |
| `seasonal_decomposition` |  | matplotlib | tested | Split a series into trend, seasonal and residual parts |
| `forecast` |  | matplotlib | experimental | Extend a trend line into the future (simple polynomial trend) |

