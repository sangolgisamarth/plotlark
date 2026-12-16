import matplotlib

matplotlib.use("Agg")

import numpy as np
import pandas as pd
import pytest


@pytest.fixture(scope="session")
def df():
    r = np.random.default_rng(0)
    gx, gy = np.meshgrid(np.arange(8), np.arange(8))
    gx, gy = gx.ravel(), gy.ravel()
    return pd.DataFrame({
        "a": r.normal(size=64), "b": r.normal(size=64), "c": r.uniform(1, 2, 64),
        "g": r.choice(["x", "y", "z"], 64), "h": r.choice(["m", "n"], 64),
        "date": pd.date_range("2026-01-01", periods=64),
        "gx": gx, "gy": gy, "gz": np.sin(gx / 2) + np.cos(gy / 2),
        "gu": -(gy - 3.5) / 4, "gv": (gx - 3.5) / 4,
    })


@pytest.fixture(autouse=True)
def _close_figures():
    yield
    import matplotlib.pyplot as plt
    plt.close("all")
