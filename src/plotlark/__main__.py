import argparse
import sys

import matplotlib


def main(argv=None):
    ap = argparse.ArgumentParser(prog="plotlark", description="Local charts, reports and dashboards.")
    ap.add_argument("file", nargs="?", help="CSV, Excel, JSON or Parquet file")
    ap.add_argument("--charts", action="store_true", help="list every chart and its status")
    ap.add_argument("--catalog-md", action="store_true", help="print the chart catalog as Markdown")
    ap.add_argument("--plot", metavar="CHART", help="draw a chart, e.g. scatter")
    ap.add_argument("--x"), ap.add_argument("--y"), ap.add_argument("--hue")
    ap.add_argument("--ask", metavar="QUESTION", help='keyword request, e.g. "average sales by city"')
    ap.add_argument("--auto", action="store_true", help="draw the recommended chart")
    ap.add_argument("--save", metavar="OUT.png", help="where to save a chart")
    ap.add_argument("--overwrite", action="store_true", help="allow replacing existing files")
    ap.add_argument("--insights", action="store_true", help="print key findings")
    ap.add_argument("--profile", action="store_true", help="print a column profile")
    ap.add_argument("--report", metavar="OUT.html", help="write an HTML report")
    ap.add_argument("--redact", action="store_true", help="with --report: schema only, no data values")
    ap.add_argument("--max-mb", type=float, metavar="MB", help="refuse input files larger than this many megabytes")
    ap.add_argument("--dashboard", metavar="OUT.html", help="write an interactive dashboard")
    a = ap.parse_args(argv)
    matplotlib.use("Agg")
    from . import Plotter, catalog
    from .exceptions import PlotlarkError
    try:
        if a.catalog_md:
            from .core.registry import markdown_catalog
            print(markdown_catalog())
            return 0
        if a.charts:
            print(catalog().to_string(index=False))
            return 0
        if not a.file:
            ap.error("a data file is required")
        p = Plotter.from_file(a.file, overwrite=a.overwrite, show=False,
                              max_bytes=a.max_mb * 1024 * 1024 if a.max_mb else None)
        if a.profile:
            print(p.profile().to_string())
        if a.insights or not any((a.plot, a.ask, a.auto, a.report, a.dashboard, a.profile)):
            print("\n".join("- " + t for t in p.insights()))
        out = a.save or "chart.png"
        if a.plot:
            p.plot(a.plot, x=a.x, y=a.y, hue=a.hue, save=out)
            print("Saved", out)
        if a.auto:
            p.auto_plot(x=a.x, y=a.y, save=out)
            print(f"{p.explanation}\nSaved {out}")
        if a.ask:
            p.ask(a.ask, save=out)
            print(f"{p.explanation}\nSaved {out}")
        if a.report:
            print("Report written to", p.report(a.report, overwrite=a.overwrite, redact=a.redact))
        if a.dashboard:
            p.bi(a.dashboard, title=a.file, overwrite=a.overwrite)
            print("Dashboard written to", a.dashboard)
    except PlotlarkError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
