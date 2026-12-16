# Architecture

```
src/plotlark/
  plotter.py          Plotter: the public object
  config.py           default settings
  exceptions.py       PlotlarkError and subclasses
  core/               registry (chart specs + status), engine (validate/style/draw/finish/export),
                      validation, result helpers
  data/               loader, DataFrame coercion, cleaning, profiling, type detection
  visualization/      one module per chart family; each chart registers a ChartSpec
  backends/           native access: p.matplotlib(...) and p.seaborn(...)
  themes/             theme manager and palettes
  statistics/         correlation, regression, distribution tests, outliers
  exports/            image, vector, HTML report
  interactive/        OPTIONAL Plotly charts and HTML dashboard
  utils/              helpers, colours, formatting, keyword matcher
```

## How a call flows
`Plotter.plot` → `core.engine.render`:
1. resolve the name through the registry (aliases such as `hist`→`histogram`);
2. split settings from data arguments and chart parameters; reject arguments the chart does not use;
3. choose the backend (`auto` prefers Seaborn, else Matplotlib; explicit requests are never substituted);
4. validate columns, numeric types, emptiness;
5. apply theme/palette in a context (nothing leaks into global Matplotlib state);
6. call the chart's draw function; translate bad-option errors into `InvalidOptionError`;
7. apply settings (labels, limits, legend...), then save/show.

## Adding a chart
Write a draw function taking a `Ctx`, then `add(name, family, summary, seaborn=..., matplotlib=...,
args=..., required=..., numeric=..., example={...})`. The generic test suite then checks it against
the ten requirements automatically.
