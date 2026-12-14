"""
audience_qa.py – Answer three audience questions, generate chart 08,
and append an "Audience questions" section to summary.md.

Fetches additional indicators from the World Bank API as needed:
  SH.DYN.NMRT    neonatal mortality rate
  SH.STA.BRTC.ZS births attended by skilled staff
  SH.IMM.IDPT    DTP3 immunisation coverage
  SH.IMM.MEAS    measles immunisation coverage
"""
import json, pathlib, time, textwrap
import pandas as pd
import numpy as np
import requests

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"
OUT = BASE / "outputs"
CHARTS = OUT / "charts"

SOURCE = "Source: World Bank WDI / UN IGME, SDG 3.2.1"
BG = "#fafafa"
GREY = "#bdc3c7"
DARK = "#2c3e50"
ACCENT = "#e74c3c"
GREEN = "#27ae60"

WB_URL = (
    "https://api.worldbank.org/v2/country/all/indicator/{code}"
    "?date=2000:2024&format=json&per_page=20000"
)

# ── helpers ──────────────────────────────────────────────────

def _wb_fetch(code, label):
    """Download one WB indicator, return DataFrame(iso3, year, value)."""
    print(f"  Fetching {code} ({label})...")
    for attempt in range(3):
        try:
            r = requests.get(WB_URL.format(code=code), timeout=90)
            r.raise_for_status()
            d = r.json()
            if isinstance(d, list) and len(d) >= 2:
                rows = []
                for rec in d[1]:
                    val = rec["value"]
                    if val is None:
                        continue
                    rows.append({
                        "iso3": (rec["countryiso3code"] or "").strip(),
                        "year": int(rec["date"]),
                        "value": float(val),
                    })
                df = pd.DataFrame(rows)
                df["indicator"] = label
                print(f"    {len(df)} non-null rows")
                return df
            print(f"    No data returned")
            return pd.DataFrame()
        except Exception as e:
            print(f"    Attempt {attempt+1} failed: {e}")
            if attempt < 2:
                time.sleep(4)
    return pd.DataFrame()


def _latest_per_country(df, val_col="value"):
    """Keep latest year per iso3."""
    return df.sort_values("year").drop_duplicates("iso3", keep="last")


# ── Q1  Neonatal share ──────────────────────────────────────

