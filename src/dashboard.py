"""
dashboard.py – Scrolling narrative Plotly dashboard for SDG 3.2.1.
Self-contained HTML with embedded plotly.min.js for offline use.
"""
import json, pathlib, textwrap
import pandas as pd
import numpy as np
import plotly
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BASE = pathlib.Path(__file__).resolve().parent.parent
CLEAN = BASE / "data" / "clean"
OUT = BASE / "outputs"

REGION_COLORS = {
    "East Asia & Pacific": "#3498db",
    "Europe & Central Asia": "#9b59b6",
    "Latin America & Caribbean": "#1abc9c",
    "Middle East & North Africa": "#e67e22",
    "North America": "#2c3e50",
    "South Asia": "#e74c3c",
    "Sub-Saharan Africa": "#f39c12",
}

SDG_TARGET = 25


def _read_json():
    with open(OUT / "analysis_results.json", encoding="utf-8") as f:
        return json.load(f)


def _plotly_js():
    p = pathlib.Path(plotly.__file__).parent / "package_data" / "plotly.min.js"
    return p.read_text(encoding="utf-8")


def _kpi_html(label, value, sub=""):
    return f"""<div style="flex:1;min-width:160px;background:#fff;border-radius:12px;
    padding:20px 16px;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.06)">
    <div style="font-size:2rem;font-weight:800;color:#e74c3c">{value}</div>
    <div style="font-size:.85rem;color:#555;margin-top:4px">{label}</div>
    {f'<div style="font-size:.75rem;color:#888;margin-top:2px">{sub}</div>' if sub else ''}
    </div>"""


