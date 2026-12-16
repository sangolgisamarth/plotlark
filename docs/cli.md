# Command line

```bash
plotlark data.csv                                   # key findings
plotlark data.csv --profile                         # column profile
plotlark data.csv --plot scatter --x sales --y profit --save out.png
plotlark data.csv --auto --save out.png             # recommended chart
plotlark data.csv --ask "average sales by city" --save out.png
plotlark data.csv --report report.html
plotlark data.csv --dashboard dash.html
plotlark --charts                                   # list all charts
plotlark --catalog-md > docs/chart-catalog.md       # regenerate the catalog
```
`--overwrite` allows replacing existing files. Exit code 2 means a Plotlark error (printed to stderr).

## Safety options
- `--max-mb MB` refuses input files larger than the given size (exit code 2).
- `--redact` (with `--report`) writes a schema-only report: column names, types and missing counts, no data values.
