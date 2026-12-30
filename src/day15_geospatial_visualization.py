
import json
from pathlib import Path

import pandas as pd
import folium
import plotly.express as px
import matplotlib.pyplot as plt

# ============================================================
# DAY 15 - ADVANCED GEOSPATIAL VISUALIZATION
# ============================================================

print("=" * 65)
print("DAY 15 - CHENNAI GEOSPATIAL VISUALIZATION")
print("=" * 65)

BASE_DIR = Path(__file__).resolve().parent.parent

GEOJSON_PATH = (
    BASE_DIR / "outputs/day14_geospatial_analysis/maps/"
    "chennai_gcc_zones.geojson"
)

CSV_PATH = (
    BASE_DIR / "outputs/day14_geospatial_analysis/tables/"
    "chennai_zone_spatial_metrics.csv"
)

OUTPUT_DIR = BASE_DIR / "outputs/day15_geospatial_visualization"
MAP_DIR = OUTPUT_DIR / "maps"
CHART_DIR = OUTPUT_DIR / "charts"
TABLE_DIR = OUTPUT_DIR / "tables"

for folder in [MAP_DIR, CHART_DIR, TABLE_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------
# 1. LOAD DATA
# ------------------------------------------------------------

print("\n1. LOADING GEOSPATIAL DATA")

with open(GEOJSON_PATH, "r", encoding="utf-8") as file:
    geojson_data = json.load(file)

zones = pd.read_csv(CSV_PATH)

zones["Area_Sq_Km"] = pd.to_numeric(
    zones["Area_Sq_Km"], errors="coerce"
)

zones["Region"] = zones["Region"].fillna("Unknown")
zones["Zone_Name"] = zones["Zone_Name"].fillna("Unidentified boundary")
zones["Zone_Number"] = zones["Zone_Number"].fillna("Unknown")

print("GeoJSON features:", len(geojson_data["features"]))
print("Spatial records:", len(zones))

# ------------------------------------------------------------
# 2. DEFINE PROFESSIONAL REGIONAL COLOURS
# ------------------------------------------------------------

region_colors = {
    "North": "#3977A8",
    "Central": "#8A6BBE",
    "South": "#269B83",
    "Unknown": "#9299A3"
}

# ------------------------------------------------------------
# 3. CREATE INTERACTIVE CHENNAI ZONE MAP
# ------------------------------------------------------------

print("\n2. BUILDING INTERACTIVE ZONE MAP")

mobility_map = folium.Map(
    location=[13.05, 80.22],
    zoom_start=10,
    tiles="OpenStreetMap",
    control_scale=True
)

regions = ["North", "Central", "South", "Unknown"]

for region in regions:

    region_features = [
        feature
        for feature in geojson_data["features"]
        if feature.get("properties", {}).get("Region", "Unknown")
        == region
    ]

    if not region_features:
        continue

    feature_collection = {
        "type": "FeatureCollection",
        "features": region_features
    }

    layer = folium.FeatureGroup(
        name=f"{region} Region",
        show=True
    )

    color = region_colors[region]

    folium.GeoJson(
        feature_collection,
        name=f"{region} boundaries",
        style_function=lambda feature, color=color: {
            "fillColor": color,
            "color": "#263746",
            "weight": 1.5,
            "fillOpacity": 0.48
        },
        highlight_function=lambda feature: {
            "weight": 3,
            "color": "#172B3A",
            "fillOpacity": 0.75
        },
        tooltip=folium.GeoJsonTooltip(
            fields=[
                "Zone_Name",
                "Zone_Number",
                "Region",
                "Area_Sq_Km"
            ],
            aliases=[
                "Zone:",
                "Zone Number:",
                "Region:",
                "Area (sq. km):"
            ],
            localize=True,
            sticky=True
        ),
        popup=folium.GeoJsonPopup(
            fields=[
                "Zone_Name",
                "Zone_Number",
                "Region",
                "Area_Sq_Km"
            ],
            aliases=[
                "Zone",
                "Zone Number",
                "Region",
                "Area (sq. km)"
            ],
            localize=True
        )
    ).add_to(layer)

    layer.add_to(mobility_map)

# ------------------------------------------------------------
# 4. ADD ZONE CENTROID MARKERS
# ------------------------------------------------------------

print("Adding zone centroid markers")

centroid_layer = folium.FeatureGroup(
    name="Zone Centroids",
    show=True
)

for _, row in zones.iterrows():

    zone_name = row["Zone_Name"]
    region = row["Region"]
    color = region_colors.get(region, "#9299A3")

    popup_html = f"""
    <div style="font-family:Arial; width:220px;">
        <h4 style="color:{color};">{zone_name}</h4>
        <b>Zone:</b> {row['Zone_Number']}<br>
        <b>Region:</b> {region}<br>
        <b>Area:</b> {row['Area_Sq_Km']:.4f} sq. km<br>
        <b>Boundary length:</b> {row['Boundary_Length_Km']:.2f} km<br>
        <b>Geometry:</b> {row['Geometry_Type']}<br>
        <b>Valid:</b> {row['Geometry_Valid']}
    </div>
    """

    folium.CircleMarker(
        location=[
            row["Centroid_Latitude"],
            row["Centroid_Longitude"]
        ],
        radius=5,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.95,
        tooltip=zone_name,
        popup=folium.Popup(popup_html, max_width=300)
    ).add_to(centroid_layer)

centroid_layer.add_to(mobility_map)

# ------------------------------------------------------------
# 5. ADD MAP LEGEND
# ------------------------------------------------------------

legend_html = """
<div style="
position: fixed;
bottom: 35px;
left: 35px;
width: 190px;
z-index: 9999;
background: white;
padding: 13px 15px;
border-radius: 8px;
border: 1px solid #D7DEE5;
box-shadow: 0 2px 10px rgba(0,0,0,0.15);
font-family: Arial;
font-size: 13px;
">
<b style="font-size:14px;">CHENNAI GCC ZONES</b>
<hr style="margin:8px 0;">
<span style="color:#3977A8;">&#9632;</span> North Region<br>
<span style="color:#8A6BBE;">&#9632;</span> Central Region<br>
<span style="color:#269B83;">&#9632;</span> South Region<br>
<span style="color:#9299A3;">&#9632;</span> Unidentified boundary
<hr style="margin:8px 0;">
<small>Click a zone for details.</small>
</div>
"""

mobility_map.get_root().html.add_child(
    folium.Element(legend_html)
)

folium.LayerControl(
    collapsed=False
).add_to(mobility_map)

try:
    from folium.plugins import Fullscreen
    Fullscreen(position="topright").add_to(mobility_map)
except ImportError:
    pass

map_path = MAP_DIR / "chennai_advanced_zone_map.html"
mobility_map.save(str(map_path))

# ------------------------------------------------------------
# 6. REGION-WISE COMPARISON
# ------------------------------------------------------------

print("\n3. GENERATING REGIONAL ANALYSIS")

known_zones = zones[
    zones["Region"].isin(["North", "Central", "South"])
].copy()

region_summary = (
    known_zones.groupby("Region")
    .agg(
        Zone_Count=("Zone_Name", "count"),
        Total_Area_Sq_Km=("Area_Sq_Km", "sum"),
        Average_Zone_Area_Sq_Km=("Area_Sq_Km", "mean"),
        Largest_Zone_Area_Sq_Km=("Area_Sq_Km", "max"),
        Smallest_Zone_Area_Sq_Km=("Area_Sq_Km", "min")
    )
    .reset_index()
)

region_summary["Area_Share_Percent"] = (
    region_summary["Total_Area_Sq_Km"]
    / region_summary["Total_Area_Sq_Km"].sum()
    * 100
).round(2)

region_summary = region_summary.round(4)

region_summary.to_csv(
    TABLE_DIR / "day15_region_comparison.csv",
    index=False
)

zone_ranking = known_zones.sort_values(
    "Area_Sq_Km", ascending=False
).reset_index(drop=True)

zone_ranking.insert(
    0, "Area_Rank", range(1, len(zone_ranking) + 1)
)

zone_ranking.to_csv(
    TABLE_DIR / "day15_zone_area_ranking.csv",
    index=False
)

# ------------------------------------------------------------
# 7. INTERACTIVE REGIONAL AREA CHART
# ------------------------------------------------------------

print("\n4. CREATING INTERACTIVE CHARTS")

fig_region = px.bar(
    region_summary,
    x="Region",
    y="Total_Area_Sq_Km",
    color="Region",
    color_discrete_map=region_colors,
    text="Total_Area_Sq_Km",
    title="Chennai GCC â€“ Regional Geographic Area",
    labels={
        "Region": "Administrative Region",
        "Total_Area_Sq_Km": "Total Area (sq. km)"
    },
    template="plotly_white"
)

fig_region.update_traces(
    texttemplate="%{text:.2f}",
    textposition="outside"
)

fig_region.update_layout(
    title_x=0.03,
    showlegend=False,
    height=520,
    margin=dict(l=50, r=35, t=80, b=60)
)

fig_region.write_html(
    str(CHART_DIR / "interactive_region_area.html")
)

# ------------------------------------------------------------
# 8. INTERACTIVE ZONE AREA RANKING
# ------------------------------------------------------------

fig_zone = px.bar(
    zone_ranking.sort_values("Area_Sq_Km"),
    x="Area_Sq_Km",
    y="Zone_Name",
    color="Region",
    color_discrete_map=region_colors,
    orientation="h",
    title="GCC Zones â€“ Geographic Area Comparison",
    labels={
        "Zone_Name": "GCC Zone",
        "Area_Sq_Km": "Area (sq. km)"
    },
    template="plotly_white",
    hover_data=["Zone_Number", "Region"]
)

fig_zone.update_layout(
    title_x=0.03,
    height=750,
    margin=dict(l=120, r=35, t=80, b=60)
)

fig_zone.write_html(
    str(CHART_DIR / "interactive_zone_area_ranking.html")
)

# ------------------------------------------------------------
# 9. STATIC HIGH-RESOLUTION CHARTS
# ------------------------------------------------------------

fig, ax = plt.subplots(figsize=(10, 6))

colors = [
    region_colors.get(region, "#9299A3")
    for region in region_summary["Region"]
]

bars = ax.bar(
    region_summary["Region"],
    region_summary["Total_Area_Sq_Km"],
    color=colors,
    width=0.55
)

ax.set_title(
    "Chennai GCC â€“ Regional Geographic Area",
    fontsize=15,
    fontweight="bold",
    pad=18
)
ax.set_ylabel("Area (sq. km)")
ax.set_xlabel("Region")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", alpha=0.2)

for bar in bars:
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height(),
        f"{bar.get_height():.2f}",
        ha="center",
        va="bottom",
        fontsize=10
    )