def q1_neonatal(long):
    nmr_df = _wb_fetch("SH.DYN.NMRT", "nmr")
    if nmr_df.empty:
        return "Neonatal mortality data unavailable.", {}

    # Merge NMR with U5MR (both per 1,000 live births)
    u5mr = long[long["indicator"] == "u5mr_total"][["iso3", "year", "value"]].copy()
    u5mr.rename(columns={"value": "u5mr"}, inplace=True)
    nmr_df.rename(columns={"value": "nmr"}, inplace=True)
    merged = nmr_df.merge(u5mr, on=["iso3", "year"], how="inner")
    merged["neo_share"] = (merged["nmr"] / merged["u5mr"] * 100).round(1)

    # Country metadata for region
    countries = pd.read_csv(RAW / "countries.csv")
    agg_iso = set(countries[countries["is_aggregate"] == True]["iso3"])

    # World level (WLD aggregate)
    wld = merged[merged["iso3"] == "WLD"]

    lines = []
    data = {}

    for yr_label, yr_val in [("2000", 2000), ("2024", 2024)]:
        row = wld[wld["year"] == yr_val]
        if row.empty:
            # fall back to closest year
            row = wld.iloc[(wld["year"] - yr_val).abs().argsort()[:1]]
        if not row.empty:
            r = row.iloc[0]
            lines.append(f"World {int(r['year'])}: NMR = {r['nmr']:.1f}, "
                         f"U5MR = {r['u5mr']:.1f}, neonatal share = {r['neo_share']:.0f}%")
            data[f"world_{yr_label}_nmr"] = round(r["nmr"], 1)
            data[f"world_{yr_label}_u5mr"] = round(r["u5mr"], 1)
            data[f"world_{yr_label}_neo_share"] = round(r["neo_share"], 1)

    # By region, 2000 vs latest
    # Use WB regional aggregates
    WB_REGIONS = {"EAS", "ECS", "LCN", "MEA", "NAC", "SAS", "SSF"}
    region_map = dict(zip(countries["iso3"], countries["region"]))
    region_rows = []
    for iso3 in WB_REGIONS:
        for yr_label, yr_val in [("2000", 2000), ("latest", None)]:
            sub = merged[merged["iso3"] == iso3]
            if sub.empty:
                continue
            if yr_val:
                row = sub[sub["year"] == yr_val]
            else:
                row = sub.sort_values("year").tail(1)
            if row.empty:
                continue
            r = row.iloc[0]
            region_rows.append({
                "region": region_map.get(iso3, iso3),
                "iso3": iso3,
                "period": yr_label,
                "year": int(r["year"]),
                "nmr": round(r["nmr"], 1),
                "u5mr": round(r["u5mr"], 1),
                "neo_share": round(r["neo_share"], 1),
            })
    data["regions"] = region_rows

    # Is the neonatal share rising?
    w2000 = data.get("world_2000_neo_share")
    w2024 = data.get("world_2024_neo_share")
    if w2000 and w2024:
        direction = "rising" if w2024 > w2000 else "falling" if w2024 < w2000 else "stable"
        data["trend"] = direction
        lines.append(f"Neonatal share is {direction}: {w2000:.0f}% -> {w2024:.0f}%")

    # Regional table as markdown
    reg_df = pd.DataFrame(region_rows)
    md_parts = ["\n".join(lines), ""]
    if not reg_df.empty:
        md_parts.append("| Region | 2000 neo share | Latest neo share | Latest year |")
        md_parts.append("|--------|---------------|-----------------|-------------|")
        for iso3 in sorted(WB_REGIONS):
            r2000 = reg_df[(reg_df["iso3"] == iso3) & (reg_df["period"] == "2000")]
            rlat = reg_df[(reg_df["iso3"] == iso3) & (reg_df["period"] == "latest")]
            name = region_map.get(iso3, iso3)
            v2000 = f"{r2000.iloc[0]['neo_share']:.0f}%" if not r2000.empty else "?"
            vlat = f"{rlat.iloc[0]['neo_share']:.0f}%" if not rlat.empty else "?"
            ylat = str(int(rlat.iloc[0]["year"])) if not rlat.empty else "?"
            md_parts.append(f"| {name} | {v2000} | {vlat} | {ylat} |")

    return "\n".join(md_parts), data


# ── Q2  Focus countries ──────────────────────────────────────

def q2_focus(long, proj_df, access_df):
    # Latest deaths per country
    deaths = long[(long["is_aggregate"] == False) & (long["indicator"] == "u5_deaths")].copy()
    latest_deaths = _latest_per_country(deaths)
    top10 = latest_deaths.nlargest(10, "value").copy()

    global_deaths = latest_deaths["value"].sum()
    top10["share_pct"] = (top10["value"] / global_deaths * 100).round(1)

    # Merge UHC + status
    proj_map = proj_df.set_index("iso3")[["status"]].to_dict("index") if not proj_df.empty else {}
    uhc_map = access_df.set_index("iso3")["uhc_index"].to_dict() if "uhc_index" in access_df.columns else {}
    country_map = dict(zip(long["iso3"], long["country"]))

    rows = []
    for _, r in top10.iterrows():
        iso3 = r["iso3"]
        rows.append({
            "country": country_map.get(iso3, iso3),
            "iso3": iso3,
            "deaths": int(r["value"]),
            "share_pct": r["share_pct"],
            "uhc_index": uhc_map.get(iso3),
            "status": proj_map.get(iso3, {}).get("status", "?"),
        })
    focus_df = pd.DataFrame(rows)

    # Nigeria + Niger + top 5 share
    top5_iso = set(focus_df.head(5)["iso3"])
    top5_iso.update({"NGA", "NER"})  # ensure both included
    combo_deaths = latest_deaths[latest_deaths["iso3"].isin(top5_iso)]["value"].sum()
    combo_share = round(combo_deaths / global_deaths * 100, 1)

    # Markdown table
    md_parts = []
    md_parts.append("| Rank | Country | Deaths | Share of global | UHC index | SDG status |")
    md_parts.append("|------|---------|-------:|----------------:|----------:|------------|")
    for i, r in enumerate(rows, 1):
        uhc_str = f"{r['uhc_index']:.0f}" if r["uhc_index"] and not pd.isna(r["uhc_index"]) else "?"
        md_parts.append(f"| {i} | {r['country']} | {r['deaths']:,} | {r['share_pct']}% | {uhc_str} | {r['status']} |")
    md_parts.append("")
    md_parts.append(f"**Nigeria + Niger + the top 5 account for {combo_share}% of global under-5 deaths.**")

    return "\n".join(md_parts), focus_df, combo_share


