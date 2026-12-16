"""Synthetic data so every example runs without any files."""
import numpy as np
import pandas as pd


def sales(n=240, seed=0):
    r = np.random.default_rng(seed)
    df = pd.DataFrame({"date": pd.date_range("2025-01-01", periods=n),
                       "city": r.choice(["Pune", "Mumbai", "Delhi"], n),
                       "channel": r.choice(["web", "store"], n)})
    t = np.arange(n)
    df["sales"] = 100 + 0.5 * t + 12 * np.sin(2 * np.pi * t / 7) + r.normal(0, 4, n)
    df["profit"] = df.sales * 0.2 + r.normal(0, 5, n)
    df["customers"] = r.integers(10, 90, n)
    return df


def grid(n=12):
    gx, gy = np.meshgrid(np.arange(n), np.arange(n))
    gx, gy = gx.ravel(), gy.ravel()
    return pd.DataFrame({"x": gx, "y": gy, "z": np.sin(gx / 2) * np.cos(gy / 2),
                         "u": -(gy - n / 2) / n, "v": (gx - n / 2) / n})
