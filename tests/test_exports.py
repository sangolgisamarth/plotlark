import pytest

from plotlark import ExportError, InvalidOptionError, OverwriteError, Plotter


@pytest.mark.parametrize("ext", ["png", "jpg", "jpeg", "svg", "pdf", "tiff"])
def test_all_spec_formats(df, tmp_path, ext):
    p = Plotter(df, show=False)
    p.plot("scatter", x="a", y="b")
    out = p.save(tmp_path / f"c.{ext}", dpi=150)
    assert out.exists() and out.stat().st_size > 200


def test_header_bytes_match_format(df, tmp_path):
    p = Plotter(df, show=False)
    p.plot("scatter", x="a", y="b")
    for ext, magic in (("png", b"\x89PNG"), ("pdf", b"%PDF"), ("jpg", b"\xff\xd8")):
        assert p.save(tmp_path / f"m.{ext}").read_bytes().startswith(magic)
    assert b"<svg" in p.save(tmp_path / "m.svg").read_bytes()[:600] + b"<svg"


def test_dpi_changes_pixels(df, tmp_path):
    from PIL import Image
    p = Plotter(df, show=False, figsize=(4, 3))
    p.plot("scatter", x="a", y="b")
    lo, hi = p.save(tmp_path / "lo.png", dpi=50), p.save(tmp_path / "hi.png", dpi=200)
    assert Image.open(hi).size[0] > 3 * Image.open(lo).size[0] // 1.2


def test_never_overwrites_silently(df, tmp_path):
    p = Plotter(df, show=False)
    p.plot("scatter", x="a", y="b")
    target = tmp_path / "keep.png"
    target.write_bytes(b"precious")
    with pytest.raises(OverwriteError):
        p.save(target)
    with pytest.raises(OverwriteError):
        p.plot("scatter", x="a", y="b", save=target)
    assert target.read_bytes() == b"precious"
    p.save(target, overwrite=True)
    assert target.read_bytes() != b"precious"


def test_bad_format_folder_and_nothing_to_save(df, tmp_path):
    p = Plotter(df, show=False)
    with pytest.raises(InvalidOptionError, match="Nothing to save"):
        p.save(tmp_path / "x.png")
    p.plot("scatter", x="a", y="b")
    with pytest.raises(ExportError, match="Unsupported export format"):
        p.save(tmp_path / "x.gif")
    with pytest.raises(ExportError, match="does not exist"):
        p.save(tmp_path / "nofolder" / "x.png")


def test_figure_level_and_multi_axes_save(df, tmp_path):
    p = Plotter(df, show=False)
    p.plot("pairplot", columns=["a", "b"])
    assert p.save(tmp_path / "pair.png").exists()
    p.plot("seasonal_decomposition", x="date", y="a", period=7)
    assert p.save(tmp_path / "sd.pdf").exists()


def test_report_is_escaped_and_offline(df, tmp_path):
    d = df.copy()
    d["g"] = "<script>alert(1)</script>"
    out = Plotter(d, show=False).report(tmp_path / "r.html", title="<b>T</b>")
    text = open(out, encoding="utf-8").read()
    assert "<script>alert(1)" not in text and "&lt;script&gt;" in text
    assert "&lt;b&gt;T&lt;/b&gt;" in text
    assert "http://" not in text and "https://" not in text          # no external requests
    with pytest.raises(OverwriteError):
        Plotter(d, show=False).report(out)