# ── Q3  Kiosk measurability ──────────────────────────────────

def q3_kiosk(focus_df):
    KIOSK_INDICATORS = {
        "SH.STA.BRTC.ZS": "Births attended by skilled staff (%)",
        "SH.IMM.IDPT":    "DTP3 immunisation (%)",
        "SH.IMM.MEAS":    "Measles immunisation (%)",
    }

    focus_iso = set(focus_df["iso3"])
    country_map = dict(zip(focus_df["iso3"], focus_df["country"]))
    indicator_data = {}

    for code, label in KIOSK_INDICATORS.items():
        df = _wb_fetch(code, label)
        if df.empty:
            indicator_data[label] = {}
            continue
        df = df[df["iso3"].isin(focus_iso)]
        latest = _latest_per_country(df)
        indicator_data[label] = dict(zip(latest["iso3"], latest["value"].round(1)))

    # Build markdown table
    ind_names = list(KIOSK_INDICATORS.values())
    header = "| Country | " + " | ".join(ind_names) + " |"
    sep = "|---------|" + "|".join(["-------:" for _ in ind_names]) + "|"
    md_parts = [
        "These World Bank indicators could serve as before/after measures for a kiosk pilot:",
        "",
        f"- **{ind_names[0]}** (SH.STA.BRTC.ZS) -- proxy for access to maternal/newborn care",
        f"- **{ind_names[1]}** (SH.IMM.IDPT) -- routine immunisation coverage",
        f"- **{ind_names[2]}** (SH.IMM.MEAS) -- vaccination reach",
        "",
        "Latest values for the top 10 countries by under-5 deaths:",
        "",
        header, sep,
    ]
    for _, r in focus_df.iterrows():
        iso3 = r["iso3"]
        vals = []
        for ind_name in ind_names:
            v = indicator_data.get(ind_name, {}).get(iso3)
            vals.append(f"{v:.0f}" if v is not None and not pd.isna(v) else "?")
        md_parts.append(f"| {r['country']} | " + " | ".join(vals) + " |")

    md_parts.append("")
    md_parts.append("A kiosk pilot would measure changes in these coverage rates in the pilot area "
                    "vs a control area over 12-24 months. A statistically significant improvement in "
                    "any of these indicators in the pilot district -- especially skilled birth attendance "
                    "and immunisation uptake -- would constitute evidence that kiosks improve access.")

    return "\n".join(md_parts), indicator_data


# ── Chart 08 ─────────────────────────────────────────────────