def build_world_trend(R):
    wt = pd.DataFrame(R["world_trend"])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=wt["year"], y=wt["u5mr"], mode="lines+markers",
                             line=dict(color="#e74c3c", width=3), name="Under-5 mortality"))
    fig.add_hline(y=SDG_TARGET, line_dash="dash", line_color="#27ae60",
                  annotation_text="SDG target = 25", annotation_position="top left")
    fig.update_layout(template="plotly_white", height=380,
                      margin=dict(l=50, r=30, t=40, b=40),
                      yaxis_title="Deaths per 1,000 live births",
                      xaxis_title="Year",
                      title=dict(text="Global under-5 mortality rate, 2000 - latest",
                                 font=dict(size=15)))
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_choropleth(R):
    proj = pd.DataFrame(R["projections"])
    status_map = {"Achieved": 0, "On track": 1, "Off track": 2}
    proj["status_num"] = proj["status"].map(status_map)
    fig = go.Figure()
    for status, color in [("Achieved", "#27ae60"), ("On track", "#2980b9"), ("Off track", "#e74c3c")]:
        sub = proj[proj["status"] == status]
        fig.add_trace(go.Choropleth(
            locations=sub["iso3"], z=sub["u5mr_latest"],
            text=sub.apply(lambda r: f"{r['country']}<br>U5MR: {r['u5mr_latest']}<br>"
                           f"Projected 2030: {r['projected_2030']}<br>Status: {r['status']}", axis=1),
            hoverinfo="text", colorscale=[[0, color], [1, color]],
            showscale=False, name=status,
            marker_line_color="#fff", marker_line_width=0.5,
        ))
    fig.update_layout(
        template="plotly_white", height=480,
        margin=dict(l=10, r=10, t=50, b=10),
        geo=dict(showframe=False, showcoastlines=True, coastlinecolor="#ccc",
                 projection_type="natural earth", bgcolor="#fafafa",
                 landcolor="#f0f0f0"),
        title=dict(text="2030 SDG target status by country", font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=-0.05, xanchor="center", x=0.5),
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_region_bars(R):
    dr = R.get("deaths_by_region", [])
    if not dr:
        return "<p>No regional death data available.</p>"
    df = pd.DataFrame(dr)
    fig = make_subplots(rows=1, cols=2, subplot_titles=["2000", "Latest year"],
                        specs=[[{"type": "pie"}, {"type": "pie"}]])
    for i, period in enumerate(["2000", "latest"], 1):
        sub = df[df["period"] == period].sort_values("share", ascending=False)
        colors = [REGION_COLORS.get(r, "#999") for r in sub["region"]]
        fig.add_trace(go.Pie(labels=sub["region"], values=sub["share"],
                             marker=dict(colors=colors),
                             textinfo="label+percent", textposition="auto",
                             hole=0.35, name=period), row=1, col=i)
    fig.update_layout(template="plotly_white", height=400,
                      margin=dict(l=20, r=20, t=60, b=20),
                      title=dict(text="Share of under-5 deaths by region", font=dict(size=15)),
                      showlegend=False)
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_access_scatter(R):
    ad = R.get("access_data", [])
    if not ad:
        return "<p>No access data available.</p>"
    df = pd.DataFrame(ad)
    df = df.dropna(subset=["uhc_index", "u5mr"])
    if len(df) < 10:
        return "<p>Insufficient UHC data for scatter plot.</p>"
    fig = go.Figure()
    for region, color in REGION_COLORS.items():
        sub = df[df["region"] == region]
        if sub.empty:
            continue
        fig.add_trace(go.Scatter(
            x=sub["uhc_index"], y=sub["u5mr"], mode="markers",
            marker=dict(color=color, size=np.clip(np.sqrt(sub["u5_deaths"].fillna(1000) / 500), 5, 40),
                        opacity=0.7, line=dict(width=0.5, color="#fff")),
            text=sub["country"], name=region,
            hovertemplate="%{text}<br>UHC: %{x:.0f}<br>U5MR: %{y:.1f}<extra></extra>",
        ))
    fig.update_layout(
        template="plotly_white", height=460,
        margin=dict(l=50, r=30, t=50, b=50),
        xaxis_title="UHC Service Coverage Index",
        yaxis_title="Under-5 mortality rate (per 1,000)",
        yaxis_type="log",
        title=dict(text="UHC service coverage vs child mortality (bubble = deaths)",
                   font=dict(size=15)),
        legend=dict(orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5),
    )
    corr = R.get("uhc_u5mr_corr", "")
    partial = R.get("uhc_partial_corr", "")
    ann = ""
    if corr:
        ann = f"r = {corr}"
    if partial:
        ann += f"  |  partial r (ctrl income) = {partial}"
    if ann:
        fig.add_annotation(x=0.02, y=0.98, xref="paper", yref="paper",
                           text=ann, showarrow=False,
                           font=dict(size=11, color="#555"))
    return fig.to_html(full_html=False, include_plotlyjs=False)


def build_country_dropdown(R):
    proj = pd.DataFrame(R["projections"])
    long = pd.read_csv(CLEAN / "mortality_long.csv")
    countries_long = long[(long["is_aggregate"] == False) & (long["indicator"] == "u5mr_total")]
    fig = go.Figure()
    sorted_countries = sorted(proj["country"].unique())
    first = True
    buttons = []
    for i, cname in enumerate(sorted_countries):
        iso3 = proj[proj["country"] == cname]["iso3"].iloc[0]
        sub = countries_long[countries_long["iso3"] == iso3].sort_values("year")
        fig.add_trace(go.Scatter(x=sub["year"], y=sub["value"], mode="lines+markers",
                                 line=dict(color="#e74c3c", width=2),
                                 name=cname, visible=first))
        vis = [False] * len(sorted_countries)
        vis[i] = True
        buttons.append(dict(label=cname, method="update",
                            args=[{"visible": vis},
                                  {"title": dict(text=f"{cname} - Under-5 mortality trend",
                                                 font=dict(size=15))}]))
        first = False
    fig.add_hline(y=SDG_TARGET, line_dash="dash", line_color="#27ae60")
    fig.update_layout(
        template="plotly_white", height=400,
        margin=dict(l=50, r=30, t=80, b=50),
        yaxis_title="Deaths per 1,000 live births",
        title=dict(text=f"{sorted_countries[0]} - Under-5 mortality trend", font=dict(size=15)),
        updatemenus=[dict(buttons=buttons, direction="down", showactive=True,
                          x=0.0, xanchor="left", y=1.18, yanchor="top",
                          bgcolor="#fff", bordercolor="#ccc")],
    )
    return fig.to_html(full_html=False, include_plotlyjs=False)


def main():
    R = _read_json()
    OUT.mkdir(parents=True, exist_ok=True)

    # KPI values
    wt = R.get("world_trend", [])
    latest_u5mr = wt[-1]["u5mr"] if wt else "?"
    pct_decline = R.get("world_pct_decline", "?")
    sc = R.get("status_counts", {})
    off_pct = R.get("off_track_death_share", "?")

    kpi_row = "".join([
        _kpi_html("Global U5MR (latest)", f"{latest_u5mr:.0f}" if isinstance(latest_u5mr, (int, float)) else latest_u5mr, "per 1,000 live births"),
        _kpi_html("Decline since 2000", f"{abs(pct_decline):.0f}%" if isinstance(pct_decline, (int, float)) else pct_decline),
        _kpi_html("Countries off track", str(sc.get("Off track", "?")), f"of {sum(sc.values())} assessed"),
        _kpi_html("Off-track death share", f"{off_pct}%", "of global under-5 deaths"),
    ])

    # Build chart sections
    trend_html = build_world_trend(R)
    choropleth_html = build_choropleth(R)
    region_html = build_region_bars(R)
    access_html = build_access_scatter(R)
    country_html = build_country_dropdown(R)

    # Sex gap
    sg = R.get("sex_gap", [])
    sex_gap_note = ""
    if sg:
        g = sg[-1]
        sex_gap_note = f"<p>In the latest year, the global male U5MR ({g['male']:.1f}) exceeds female ({g['female']:.1f}) by <strong>{g['gap']:.1f} deaths per 1,000</strong>. This biological disadvantage for boys is consistent across decades.</p>"

    # Pre-extract regression stats for the HTML template
    reg = R.get("regression", {})
    reg_r2 = reg.get("r_squared", "?")
    reg_uhc_p = reg.get("uhc_pval", "?")
    uhc_corr = R.get("uhc_u5mr_corr", "N/A")
    partial_corr = R.get("uhc_partial_corr", "N/A")
    partial_n = R.get("uhc_partial_n", "?")
    access_verdict = R.get("access_verdict", "Insufficient data for income-controlled analysis.")
    hspend_corr = R.get("hspend_u5mr_corr", "N/A")

    plotlyjs = _plotly_js()

    html = textwrap.dedent(f"""\
    <!DOCTYPE html>
    <html lang="en">
    <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>SDG 3.2.1 Under-5 Mortality Dashboard</title>
    <script>{plotlyjs}</script>
    <style>
      * {{ margin:0; padding:0; box-sizing:border-box; }}
      body {{ font-family: 'Segoe UI', system-ui, sans-serif; background:#fafafa; color:#2c3e50; line-height:1.6; }}
      .container {{ max-width:960px; margin:0 auto; padding:24px 20px; }}
      .hero {{ text-align:center; padding:48px 20px 32px; background:linear-gradient(135deg,#2c3e50,#e74c3c); color:#fff; border-radius:16px; margin-bottom:32px; }}
      .hero h1 {{ font-size:2rem; font-weight:800; margin-bottom:8px; }}
      .hero p {{ font-size:1rem; opacity:.85; max-width:600px; margin:0 auto; }}
      .kpi-row {{ display:flex; gap:16px; flex-wrap:wrap; margin-bottom:36px; }}
      .section {{ margin-bottom:48px; }}
      .section h2 {{ font-size:1.3rem; font-weight:700; color:#2c3e50; margin-bottom:12px; border-left:4px solid #e74c3c; padding-left:12px; }}
      .section p {{ font-size:.92rem; color:#555; margin-bottom:12px; max-width:720px; }}
      .insight {{ background:#fff3cd; border-left:4px solid #f39c12; padding:12px 16px; border-radius:6px; margin:12px 0; font-size:.9rem; }}
      .help-box {{ background:#d4edda; border-left:4px solid #27ae60; padding:16px 20px; border-radius:8px; margin:16px 0; }}
      .help-box h3 {{ color:#155724; margin-bottom:8px; }}
      .help-box p {{ color:#155724; font-size:.9rem; }}
      .methods {{ background:#fff; border-radius:12px; padding:24px; box-shadow:0 2px 8px rgba(0,0,0,.06); }}
      .methods h2 {{ border-left-color:#2980b9; }}
      .methods table {{ width:100%; border-collapse:collapse; font-size:.85rem; margin-top:12px; }}
      .methods th, .methods td {{ text-align:left; padding:8px 12px; border-bottom:1px solid #eee; }}
      .methods th {{ background:#f7f7f7; font-weight:600; }}
      footer {{ text-align:center; padding:24px; color:#999; font-size:.8rem; }}
    </style>
    </head>
    <body>
    <div class="container">

    <div class="hero">
      <h1>Every Child Counts: Under-5 Mortality & SDG 3.2.1</h1>
      <p>A data-driven look at global progress toward ending preventable child deaths by 2030</p>
    </div>

    <div class="kpi-row">{kpi_row}</div>

    <div class="section">
      <h2>The big picture: a remarkable decline, but not fast enough</h2>
      <p>Since 2000, the global under-5 mortality rate has fallen by roughly {abs(pct_decline):.0f}%. Yet millions of children still die before their fifth birthday, and the SDG target of 25 per 1,000 live births by 2030 remains out of reach for many nations.</p>
      {trend_html}
    </div>

    <div class="section">
      <h2>Where does the world stand? 2030 target status</h2>
      <p>Countries are classified as <strong>Achieved</strong> (already at or below 25), <strong>On track</strong> (projected to reach target by 2030 at current ARR), or <strong>Off track</strong>. Off-track countries bear a disproportionate share of child deaths.</p>
      {choropleth_html}
    </div>

    <div class="section">
      <h2>Shifting burden: Sub-Saharan Africa's growing share</h2>
      <p>While every region has reduced child deaths in absolute terms, Sub-Saharan Africa's share of global under-5 deaths has grown substantially as other regions achieved faster declines.</p>
      {region_html}
    </div>

    <div class="section">
      <h2>Why access to care matters -- even after controlling for income</h2>
      <p>Countries with higher UHC service coverage have dramatically lower child mortality (r = {uhc_corr}). But is that just because richer countries have both more coverage and fewer deaths?</p>
      <p>A partial correlation controlling for log GDP per capita gives r = {partial_corr} (n = {partial_n}), and OLS regression (log U5MR ~ UHC + log GDP pc) yields R&sup2; = {reg_r2} with UHC coef p = {reg_uhc_p}.</p>
      <p><strong>Verdict:</strong> {access_verdict}</p>
      {access_html}
      <div class="insight">Secondary finding: health expenditure per capita also correlates with child survival (r = {hspend_corr}, log-log), but spending and income are highly collinear.</div>
    </div>

    <div class="section">
      <h2>The sex gap: boys face higher biological risk</h2>
      {sex_gap_note if sex_gap_note else '<p>Sex-disaggregated data not available.</p>'}
      <div class="insight">The male-female gap in under-5 mortality has persisted for decades, reflecting biological vulnerability in the neonatal period rather than differential access to care in most settings.</div>
    </div>

    <div class="section">
      <div class="help-box">
        <h3>What could help? AI-powered health kiosks</h3>
        <p>In remote and underserved communities, AI-powered health kiosks can provide early screening for childhood illnesses, guide caregivers on danger signs, and connect families to referral pathways -- even where trained health workers are scarce. Combined with mobile health platforms and community health worker networks, such technologies could help close the last-mile gap in child survival.</p>
      </div>
    </div>

    <div class="section">
      <h2>Explore a country</h2>
      <p>Select a country from the dropdown to see its under-5 mortality trend alongside the SDG target.</p>
      {country_html}
    </div>

    <div class="methods section">
      <h2>Methods & caveats</h2>
      <table>
        <tr><th>Data source</th><td>World Bank WDI / UN IGME via World Bank API v2</td></tr>
        <tr><th>Time span</th><td>2000 - 2024 (latest available year varies by country)</td></tr>
        <tr><th>Indicators</th><td>U5MR (total, male, female), under-5 deaths, UHC index, physicians density, health expenditure per capita, GDP per capita</td></tr>
        <tr><th>Projection method</th><td>Annual Rate of Reduction (ARR) from ~2015 to latest year, extrapolated to 2030</td></tr>
        <tr><th>Limitations</th><td>ARR assumes constant rate of decline; actual progress may accelerate or stall. Data gaps exist for fragile states. Regional aggregates use WB-computed values where available, country-level means otherwise.</td></tr>
      </table>
    </div>

    </div>
    <footer>ISS Internship Cycle 2 | SDG 3.2.1 Analysis | Data: World Bank WDI</footer>
    </body>
    </html>
    """)

    outpath = OUT / "dashboard.html"
    outpath.write_text(html, encoding="utf-8")
    size_mb = outpath.stat().st_size / 1024 / 1024
    print(f"Dashboard saved: {outpath} ({size_mb:.1f} MB)")


if __name__ == "__main__":
    main()
