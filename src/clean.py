"""
clean.py – Build tidy tables from raw World Bank data.

Outputs:
  mortality_long.csv  (country, iso3, region, income, year, indicator, value)
  mortality_wide.csv  (one row per country-year, columns per indicator)
  coverage.csv
"""
import pathlib
import pandas as pd
import numpy as np

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"
CLEAN = BASE / "data" / "clean"


def main():
    CLEAN.mkdir(parents=True, exist_ok=True)

    raw = pd.read_csv(RAW / "all_indicators_raw.csv")
    countries = pd.read_csv(RAW / "countries.csv")

    # Strip whitespace everywhere
    for col in raw.select_dtypes(include="object").columns:
        raw[col] = raw[col].str.strip()
    for col in countries.select_dtypes(include="object").columns:
        countries[col] = countries[col].str.strip()

    # Normalise country names (World Bank returns local-language names for some)
    NAME_FIXES = {"Naoero": "Nauru"}
    raw["country"] = raw["country"].replace(NAME_FIXES)
    countries["country"] = countries["country"].replace(NAME_FIXES)

    # Drop null values, keep 2000-2024
    raw = raw.dropna(subset=["value"])
    raw["year"] = raw["year"].astype(int)
    raw = raw[(raw["year"] >= 2000) & (raw["year"] <= 2024)].copy()

    # Merge metadata
    meta = countries[["iso3", "region", "income_level", "is_aggregate"]].copy()
    df = raw.merge(meta, on="iso3", how="left")

    # Fill missing metadata for known aggregates
    df.loc[df["region"].isna() & df["iso3"].isin(["WLD", ""]), "is_aggregate"] = True
    df["is_aggregate"] = df["is_aggregate"].fillna(False).astype(bool)

    # Long table
    long_cols = ["country", "iso3", "region", "income_level", "is_aggregate",
                 "year", "indicator", "value"]
    df_long = df[long_cols].sort_values(["country", "year", "indicator"]).reset_index(drop=True)
    df_long.to_csv(CLEAN / "mortality_long.csv", index=False)
    print(f"Long table: {len(df_long)} rows, {df_long['iso3'].nunique()} entities")

    # Wide table (pivot indicators)
    df_wide = df_long.pivot_table(
        index=["country", "iso3", "region", "income_level", "is_aggregate", "year"],
        columns="indicator", values="value"
    ).reset_index()
    df_wide.columns.name = None

    # Merge WHO GHO UHC index (latest value per country, year-agnostic)
    uhc_path = RAW / "uhc_gho.csv"
    if uhc_path.exists():
        uhc = pd.read_csv(uhc_path)
        if not uhc.empty:
            uhc_map = uhc.set_index("iso3")["uhc_index"].to_dict()
            df_wide["uhc_index"] = df_wide["iso3"].map(uhc_map)
            n_matched = df_wide["uhc_index"].notna().sum()
            n_countries = df_wide.loc[df_wide["uhc_index"].notna(), "iso3"].nunique()
            print(f"UHC index merged: {n_countries} countries matched from WHO GHO")

    df_wide.to_csv(CLEAN / "mortality_wide.csv", index=False)
    print(f"Wide table: {len(df_wide)} rows")

    # Coverage: how many countries have u5mr_total per year
    real = df_long[(~df_long["is_aggregate"]) & (df_long["indicator"] == "u5mr_total")]
    cov = real.groupby("year")["iso3"].nunique().reset_index()
    cov.columns = ["year", "countries_with_data"]
    cov.to_csv(CLEAN / "coverage.csv", index=False)
    print(f"\nCoverage:\n{cov.to_string(index=False)}")

    print("\n=== clean.py complete ===")


if __name__ == "__main__":
    main()
