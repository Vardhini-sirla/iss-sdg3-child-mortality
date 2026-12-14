"""
charts.py – Story-driven charts for SDG 3.2.1 under-5 mortality.
200 dpi, finding-first titles, direct labels, consistent palette.
"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import matplotlib.patches as mpatches
import pandas as pd
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"
OUT = BASE / "outputs"
CHARTS = OUT / "charts"

SOURCE = "Source: World Bank WDI / UN IGME, SDG 3.2.1"
TARGET = 25

# Palette
BG = "#fafafa"
GREY = "#bdc3c7"
DARK = "#2c3e50"
ACCENT = "#e74c3c"       # red accent for mortality
ACCENT2 = "#2980b9"      # blue for positive / access
GREEN = "#27ae60"
ORANGE = "#e67e22"
REGION_COLORS = {
    "Sub-Saharan Africa": "#e74c3c",
    "South Asia": "#e67e22",
    "Middle East & North Africa": "#f1c40f",
    "East Asia & Pacific": "#2980b9",
    "Latin America & Caribbean": "#27ae60",
    "Europe & Central Asia": "#8e44ad",
    "North America": "#1abc9c",
}


def _ax_style(ax, title, subtitle=None):
    ax.set_title(title, fontsize=12, fontweight="bold", color=DARK, loc="left", pad=10)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9, color="#7f8c8d",
                va="bottom")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_facecolor("white")
    ax.figure.patch.set_facecolor(BG)


def _src(fig):
    fig.text(0.02, 0.005, SOURCE, fontsize=6.5, color="#95a5a6", style="italic")


# ── 01 Hook: World U5MR trend + 2030 target ──
def chart_01(R):
    data = pd.DataFrame(R["world_trend"])
    pct = abs(R.get("world_pct_decline", 0))
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(data["year"], data["u5mr"], color=GREY, linewidth=2.5, zorder=2)
    ax.plot(data["year"], data["u5mr"], "o", color=ACCENT, markersize=4, zorder=3)
    # 2030 target line
    ax.axhline(TARGET, color=GREEN, linewidth=1.5, linestyle="--", zorder=1)
    ax.text(2024.3, TARGET + 0.5, "SDG target: 25", fontsize=8, color=GREEN, va="bottom")
    # Projection to 2030
    if len(data) >= 2:
        last = data.iloc[-1]
        r2015 = data[data["year"] == 2015]
        if not r2015.empty:
            v15 = r2015.iloc[0]["u5mr"]
            v_now = last["u5mr"]
            n = last["year"] - 2015
            arr = 1 - (v_now / v15) ** (1 / n) if n > 0 and v15 > 0 else 0
            proj_years = list(range(int(last["year"]), 2031))
            proj_vals = [v_now * ((1 - arr) ** (y - last["year"])) for y in proj_years]
            ax.plot(proj_years, proj_vals, "--", color=ACCENT, linewidth=1.5, alpha=0.6)
            ax.annotate(f'Projected {proj_vals[-1]:.0f}', xy=(2030, proj_vals[-1]),
                        fontsize=8, color=ACCENT, fontweight="bold",
                        xytext=(2030, proj_vals[-1] + 3), ha="center")
    # Labels
    for yr in [2000, 2010, 2015, 2020]:
        row = data[data["year"] == yr]
        if not row.empty:
            ax.annotate(f'{row.iloc[0]["u5mr"]:.0f}', (yr, row.iloc[0]["u5mr"]),
                        textcoords="offset points", xytext=(0, 10), ha="center",
                        fontsize=8, color=DARK, fontweight="bold")
    last_row = data.iloc[-1]
    ax.annotate(f'{last_row["u5mr"]:.0f}', (last_row["year"], last_row["u5mr"]),
                textcoords="offset points", xytext=(0, 10), ha="center",
                fontsize=9, color=ACCENT, fontweight="bold")
    ax.set_ylabel("Deaths per 1,000 live births", fontsize=9)
    ax.set_xlabel("")
    ax.set_xlim(1999, 2031)
    _ax_style(ax, f"Under-5 mortality fell {pct:.0f}% since 2000 -- but the 2030 target is still out of reach")
    _src(fig)
    fig.tight_layout(rect=[0, 0.02, 1, 1])
    fig.savefig(CHARTS / "01_hook_world_trend.png", dpi=200)
    plt.close(fig)
    print("  01_hook_world_trend.png")


# ── 02 Regions small multiples ──
def chart_02(R):
    regions = R["regions"]
    n = len(regions)
    cols = 4
    rows_n = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows_n, cols, figsize=(14, 3.5 * rows_n), sharex=True)
    axes = axes.flatten()
    regions_sorted = sorted(regions, key=lambda x: x.get("u5mr_latest") or 0, reverse=True)
    for i, reg in enumerate(regions_sorted):
        ax = axes[i]
        trend = pd.DataFrame(reg["trend"])
        color = REGION_COLORS.get(reg["region"], GREY)
        ax.plot(trend["year"], trend["u5mr"], color=color, linewidth=2)
        ax.axhline(TARGET, color=GREEN, linewidth=1, linestyle="--", alpha=0.5)
        ax.set_title(reg["region"], fontsize=9, fontweight="bold", color=DARK)
        # Latest value label
        last = trend.iloc[-1]
        ax.annotate(f'{last["u5mr"]:.0f}', (last["year"], last["u5mr"]),
                    fontsize=8, fontweight="bold", color=color,
                    textcoords="offset points", xytext=(5, 0))
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.tick_params(labelsize=7)
    # Hide unused
    for j in range(i + 1, len(axes)):
        axes[j].set_visible(False)
    fig.suptitle("Every region improved -- but Sub-Saharan Africa remains far above the target",
                 fontsize=12, fontweight="bold", color=DARK, x=0.02, ha="left", y=0.98)
    fig.patch.set_facecolor(BG)
    _src(fig)
    fig.tight_layout(rect=[0, 0.02, 1, 0.95])
    fig.savefig(CHARTS / "02_regions_small_multiples.png", dpi=200)
    plt.close(fig)
    print("  02_regions_small_multiples.png")


# ── 03 Deaths share by region 2000 vs latest ──
def chart_03(R):
    data = pd.DataFrame(R.get("deaths_by_region", []))
    if data.empty:
        print("  03 skipped (no deaths data)")
        return
    fig, ax = plt.subplots(figsize=(10, 4))
    for period_i, period in enumerate(["2000", "latest"]):
        sub = data[data["period"] == period].sort_values("share", ascending=False)
        left = 0
        for _, row in sub.iterrows():
            color = REGION_COLORS.get(row["region"], GREY)
            ax.barh(period_i, row["share"], left=left, color=color, edgecolor="white", linewidth=0.5)
            if row["share"] > 4:
                ax.text(left + row["share"] / 2, period_i, f'{row["share"]:.0f}%',
                        ha="center", va="center", fontsize=8, color="white", fontweight="bold")
            left += row["share"]
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["2000", "Latest"], fontsize=10, fontweight="bold")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of global under-5 deaths (%)")
    # Legend
    patches = [mpatches.Patch(color=REGION_COLORS.get(r, GREY), label=r)
               for r in data["region"].unique() if r in REGION_COLORS]
    ax.legend(handles=patches, fontsize=7, ncol=4, loc="upper center",
              bbox_to_anchor=(0.5, -0.15))
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    _ax_style(ax, "Sub-Saharan Africa's share of child deaths has grown -- even as total deaths fell")
    _src(fig)
    fig.tight_layout(rect=[0, 0.03, 1, 1])
    fig.savefig(CHARTS / "03_deaths_share_by_region.png", dpi=200)
    plt.close(fig)
    print("  03_deaths_share_by_region.png")


# ── 04 On track status ──
def chart_04(R):
    proj = pd.DataFrame(R["projections"])
    if proj.empty:
        print("  04 skipped")
        return
    counts = proj["status"].value_counts()
    off_pct = R.get("off_track_death_share", 0)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5), gridspec_kw={"width_ratios": [1.3, 1]})
    # Left: bar chart of counts
    order = ["Achieved", "On track", "Off track"]
    colors_map = {"Achieved": GREEN, "On track": ACCENT2, "Off track": ACCENT}
    vals = [counts.get(s, 0) for s in order]
    bars = ax1.barh(order, vals, color=[colors_map[s] for s in order])
    for bar, v in zip(bars, vals):
        ax1.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                 str(v), va="center", fontsize=11, fontweight="bold", color=DARK)
    ax1.set_xlabel("Number of countries")
    ax1.invert_yaxis()
    _ax_style(ax1, "SDG 3.2.1 progress status by country")
    # Right: deaths pie
    death_on = proj[proj["status"] != "Off track"]["u5_deaths"].sum()
    death_off = proj[proj["status"] == "Off track"]["u5_deaths"].sum()
    ax2.pie([death_off, death_on], labels=[f"Off track\n{off_pct:.0f}%", f"Others\n{100-off_pct:.0f}%"],
            colors=[ACCENT, GREY], startangle=90, textprops={"fontsize": 10, "fontweight": "bold"})
    ax2.set_title(f"{off_pct:.0f}% of under-5 deaths are in\noff-track countries", fontsize=10,
                  fontweight="bold", color=DARK)
    fig.patch.set_facecolor(BG)
    _src(fig)
    fig.tight_layout(rect=[0, 0.02, 1, 1])
    fig.savefig(CHARTS / "04_on_track_status.png", dpi=200)
    plt.close(fig)
    print("  04_on_track_status.png")


# ── 05 Access vs mortality scatter (UHC index) ──
def chart_05(R):
    data = pd.DataFrame(R.get("access_data", []))
    if data.empty or len(data) < 10:
        print("  05 skipped (insufficient data)")
        return
    data = data.dropna(subset=["uhc_index", "u5mr"])
    if len(data) < 10:
        print("  05 skipped (insufficient UHC data after dropna)")
        return
    fig, ax = plt.subplots(figsize=(10, 6))
    # Bubble size = deaths (capped for visibility)
    deaths = data["u5_deaths"].fillna(1000).clip(1000, None)
    sizes = (deaths / deaths.max() * 600).clip(10, 600)
    for region, color in REGION_COLORS.items():
        mask = data["region"] == region
        if mask.any():
            ax.scatter(data.loc[mask, "uhc_index"], data.loc[mask, "u5mr"],
                       s=sizes[mask], color=color, alpha=0.6, edgecolors="white",
                       linewidth=0.5, label=region, zorder=3)
    # Trend line (exponential fit: log(U5MR) ~ UHC)
    x = data["uhc_index"].values
    y_log = np.log(data["u5mr"].values)
    slope, intercept = np.polyfit(x, y_log, 1)
    x_line = np.linspace(x.min(), x.max(), 100)
    ax.plot(x_line, np.exp(slope * x_line + intercept), "--", color=DARK, linewidth=1.5, alpha=0.5)
    # Label key countries
    label_countries = ["Nigeria", "India", "China", "Ethiopia", "Pakistan",
                       "Somalia", "Chad", "Japan", "Norway", "United States"]
    for _, row in data.iterrows():
        if row["country"] in label_countries:
            ax.annotate(row["country"], (row["uhc_index"], row["u5mr"]),
                        fontsize=7, color=DARK, fontweight="bold",
                        textcoords="offset points", xytext=(6, 4))
    ax.set_yscale("log")
    ax.set_xlabel("UHC Service Coverage Index", fontsize=10)
    ax.set_ylabel("Under-5 mortality (per 1,000, log scale)", fontsize=10)
    ax.axhline(TARGET, color=GREEN, linewidth=1, linestyle="--", alpha=0.4)
    ax.text(30, TARGET * 0.85, "SDG target: 25", fontsize=7, color=GREEN)
    corr = R.get("uhc_u5mr_corr", 0)
    partial = R.get("uhc_partial_corr")
    subtitle = f"r = {corr:.2f}"
    if partial is not None:
        subtitle += f"  |  partial r (controlling for income) = {partial:.2f}"
    ax.legend(fontsize=7, loc="upper right", framealpha=0.9)
    _ax_style(ax, f"Better health coverage = fewer child deaths", subtitle=subtitle)
    _src(fig)
    fig.tight_layout(rect=[0, 0.02, 1, 1])
    fig.savefig(CHARTS / "05_access_vs_mortality.png", dpi=200)
    plt.close(fig)
    print("  05_access_vs_mortality.png")


# ── 06 Furthest from target (dumbbell) ──
def chart_06(R):
    data = pd.DataFrame(R.get("furthest", []))
    if data.empty:
        print("  06 skipped")
        return
    data = data.sort_values("u5mr_latest", ascending=True).tail(15)
    fig, ax = plt.subplots(figsize=(10, 6))
    y = range(len(data))
    for i, (_, r) in enumerate(data.iterrows()):
        ax.plot([r["u5mr_2015"], r["u5mr_latest"]], [i, i], color=GREY, linewidth=2, zorder=1)
        ax.scatter(r["u5mr_2015"], i, color=GREY, s=50, zorder=2)
        ax.scatter(r["u5mr_latest"], i, color=ACCENT, s=60, zorder=3)
        ax.text(r["u5mr_latest"] + 1.5, i, f'{r["u5mr_latest"]:.0f}', va="center",
                fontsize=8, color=ACCENT, fontweight="bold")
    ax.axvline(TARGET, color=GREEN, linewidth=1.5, linestyle="--")
    ax.text(TARGET + 0.5, len(data) - 0.5, "Target: 25", fontsize=8, color=GREEN)
    ax.set_yticks(list(y))
    ax.set_yticklabels([r["country"] for _, r in data.iterrows()], fontsize=8)
    ax.set_xlabel("Under-5 mortality per 1,000 live births")
    # Legend
    ax.scatter([], [], color=GREY, s=50, label="~2015")
    ax.scatter([], [], color=ACCENT, s=60, label="Latest")
    ax.legend(fontsize=8, loc="lower right")
    _ax_style(ax, "15 countries furthest from the SDG target -- most are in Sub-Saharan Africa")
    _src(fig)
    fig.tight_layout(rect=[0, 0.02, 1, 1])
    fig.savefig(CHARTS / "06_furthest_from_target.png", dpi=200)
    plt.close(fig)
    print("  06_furthest_from_target.png")


# ── 07 Top improvers ──
def chart_07(R):
    data = pd.DataFrame(R.get("improvers", []))
    if data.empty:
        print("  07 skipped")
        return
    data = data.sort_values("pct_decline", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.barh(data["country"], data["pct_decline"].abs(), color=ACCENT2)
    for bar, (_, r) in zip(bars, data.iterrows()):
        ax.text(bar.get_width() + 0.5, bar.get_y() + bar.get_height() / 2,
                f'{abs(r["pct_decline"]):.0f}%  ({r["u5mr_2015"]:.0f} -> {r["u5mr_latest"]:.0f})',
                va="center", fontsize=8, color=DARK)
    ax.set_xlabel("% decline in under-5 mortality")
    ax.invert_yaxis()
    _ax_style(ax, "These 10 countries cut child mortality the fastest since 2015")
    _src(fig)
    fig.tight_layout(rect=[0, 0.02, 1, 1])
    fig.savefig(CHARTS / "07_improvers.png", dpi=200)
    plt.close(fig)
    print("  07_improvers.png")


def main():
    CHARTS.mkdir(parents=True, exist_ok=True)
    with open(OUT / "analysis_results.json", encoding="utf-8") as f:
        R = json.load(f)
    print("Generating charts...")
    chart_01(R)
    chart_02(R)
    chart_03(R)
    chart_04(R)
    chart_05(R)
    chart_06(R)
    chart_07(R)
    print("\n=== charts.py complete ===")


if __name__ == "__main__":
    main()
