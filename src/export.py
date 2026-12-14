"""
export.py – Export data for Tableau and Excel.
"""
import pathlib
import pandas as pd

BASE = pathlib.Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"
OUT = BASE / "outputs"


def main():
    OUT.mkdir(parents=True, exist_ok=True)

    long = pd.read_csv(CLEAN / "mortality_long.csv")
    wide = pd.read_csv(CLEAN / "mortality_wide.csv")
    coverage = pd.read_csv(CLEAN / "coverage.csv")

    # Projections (may not exist if analyze hasn't run)
    proj_path = CLEAN / "projections.csv"
    proj = pd.read_csv(proj_path) if proj_path.exists() else pd.DataFrame()

    # Access vs mortality
    access_path = CLEAN / "access_vs_mortality.csv"
    access = pd.read_csv(access_path) if access_path.exists() else pd.DataFrame()

    # Regional summary from long data
    countries = long[long["is_aggregate"] == False]
    u5 = countries[countries["indicator"] == "u5mr_total"]
    regions = u5.groupby(["region", "year"])["value"].agg(["mean", "median", "count"]).reset_index()
    regions.columns = ["region", "year", "mean_u5mr", "median_u5mr", "country_count"]
    regions = regions.round(2)

    # Tableau CSV
    tableau_path = OUT / "tableau_export.csv"
    long.to_csv(tableau_path, index=False)
    print(f"Tableau CSV: {len(long)} rows -> {tableau_path}")

    # Excel workbook
    xlsx_path = OUT / "sdg3_workbook.xlsx"
    with pd.ExcelWriter(xlsx_path, engine="openpyxl") as writer:
        long.to_excel(writer, sheet_name="Long", index=False)
        wide.to_excel(writer, sheet_name="Wide", index=False)
        if not proj.empty:
            proj.to_excel(writer, sheet_name="Projections", index=False)
        regions.to_excel(writer, sheet_name="Regions", index=False)
        if not access.empty:
            access.to_excel(writer, sheet_name="Access", index=False)
        coverage.to_excel(writer, sheet_name="Coverage", index=False)
    print(f"Excel workbook: {xlsx_path}")
    print(f"  Sheets: Long, Wide, Projections, Regions, Access, Coverage")

    print("\n=== export.py complete ===")


if __name__ == "__main__":
    main()