def chart_08(focus_df):
    CHARTS.mkdir(parents=True, exist_ok=True)
    df = focus_df.sort_values("deaths", ascending=True)

    fig, ax = plt.subplots(figsize=(10, 5.5))
    colors = []
    for s in df["status"]:
        if s == "Achieved":
            colors.append(GREEN)
        elif s == "On track":
            colors.append("#2980b9")
        else:
            colors.append(ACCENT)

    bars = ax.barh(df["country"], df["deaths"] / 1000, color=colors,
                   edgecolor="white", linewidth=0.5)
    for bar, (_, r) in zip(bars, df.iterrows()):
        label = f'  {r["deaths"]/1000:.0f}k  ({r["share_pct"]}%)  [{r["status"]}]'
        ax.text(bar.get_width() + 2, bar.get_y() + bar.get_height() / 2,
                label, va="center", fontsize=8, color=DARK)

    ax.set_xlabel("Under-5 deaths (thousands)", fontsize=9)
    ax.set_xlim(0, df["deaths"].max() / 1000 * 1.45)

    # Legend
    ax.barh([], [], color=ACCENT, label="Off track")
    ax.barh([], [], color="#2980b9", label="On track")
    ax.barh([], [], color=GREEN, label="Achieved")
    ax.legend(fontsize=8, loc="lower right", framealpha=0.9)

    ax.set_title("10 countries with the most child deaths -- most are off track for SDG 3.2.1",
                 fontsize=11, fontweight="bold", color=DARK, loc="left", pad=10)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_facecolor("white")
    fig.patch.set_facecolor(BG)
    fig.text(0.02, 0.005, SOURCE, fontsize=6.5, color="#95a5a6", style="italic")
    fig.tight_layout(rect=[0, 0.02, 1, 1])
    fig.savefig(CHARTS / "08_focus_countries.png", dpi=200)
    plt.close(fig)
    print("  08_focus_countries.png saved")


# ── Main ─────────────────────────────────────────────────────

def main():
    print("=== audience_qa.py ===\n")

    long = pd.read_csv(CLEAN / "mortality_long.csv")
    proj_df = pd.read_csv(CLEAN / "projections.csv") if (CLEAN / "projections.csv").exists() else pd.DataFrame()
    access_df = pd.read_csv(CLEAN / "access_vs_mortality.csv") if (CLEAN / "access_vs_mortality.csv").exists() else pd.DataFrame()

    # Q1
    print("Q1: Neonatal share...")
    q1_md, q1_data = q1_neonatal(long)

    # Q2
    print("\nQ2: Focus countries...")
    q2_md, focus_df, combo_share = q2_focus(long, proj_df, access_df)

    # Q3
    print("\nQ3: Kiosk indicators...")
    q3_md, q3_data = q3_kiosk(focus_df)

    # Chart 08
    print("\nChart 08...")
    chart_08(focus_df)

    # Build the new section
    section = textwrap.dedent(f"""\

---

## Audience questions

### Q1. Newborns vs preventable disease: is the neonatal share rising?

{q1_md}

The neonatal share of under-5 deaths is **{q1_data.get('trend', 'unknown')}** globally. As post-neonatal causes (pneumonia, diarrhoea, malaria) have been tackled more effectively, the first 28 days of life now account for a larger fraction of child deaths. This shifts the policy priority toward skilled birth attendance, neonatal intensive care, and early postnatal visits.

### Q2. Focus countries: where are the most child deaths?

{q2_md}

### Q3. What would prove a kiosk improves access?

{q3_md}
""")

    # Append to summary.md (before the final italic line)
    summary_path = OUT / "summary.md"
    existing = summary_path.read_text(encoding="utf-8")

    # Insert before the final "---" + signature line
    marker = "\n---\n\n*ISS Internship Cycle 2"
    if marker in existing:
        parts = existing.split(marker, 1)
        new_md = parts[0] + section + "\n---\n\n*ISS Internship Cycle 2" + parts[1]
    else:
        new_md = existing.rstrip() + "\n" + section

    summary_path.write_text(new_md, encoding="utf-8")
    print(f"\nSummary updated: {summary_path}")
    print("\n=== audience_qa.py complete ===")


if __name__ == "__main__":
    main()
