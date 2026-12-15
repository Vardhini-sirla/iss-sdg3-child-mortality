"""
story_common.py -- Shared helpers for decision-story analyses (SDG 3.2.1).

Provides data loaders, World Bank API fetch, chart styling, and common utilities.
"""

import json, pathlib, time
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import numpy as np
import pandas as pd
import requests

BASE = pathlib.Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"
RAW = BASE / "data" / "raw"
STORIES = BASE / "stories"

SOURCE = "Source: World Bank WDI / UN IGME, SDG 3.2.1"

# -- Colour palette (matches existing charts.py) ----------------------------
C = {
    "primary": "#1b4f72",
    "female":  "#c0392b",
    "male":    "#2471a3",
    "accent":  "#e67e22",
    "balanced":"#27ae60",
    "light":   "#aed6f1",
    "gap":     "#f5b7b1",
    "grid":    "#ecf0f1",
    "grey":    "#bdc3c7",
    "dark":    "#2c3e50",
    "improve": "#27ae60",
    "worsen":  "#c0392b",
}

# -- Chart defaults ---------------------------------------------------------
FIGSIZE = (16, 9)
DPI = 200
COVER_SIZE = (12, 6.75)
FONT_FAMILY = "sans-serif"

plt.rcParams.update({
    "font.family": FONT_FAMILY,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "xtick.labelsize": 9,
    "ytick.labelsize": 9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "savefig.bbox": "tight",
})


def style_ax(ax, title=""):
    """Apply standard styling to an axis."""
    ax.set_title(title, fontsize=14, fontweight="bold", pad=12)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_facecolor("white")
    ax.figure.patch.set_facecolor("white")
    return ax


def add_source(fig, text=SOURCE):
    """Add source footnote to bottom-left of figure."""
    fig.text(0.02, 0.01, text, fontsize=7, color="grey", style="italic")


def save_chart(fig, path, dpi=DPI):
    """Save a figure and close it."""
    fig.savefig(path, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"  Saved: {path}")


def make_cover(key_number, finding, path):
    """Create a 1200x675 Medium cover image with the key number big."""
    fig, ax = plt.subplots(figsize=(12, 6.75))
    ax.axis("off")
    ax.text(0.5, 0.55, key_number, transform=ax.transAxes,
            fontsize=72, fontweight="bold", ha="center", va="center",
            color=C["primary"])
    ax.text(0.5, 0.25, finding, transform=ax.transAxes,
            fontsize=18, ha="center", va="center", color=C["dark"],
            wrap=True, style="italic")
    fig.text(0.02, 0.02, SOURCE, fontsize=7, color="grey", style="italic")
    fig.patch.set_facecolor("white")
    save_chart(fig, path, dpi=100)


# -- Data loaders -----------------------------------------------------------

def load_long():
    """Load mortality_long.csv with standard filters."""
    df = pd.read_csv(CLEAN / "mortality_long.csv")
    df["is_aggregate"] = df["is_aggregate"].astype(bool)
    return df[~df["is_aggregate"]].copy()


def load_wide():
    """Load mortality_wide.csv with standard filters."""
    df = pd.read_csv(CLEAN / "mortality_wide.csv")
    df["is_aggregate"] = df["is_aggregate"].astype(bool)
    return df[~df["is_aggregate"]].copy()


def load_projections():
    """Load projections.csv."""
    return pd.read_csv(CLEAN / "projections.csv")


def load_access():
    """Load access_vs_mortality.csv (latest-year cross-section)."""
    return pd.read_csv(CLEAN / "access_vs_mortality.csv")


def load_countries():
    """Load country metadata."""
    return pd.read_csv(RAW / "countries.csv")


# -- World Bank API fetch ---------------------------------------------------

WB_URL = (
    "https://api.worldbank.org/v2/country/all/indicator/{code}"
    "?date={start}:{end}&format=json&per_page=20000"
)


def _get_json(url, retries=3):
    for attempt in range(retries):
        try:
            r = requests.get(url, timeout=60)
            r.raise_for_status()
            data = r.json()
            if isinstance(data, list) and len(data) >= 2:
                return data
            return None
        except Exception as e:
            print(f"  Attempt {attempt+1} failed: {e}")
            if attempt < retries - 1:
                time.sleep(3)
    return None


def fetch_wb_indicator(code, label=None, start=2000, end=2024, cache=True):
    """Fetch a World Bank indicator, caching to data/raw/.

    Returns a DataFrame with columns: iso3, year, {label or code}.
    """
    if label is None:
        label = code
    cache_path = RAW / f"{code}.csv"

    if cache and cache_path.exists():
        print(f"  Using cached {code}")
        df = pd.read_csv(cache_path)
        # Normalise column names
        if label in df.columns:
            out = df[["iso3", "year"]].copy() if "year" in df.columns else None
            if out is not None:
                out[label] = df[label]
                return out
        if "value" in df.columns:
            out = df[["iso3", "year"]].copy()
            out[label] = df["value"]
            return out
        if "indicator" in df.columns:
            # all_indicators_raw.csv style -- not useful here
            pass
        # Last resort: take third column
        cols = [c for c in df.columns if c not in ("iso3", "year", "country", "indicator")]
        if cols and "iso3" in df.columns and "year" in df.columns:
            out = df[["iso3", "year"]].copy()
            out[label] = df[cols[0]]
            return out
        # If the cache doesn't have iso3/year columns, re-fetch
        print(f"  Cache for {code} has unexpected format, re-fetching...")

    print(f"  Fetching {code} from World Bank API...")
    RAW.mkdir(parents=True, exist_ok=True)
    url = WB_URL.format(code=code, start=start, end=end)
    data = _get_json(url)
    if data is None:
        print(f"  WARNING: Could not fetch {code}")
        return pd.DataFrame()

    with open(RAW / f"{code}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    rows = []
    for rec in data[1]:
        iso = rec.get("countryiso3code", "")
        if not iso:
            continue
        rows.append({
            "iso3": iso.strip(),
            "year": int(rec["date"]),
            label: rec["value"],
        })
    df = pd.DataFrame(rows)
    df.to_csv(cache_path, index=False)
    print(f"  Got {len(df)} records, {df[label].notna().sum()} non-null")
    return df
