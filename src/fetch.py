"""
fetch.py – Download child-mortality and contextual indicators from World Bank API v2.
"""
import json, pathlib, sys, time
import pandas as pd
import requests

BASE = pathlib.Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "raw"

INDICATORS = {
    "SH.DYN.MORT":       "u5mr_total",
    "SH.DYN.MORT.FE":    "u5mr_female",
    "SH.DYN.MORT.MA":    "u5mr_male",
    "SH.DTH.MORT":       "u5_deaths",
    "SH.UHC.SRVS.CV.XD": "uhc_index",
    "SH.MED.PHYS.ZS":    "physicians",
    "SH.XPD.CHEX.PC.CD": "health_spend_pc",
    "NY.GDP.PCAP.CD":    "gdp_pc",
}

WB_URL = (
    "https://api.worldbank.org/v2/country/all/indicator/{code}"
    "?date=2000:2024&format=json&per_page=20000"
)
WB_COUNTRY_URL = "https://api.worldbank.org/v2/country?format=json&per_page=400"


def _get(url, retries=3):
    for attempt in range(retries):
        try:
            r = requests.get(url, timeout=90)
            r.raise_for_status()
            d = r.json()
            if isinstance(d, list) and len(d) >= 2:
                return d
            # Some indicators return paginated; check total/pages
            if isinstance(d, list) and len(d) == 1:
                print(f"  Single-element response (no data)")
                return None
            return None
        except Exception as e:
            print(f"  Attempt {attempt+1} failed: {e}")
            if attempt < retries - 1:
                time.sleep(4)
    return None


def fetch_indicator(code, label):
    print(f"Fetching {code} ({label})...")
    data = _get(WB_URL.format(code=code))
    if data is None:
        print(f"  WARNING: no data for {code}")
        return pd.DataFrame()
    with open(RAW / f"{code}.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    rows = []
    for rec in data[1]:
        rows.append({
            "country": rec["country"]["value"].strip(),
            "iso3": rec["countryiso3code"].strip() if rec["countryiso3code"] else "",
            "year": int(rec["date"]),
            "indicator": label,
            "value": rec["value"],
        })
    df = pd.DataFrame(rows)
    df.to_csv(RAW / f"{code}.csv", index=False)
    non_null = df["value"].notna().sum()
    print(f"  {len(df)} rows, {non_null} non-null")
    return df


def fetch_countries():
    print("Fetching country metadata...")
    data = _get(WB_COUNTRY_URL)
    if data is None:
        return pd.DataFrame()
    with open(RAW / "countries.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    rows = []
    for rec in data[1]:
        rows.append({
            "iso3": rec["id"].strip(),
            "country": rec["name"].strip(),
            "region": rec["region"]["value"].strip(),
            "income_level": rec["incomeLevel"]["value"].strip(),
            "is_aggregate": rec["region"]["value"].strip() == "Aggregates",
        })
    df = pd.DataFrame(rows)
    df.to_csv(RAW / "countries.csv", index=False)
    print(f"  {len(df)} entities")
    return df


GHO_UHC_URL = "https://ghoapi.azureedge.net/api/UHC_INDEX_REPORTED"


def fetch_uhc_gho():
    """Fetch UHC service coverage index from WHO GHO API."""
    print("Fetching UHC index from WHO GHO API...")
    for attempt in range(3):
        try:
            r = requests.get(GHO_UHC_URL, timeout=90)
            r.raise_for_status()
            data = r.json()
            break
        except Exception as e:
            print(f"  Attempt {attempt+1} failed: {e}")
            if attempt < 2:
                time.sleep(4)
            else:
                print("  WARNING: could not fetch UHC from GHO")
                return pd.DataFrame()

    records = data.get("value", [])
    with open(RAW / "uhc_gho.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    rows = []
    for rec in records:
        iso3 = (rec.get("SpatialDim") or "").strip()
        year = rec.get("TimeDim")
        value = rec.get("NumericValue")
        if iso3 and year is not None and value is not None:
            rows.append({"iso3": iso3, "year": int(year), "uhc_index": float(value)})
    df = pd.DataFrame(rows)
    if df.empty:
        print("  WARNING: no UHC records parsed")
        return df
    # Keep latest value per country
    df = df.sort_values("year").drop_duplicates(subset=["iso3"], keep="last")
    df.to_csv(RAW / "uhc_gho.csv", index=False)
    print(f"  {len(df)} countries with UHC index (latest year per country)")
    return df


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    frames = []
    for code, label in INDICATORS.items():
        df = fetch_indicator(code, label)
        if not df.empty:
            frames.append(df)
    if frames:
        combined = pd.concat(frames, ignore_index=True)
        combined.to_csv(RAW / "all_indicators_raw.csv", index=False)
        print(f"\nCombined: {len(combined)} rows")
    fetch_countries()
    fetch_uhc_gho()
    print("\n=== fetch.py complete ===")


if __name__ == "__main__":
    main()
