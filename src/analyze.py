"""
analyze.py – Core analysis for SDG 3.2.1 under-5 mortality.
"""
import json, pathlib, math
import pandas as pd
import numpy as np
from scipy import stats as sp_stats
import statsmodels.api as sm

BASE = pathlib.Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"
OUT = BASE / "outputs"

SDG_TARGET = 25  # per 1,000 live births by 2030


def _pct_change(old, new):
    if old == 0 or pd.isna(old) or pd.isna(new):
        return np.nan
    return (new - old) / old * 100


def main():
    long = pd.read_csv(CLEAN / "mortality_long.csv")
    wide = pd.read_csv(CLEAN / "mortality_wide.csv")
    R = {}

    countries_wide = wide[wide["is_aggregate"] == False].copy()
    countries_long = long[long["is_aggregate"] == False].copy()

    # ── 1. World trend (WLD aggregate) ──
    wld = long[(long["iso3"] == "WLD") & (long["indicator"] == "u5mr_total")].sort_values("year")
    R["world_trend"] = wld[["year", "value"]].rename(columns={"value": "u5mr"}).to_dict("records")
    if len(wld) >= 2:
        first, last = wld.iloc[0], wld.iloc[-1]
        pct = _pct_change(first["value"], last["value"])
        R["world_pct_decline"] = round(pct, 1)
        print(f"1. WORLD: {first['value']:.1f} ({int(first['year'])}) -> {last['value']:.1f} ({int(last['year'])})  "
              f"= {pct:+.1f}%")

    # ── 2. Regional trends ──
    WB_REGIONS = {
        "EAS": "East Asia & Pacific",
        "ECS": "Europe & Central Asia",
        "LCN": "Latin America & Caribbean",
        "MEA": "Middle East & North Africa",
        "NAC": "North America",
        "SAS": "South Asia",
        "SSF": "Sub-Saharan Africa",
    }
    reg_rows = []
    for iso3, name in WB_REGIONS.items():
        sub = long[(long["iso3"] == iso3) & (long["indicator"] == "u5mr_total")].sort_values("year")
        if sub.empty:
            # Try computing from country data
            continue
        earliest = sub.iloc[0]
        latest = sub.iloc[-1]
        pct = _pct_change(earliest["value"], latest["value"])
        reg_rows.append({
            "region": name, "iso3": iso3,
            "u5mr_2000": round(earliest["value"], 1) if earliest["year"] == 2000 else None,
            "u5mr_latest": round(latest["value"], 1),
            "latest_year": int(latest["year"]),
            "pct_change": round(pct, 1) if not np.isnan(pct) else None,
            "trend": sub[["year", "value"]].rename(columns={"value": "u5mr"}).to_dict("records"),
        })
    # Fill missing regions from country-level data
    found_regions = {r["iso3"] for r in reg_rows}
    for iso3, name in WB_REGIONS.items():
        if iso3 not in found_regions:
            sub = countries_long[(countries_long["region"] == name) &
                                 (countries_long["indicator"] == "u5mr_total")]
            if sub.empty:
                continue
            trend = sub.groupby("year")["value"].mean().reset_index().sort_values("year")
            trend["value"] = trend["value"].round(1)
            earliest = trend.iloc[0]
            latest = trend.iloc[-1]
            pct = _pct_change(earliest["value"], latest["value"])
            reg_rows.append({
                "region": name, "iso3": iso3,
                "u5mr_2000": round(earliest["value"], 1) if earliest["year"] == 2000 else None,
                "u5mr_latest": round(latest["value"], 1),
                "latest_year": int(latest["year"]),
                "pct_change": round(pct, 1) if not np.isnan(pct) else None,
                "trend": trend.rename(columns={"value": "u5mr"}).to_dict("records"),
            })
    R["regions"] = reg_rows
    print(f"\n2. REGIONS ({len(reg_rows)}):")
    for r in sorted(reg_rows, key=lambda x: x["u5mr_latest"] or 0, reverse=True):
        print(f"   {r['region']:40s} {r.get('u5mr_2000','?'):>6} -> {r['u5mr_latest']:>6}  ({r['pct_change']:+.0f}%)")

    # ── 3. 2030 projection per country ──
    projections = []
    for iso3, grp in countries_wide.groupby("iso3"):
        grp = grp.sort_values("year")
        if "u5mr_total" not in grp.columns:
            continue
        sub = grp.dropna(subset=["u5mr_total"])
        if sub.empty:
            continue
        latest_row = sub.iloc[-1]
        latest_val = latest_row["u5mr_total"]
        latest_yr = int(latest_row["year"])

        # Annual rate of reduction (ARR) from 2015 to latest
        r2015 = sub[sub["year"] == 2015]
        if r2015.empty:
            r2015 = sub[sub["year"] >= 2013].head(1)  # closest available
        if r2015.empty or r2015.iloc[0]["u5mr_total"] <= 0:
            continue
        v2015 = r2015.iloc[0]["u5mr_total"]
        y2015 = int(r2015.iloc[0]["year"])
        n_years = latest_yr - y2015
        if n_years <= 0:
            continue

        arr = 1 - (latest_val / v2015) ** (1 / n_years) if v2015 > 0 and latest_val > 0 else 0
        years_to_2030 = 2030 - latest_yr
        projected_2030 = latest_val * ((1 - arr) ** years_to_2030) if arr < 1 else 0

        if latest_val <= SDG_TARGET:
            status = "Achieved"
        elif projected_2030 <= SDG_TARGET:
            status = "On track"
        else:
            status = "Off track"

        deaths = latest_row.get("u5_deaths", np.nan)

        projections.append({
            "country": latest_row["country"], "iso3": iso3,
            "region": latest_row.get("region", ""),
            "income_level": latest_row.get("income_level", ""),
            "u5mr_2015": round(v2015, 1), "u5mr_latest": round(latest_val, 1),
            "latest_year": latest_yr,
            "arr_pct": round(arr * 100, 2),
            "projected_2030": round(projected_2030, 1),
            "u5_deaths": deaths if pd.notna(deaths) else None,
            "status": status,
        })

    proj_df = pd.DataFrame(projections)
    proj_df.to_csv(CLEAN / "projections.csv", index=False)
    R["projections"] = projections

    status_counts = proj_df["status"].value_counts().to_dict()
    R["status_counts"] = status_counts
    print(f"\n3. 2030 PROJECTION STATUS:")
    for s in ["Achieved", "On track", "Off track"]:
        n = status_counts.get(s, 0)
        deaths_in_group = proj_df[proj_df["status"] == s]["u5_deaths"].sum()
        print(f"   {s:12s}: {n:3d} countries, {deaths_in_group/1e6:.2f}M deaths")

    # Deaths share in off-track
    total_deaths = proj_df["u5_deaths"].sum()
    off_track_deaths = proj_df[proj_df["status"] == "Off track"]["u5_deaths"].sum()
    R["off_track_death_share"] = round(off_track_deaths / total_deaths * 100, 1) if total_deaths > 0 else 0
    print(f"   Off-track countries hold {R['off_track_death_share']:.1f}% of under-5 deaths")

    # ── 4. Deaths share by region 2000 vs latest ──
    death_data = countries_long[countries_long["indicator"] == "u5_deaths"].copy()
    if not death_data.empty:
        region_deaths = []
        for yr_label in ["2000", "latest"]:
            if yr_label == "2000":
                sub = death_data[death_data["year"] == 2000]
            else:
                idx = death_data.groupby("iso3")["year"].idxmax()
                sub = death_data.loc[idx]
            by_reg = sub.groupby("region")["value"].sum().reset_index()
            by_reg["share"] = (by_reg["value"] / by_reg["value"].sum() * 100).round(1)
            by_reg["period"] = yr_label
            region_deaths.append(by_reg)
        region_deaths_df = pd.concat(region_deaths, ignore_index=True)
        R["deaths_by_region"] = region_deaths_df.to_dict("records")
        print(f"\n4. DEATHS SHARE BY REGION:")
        for _, r in region_deaths_df.iterrows():
            print(f"   {r['period']:7s} {r['region']:45s} {r['share']:5.1f}%")

    # ── 5. Access vs outcome ──
    # Latest available UHC index (WHO GHO), physicians, health spending, GDP per country
    has_uhc = "uhc_index" in countries_wide.columns
    has_phys = "physicians" in countries_wide.columns
    has_hspend = "health_spend_pc" in countries_wide.columns
    has_gdp = "gdp_pc" in countries_wide.columns
    access_rows = []
    for iso3, grp in countries_wide.groupby("iso3"):
        sub = grp.dropna(subset=["u5mr_total"])
        if sub.empty:
            continue
        latest = sub.sort_values("year").iloc[-1]
        # UHC is year-agnostic (same value on every row for a country), just take latest row's value
        uhc_val = latest.get("uhc_index") if has_uhc else None
        phys = grp.dropna(subset=["physicians"]).sort_values("year") if has_phys else pd.DataFrame()
        hspend = grp.dropna(subset=["health_spend_pc"]).sort_values("year") if has_hspend else pd.DataFrame()
        gdp = grp.dropna(subset=["gdp_pc"]).sort_values("year") if has_gdp else pd.DataFrame()
        deaths_col = grp.dropna(subset=["u5_deaths"]).sort_values("year")
        access_rows.append({
            "country": latest["country"], "iso3": iso3,
            "region": latest.get("region", ""),
            "u5mr": latest["u5mr_total"],
            "uhc_index": uhc_val if pd.notna(uhc_val) else None,
            "health_spend_pc": hspend.iloc[-1]["health_spend_pc"] if not hspend.empty else None,
            "gdp_pc": gdp.iloc[-1]["gdp_pc"] if not gdp.empty else None,
            "physicians": phys.iloc[-1]["physicians"] if not phys.empty else None,
            "u5_deaths": deaths_col.iloc[-1]["u5_deaths"] if not deaths_col.empty else None,
        })
    access_df = pd.DataFrame(access_rows)
    access_df.to_csv(CLEAN / "access_vs_mortality.csv", index=False)

    # Primary analysis: UHC index vs U5MR
    R["access_variable"] = "uhc_index"
    R["access_label"] = "UHC Service Coverage Index"
    uhc_valid = access_df.dropna(subset=["uhc_index", "u5mr"])
    R["access_data"] = uhc_valid.to_dict("records")

    if len(uhc_valid) > 10:
        # Bivariate: UHC vs log(U5MR)
        corr_uhc, pval_uhc = sp_stats.pearsonr(uhc_valid["uhc_index"], np.log(uhc_valid["u5mr"]))
        R["uhc_u5mr_corr"] = round(corr_uhc, 3)
        R["uhc_u5mr_pval"] = round(pval_uhc, 6)
        print(f"\n5a. UHC vs log(U5MR): r = {corr_uhc:.3f}, p = {pval_uhc:.2e}  (n={len(uhc_valid)})")

        # Partial correlation: UHC vs log(U5MR) controlling for log(GDP pc)
        trio = access_df.dropna(subset=["uhc_index", "u5mr", "gdp_pc"])
        trio = trio[trio["gdp_pc"] > 0].copy()
        if len(trio) > 20:
            y = np.log(trio["u5mr"].values)
            x_uhc = trio["uhc_index"].values
            x_gdp = np.log(trio["gdp_pc"].values)

            # Partial correlation: residualise both on log(GDP)
            gdp_with_const = sm.add_constant(x_gdp)
            resid_y = sm.OLS(y, gdp_with_const).fit().resid
            resid_uhc = sm.OLS(x_uhc, gdp_with_const).fit().resid
            partial_r, partial_p = sp_stats.pearsonr(resid_uhc, resid_y)
            R["uhc_partial_corr"] = round(partial_r, 3)
            R["uhc_partial_pval"] = f"{partial_p:.2e}"
            R["uhc_partial_n"] = len(trio)
            print(f"5b. Partial r (UHC | log GDP): {partial_r:.3f}, p = {partial_p:.2e}  (n={len(trio)})")

            # OLS: log(U5MR) ~ UHC + log(GDP pc)
            X = sm.add_constant(pd.DataFrame({"uhc_index": x_uhc, "log_gdp_pc": x_gdp}))
            ols = sm.OLS(y, X).fit()
            R["regression"] = {
                "r_squared": round(ols.rsquared, 3),
                "adj_r_squared": round(ols.rsquared_adj, 3),
                "n": len(trio),
                "uhc_coef": round(float(ols.params["uhc_index"]), 5),
                "uhc_pval": f"{float(ols.pvalues['uhc_index']):.2e}",
                "gdp_coef": round(float(ols.params["log_gdp_pc"]), 4),
                "gdp_pval": f"{float(ols.pvalues['log_gdp_pc']):.2e}",
            }
            print(f"5c. OLS log(U5MR) ~ UHC + log(GDP pc):  R2={ols.rsquared:.3f}")
            print(f"    UHC coef={ols.params['uhc_index']:.5f} (p={ols.pvalues['uhc_index']:.2e})")
            print(f"    logGDP coef={ols.params['log_gdp_pc']:.4f} (p={ols.pvalues['log_gdp_pc']:.2e})")

            # Plain-language verdict
            if partial_p < 0.05 and abs(partial_r) > 0.15:
                R["access_verdict"] = "Yes -- UHC coverage remains a statistically significant predictor of child mortality even after controlling for national income."
            else:
                R["access_verdict"] = "Weak -- once national income is accounted for, the independent association between UHC coverage and child mortality is not statistically robust."
            print(f"    Verdict: {R['access_verdict']}")
    else:
        print(f"\n5. UHC data: insufficient ({len(uhc_valid)} countries)")

    # Secondary: health spending vs U5MR
    hspend_valid = access_df.dropna(subset=["health_spend_pc", "u5mr"])
    hspend_valid = hspend_valid[hspend_valid["health_spend_pc"] > 0]
    if len(hspend_valid) > 10:
        corr_hs, pval_hs = sp_stats.pearsonr(np.log(hspend_valid["health_spend_pc"]),
                                               np.log(hspend_valid["u5mr"]))
        R["hspend_u5mr_corr"] = round(corr_hs, 3)
        R["hspend_u5mr_pval"] = round(pval_hs, 6)
        print(f"5d. log(HealthSpend) vs log(U5MR): r = {corr_hs:.3f} (secondary)")

    # ── 6. Biggest improvers (% decline) ──
    if not proj_df.empty:
        proj_df["pct_decline"] = proj_df.apply(
            lambda r: _pct_change(r["u5mr_2015"], r["u5mr_latest"]), axis=1)
        improvers = proj_df.dropna(subset=["pct_decline"]).nsmallest(10, "pct_decline")
        R["improvers"] = improvers[["country", "iso3", "u5mr_2015", "u5mr_latest",
                                     "pct_decline"]].to_dict("records")
        print(f"\n6. TOP IMPROVERS (% decline since ~2015):")
        for _, r in improvers.iterrows():
            print(f"   {r['country']:30s}  {r['u5mr_2015']:.1f} -> {r['u5mr_latest']:.1f}  ({r['pct_decline']:+.1f}%)")

        # Furthest from target
        off = proj_df[proj_df["status"] == "Off track"].nlargest(15, "u5mr_latest")
        R["furthest"] = off[["country", "iso3", "u5mr_2015", "u5mr_latest",
                              "projected_2030", "latest_year"]].to_dict("records")
        print(f"\n   FURTHEST FROM TARGET (top 15):")
        for _, r in off.iterrows():
            print(f"   {r['country']:30s}  latest={r['u5mr_latest']:.1f}  proj2030={r['projected_2030']:.1f}")

    # ── 7. Sex gap ──
    wld_f = long[(long["iso3"] == "WLD") & (long["indicator"] == "u5mr_female")].sort_values("year")
    wld_m = long[(long["iso3"] == "WLD") & (long["indicator"] == "u5mr_male")].sort_values("year")
    if not wld_f.empty and not wld_m.empty:
        sex_gap = wld_f[["year", "value"]].rename(columns={"value": "female"}).merge(
            wld_m[["year", "value"]].rename(columns={"value": "male"}), on="year")
        sex_gap["gap"] = (sex_gap["male"] - sex_gap["female"]).round(1)
        R["sex_gap"] = sex_gap.to_dict("records")
        g = sex_gap.iloc[-1]
        print(f"\n7. SEX GAP (latest): Male {g['male']:.1f} vs Female {g['female']:.1f} "
              f"(gap = {g['gap']:.1f} per 1,000)")

    # Save
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "analysis_results.json", "w", encoding="utf-8") as f:
        json.dump(R, f, indent=2, default=str)
    print(f"\n=== analyze.py complete ===")


if __name__ == "__main__":
    main()