plt.tight_layout()
plt.savefig(
    CHART_DIR / "day15_regional_area_comparison.png",
    dpi=300,
    bbox_inches="tight"
)
plt.close()

# ------------------------------------------------------------
# 10. GENERATE REPORT
# ------------------------------------------------------------

print("\n5. GENERATING DAY 15 REPORT")

unknown_count = len(zones[zones["Region"] == "Unknown"])

report = f"""
=================================================================
DAY 15 - CHENNAI GEOSPATIAL VISUALIZATION REPORT
=================================================================

1. DATA COVERAGE
-----------------------------------------------------------------
Total GeoJSON features: {len(geojson_data['features'])}
Total spatial records: {len(zones)}
Identified GCC zones: {len(known_zones)}
Unidentified boundaries: {unknown_count}

2. REGIONAL GEOGRAPHIC SUMMARY
-----------------------------------------------------------------
{region_summary.to_string(index=False)}

3. LARGEST GCC ZONES
-----------------------------------------------------------------
{zone_ranking[
    ['Area_Rank', 'Zone_Name', 'Region', 'Area_Sq_Km']
].head(5).to_string(index=False)}

4. VISUALIZATION OUTPUTS
-----------------------------------------------------------------
Interactive zone map: chennai_advanced_zone_map.html
Interactive regional chart: interactive_region_area.html
Interactive zone ranking: interactive_zone_area_ranking.html
Static regional chart: day15_regional_area_comparison.png

5. DATA LIMITATIONS
-----------------------------------------------------------------
The source contains 15 named GCC zones and one unnamed polygon.
The unnamed polygon is retained as an unidentified boundary.

The current datasets do not provide zone-level metro ridership
or road-crash measurements. Therefore, no zone-level mobility
or accident hotspot conclusions are made.

Geographic area comparisons describe boundary coverage only.
They do not measure population, transport demand or service quality.

=================================================================
DAY 15 COMPLETED
=================================================================
"""

report_path = OUTPUT_DIR / "day15_geospatial_report.txt"
report_path.write_text(report, encoding="utf-8")

print("\n" + report)

print("OUTPUT DIRECTORY:")
print(OUTPUT_DIR)

