
from pathlib import Path
import xml.etree.ElementTree as ET
import json
import warnings

import pandas as pd
import matplotlib.pyplot as plt
import folium

from shapely.geometry import Polygon, MultiPolygon, mapping
from shapely.ops import transform, unary_union
from pyproj import Transformer

warnings.filterwarnings("ignore", category=UserWarning)

# ============================================================
# DAY 14 - CHENNAI GEOSPATIAL ANALYSIS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent
KML_PATH = BASE_DIR / "data" / "external" / "chennai_ward_boundaries.kml"

OUTPUT_DIR = BASE_DIR / "outputs" / "day14_geospatial_analysis"
CHART_DIR = OUTPUT_DIR / "charts"
TABLE_DIR = OUTPUT_DIR / "tables"
MAP_DIR = OUTPUT_DIR / "maps"

for folder in [CHART_DIR, TABLE_DIR, MAP_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

print("=" * 65)
print("DAY 14 - CHENNAI GEOSPATIAL ANALYSIS")
print("=" * 65)

# Chennai geographic projection:
# WGS84 / UTM Zone 44N
to_utm = Transformer.from_crs(
    "EPSG:4326", "EPSG:32644", always_xy=True
).transform

to_wgs84 = Transformer.from_crs(
    "EPSG:32644", "EPSG:4326", always_xy=True
).transform


# ============================================================
# 1. READ KML AND EXTRACT ZONE GEOMETRIES
# ============================================================

if not KML_PATH.exists():
    raise FileNotFoundError(f"KML file not found: {KML_PATH}")

tree = ET.parse(KML_PATH)
root = tree.getroot()


def tag_name(element):
    return element.tag.split("}")[-1]


def find_child_text(element, child_name):
    for child in element.iter():
        if tag_name(child) == child_name:
            return (child.text or "").strip()
    return ""


def parse_coordinates(text):
    coordinates = []

    for item in text.split():
        values = item.split(",")

        if len(values) >= 2:
            lon = float(values[0])
            lat = float(values[1])
            coordinates.append((lon, lat))

    return coordinates


def extract_ring(polygon_element, boundary_name):
    for boundary in polygon_element.iter():
        if tag_name(boundary) == boundary_name:
            for ring in boundary.iter():
                if tag_name(ring) == "LinearRing":
                    for coords in ring.iter():
                        if tag_name(coords) == "coordinates":
                            return parse_coordinates(coords.text or "")

    return []


zone_records = []

placemarks = [
    element for element in root.iter()
    if tag_name(element) == "Placemark"
]

for placemark in placemarks:

    zone_name = find_child_text(placemark, "name")

    attributes = {}

    for element in placemark.iter():
        if tag_name(element) == "SimpleData":
            key = element.attrib.get("name", "")
            attributes[key] = (element.text or "").strip()

    region = attributes.get("Region", "Unknown")
    zone_number = attributes.get("ZONE", "Unknown")
    official_zone_name = attributes.get("ZONE_NAME", zone_name)

    polygons = []

    for polygon_element in placemark.iter():

        if tag_name(polygon_element) != "Polygon":
            continue

        exterior = extract_ring(
            polygon_element, "outerBoundaryIs"
        )

        if len(exterior) < 4:
            continue

        holes = []

        for boundary in polygon_element.iter():
            if tag_name(boundary) == "innerBoundaryIs":
                for ring in boundary.iter():
                    if tag_name(ring) == "LinearRing":
                        for coords in ring.iter():
                            if tag_name(coords) == "coordinates":
                                hole = parse_coordinates(
                                    coords.text or ""
                                )
                                if len(hole) >= 4:
                                    holes.append(hole)

        polygon = Polygon(exterior, holes)

        if not polygon.is_valid:
            polygon = polygon.buffer(0)

        if not polygon.is_empty:
            polygons.append(polygon)

    if not polygons:
        print(f"WARNING: No polygon geometry found for {zone_name}")
        continue

    geometry = unary_union(polygons)

    if not geometry.is_valid:
        geometry = geometry.buffer(0)

    if geometry.is_empty:
        print(f"WARNING: Empty geometry for {zone_name}")
        continue

    zone_records.append({
        "Zone_Name": official_zone_name,
        "Zone_Number": zone_number,
        "Region": region,
        "Geometry": geometry
    })


if not zone_records:
    raise ValueError("No usable geographic zone polygons were extracted.")

print("\n1. GEOGRAPHIC DATA LOADED")
print("-" * 50)
print("KML placemarks:", len(placemarks))
print("Valid zone geometries:", len(zone_records))


# ============================================================
# 2. GEOMETRY VALIDATION AND SPATIAL METRICS
# ============================================================

analysis_records = []
geojson_features = []

for record in zone_records:

    geometry = record["Geometry"]

    projected_geometry = transform(to_utm, geometry)

    area_sq_km = projected_geometry.area / 1_000_000

    centroid_projected = projected_geometry.centroid
    centroid_wgs84 = transform(to_wgs84, centroid_projected)

    min_lon, min_lat, max_lon, max_lat = geometry.bounds

    zone_data = {
        "Zone_Name": record["Zone_Name"],
        "Zone_Number": record["Zone_Number"],
        "Region": record["Region"],
        "Area_Sq_Km": round(area_sq_km, 4),
        "Centroid_Latitude": round(centroid_wgs84.y, 6),
        "Centroid_Longitude": round(centroid_wgs84.x, 6),
        "Boundary_Min_Latitude": round(min_lat, 6),
        "Boundary_Max_Latitude": round(max_lat, 6),
        "Boundary_Min_Longitude": round(min_lon, 6),
        "Boundary_Max_Longitude": round(max_lon, 6),
        "Geometry_Type": geometry.geom_type,
        "Geometry_Valid": bool(geometry.is_valid),
        "Polygon_Count": (
            len(geometry.geoms)
            if geometry.geom_type == "MultiPolygon"
            else 1
        ),
        "Boundary_Length_Km": round(
            projected_geometry.length / 1000, 4
        )
    }

    analysis_records.append(zone_data)

    geojson_features.append({
        "type": "Feature",
        "properties": {
            "Zone_Name": record["Zone_Name"],
            "Zone_Number": record["Zone_Number"],
            "Region": record["Region"],
            "Area_Sq_Km": round(area_sq_km, 4)
        },
        "geometry": mapping(geometry)
    })


zones_df = pd.DataFrame(analysis_records)

zones_df = zones_df.sort_values(
    "Zone_Name"
).reset_index(drop=True)

zones_df.to_csv(
    TABLE_DIR / "chennai_zone_spatial_metrics.csv",
    index=False
)

print("\n2. GEOMETRY ANALYSIS")
print("-" * 50)
print("Zones analysed:", len(zones_df))
print("Valid geometries:", zones_df["Geometry_Valid"].sum())
print("Total mapped area (sq km):",
      round(zones_df["Area_Sq_Km"].sum(), 2))
print("Total polygons:",
      zones_df["Polygon_Count"].sum())


# ============================================================
# 3. REGION-WISE ANALYSIS
# ============================================================

region_summary = (
    zones_df.groupby("Region", as_index=False)
    .agg(
        Zone_Count=("Zone_Name", "count"),
        Total_Area_Sq_Km=("Area_Sq_Km", "sum"),
        Average_Zone_Area_Sq_Km=("Area_Sq_Km", "mean")
    )
)

region_summary["Total_Area_Sq_Km"] = (
    region_summary["Total_Area_Sq_Km"].round(4)
)

region_summary["Average_Zone_Area_Sq_Km"] = (
    region_summary["Average_Zone_Area_Sq_Km"].round(4)
)

region_summary["Zone_Share_Percent"] = (
    region_summary["Zone_Count"] /
    len(zones_df) * 100
).round(2)

region_summary = region_summary.sort_values(
    "Total_Area_Sq_Km", ascending=False
)

region_summary.to_csv(
    TABLE_DIR / "chennai_region_spatial_summary.csv",
    index=False
)

print("\n3. REGION-WISE SPATIAL ANALYSIS")
print("-" * 50)
print(region_summary.to_string(index=False))


# ============================================================
# 4. GEOGRAPHIC COVERAGE AND OVERLAP ANALYSIS
# ============================================================

all_geometries = [record["Geometry"] for record in zone_records]

combined_geometry = unary_union(all_geometries)
combined_projected = transform(to_utm, combined_geometry)

sum_of_zone_areas = zones_df["Area_Sq_Km"].sum()
combined_area = combined_projected.area / 1_000_000

overlap_difference = sum_of_zone_areas - combined_area

coverage_summary = pd.DataFrame([{
    "Number_Of_Zones": len(zones_df),
    "Sum_Of_Individual_Zone_Areas_Sq_Km": round(
        sum_of_zone_areas, 4
    ),
    "Combined_Geographic_Area_Sq_Km": round(
        combined_area, 4
    ),
    "Area_Overlap_Difference_Sq_Km": round(
        overlap_difference, 4
    ),
    "Overall_Geometry_Valid": bool(combined_geometry.is_valid),
    "Bounding_Box_Min_Longitude": round(
        combined_geometry.bounds[0], 6
    ),
    "Bounding_Box_Min_Latitude": round(
        combined_geometry.bounds[1], 6
    ),
    "Bounding_Box_Max_Longitude": round(
        combined_geometry.bounds[2], 6
    ),
    "Bounding_Box_Max_Latitude": round(
        combined_geometry.bounds[3], 6
    )
}])

coverage_summary.to_csv(
    TABLE_DIR / "chennai_geographic_coverage.csv",
    index=False
)

print("\n4. GEOGRAPHIC COVERAGE")
print("-" * 50)
print(coverage_summary.to_string(index=False))


# ============================================================
# 5. EXPORT GEOJSON
# ============================================================

geojson_data = {
    "type": "FeatureCollection",
    "name": "Chennai_GCC_Zones",
    "crs": {
        "type": "name",
        "properties": {
            "name": "urn:ogc:def:crs:OGC:1.3:CRS84"
        }
    },
    "features": geojson_features
}

geojson_path = MAP_DIR / "chennai_gcc_zones.geojson"

with open(geojson_path, "w", encoding="utf-8") as file:
    json.dump(geojson_data, file)


# ============================================================
# 6. PROFESSIONAL STATIC GEOGRAPHIC MAP
# ============================================================

region_colors = {
    "North": "#527C9A",
    "Central": "#78A99A",
    "South": "#D5A45B",
    "West": "#9A86B8",
    "East": "#C47C83"
}

fig, ax = plt.subplots(figsize=(12, 12))

for record in zone_records:

    geometry = record["Geometry"]
    region = record["Region"]
    color = region_colors.get(region, "#A8B0B9")

    geometries = (
        list(geometry.geoms)
        if geometry.geom_type == "MultiPolygon"
        else [geometry]
    )

    for polygon in geometries:

        x, y = polygon.exterior.xy

        ax.fill(
            x, y,
            facecolor=color,
            edgecolor="#263746",
            linewidth=0.9,
            alpha=0.85
        )

        ax.plot(
            x, y,
            color="#263746",
            linewidth=0.65
        )

    projected = transform(to_utm, geometry)
    centroid = transform(to_wgs84, projected.centroid)

    ax.annotate(
        record["Zone_Name"].replace("-", "-"),
        (centroid.x, centroid.y),
        fontsize=6.5,
        ha="center",
        va="center",
        color="#172B3A",
        fontweight="bold"
    )

legend_handles = []

for region, color in region_colors.items():
    if region in zones_df["Region"].values:
        legend_handles.append(
            plt.Line2D(
                [0], [0],
                marker="s",
                color="w",
                markerfacecolor=color,
                markersize=10,
                label=region
            )
        )

ax.legend(
    handles=legend_handles,
    title="GCC Region",
    loc="best",
    frameon=True
)

ax.set_title(
    "CHENNAI | GEOGRAPHIC ZONE ANALYSIS",
    fontsize=17,
    fontweight="bold",
    pad=20
)

ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
ax.set_aspect("equal")
ax.grid(alpha=0.18)

plt.tight_layout()

plt.savefig(
    CHART_DIR / "chennai_zone_geographic_map.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 7. ZONE AREA COMPARISON
# ============================================================

area_df = zones_df.sort_values(
    "Area_Sq_Km", ascending=True
)

fig, ax = plt.subplots(figsize=(11, 8))

colors = [
    region_colors.get(region, "#A8B0B9")
    for region in area_df["Region"]
]

bars = ax.barh(
    area_df["Zone_Name"],
    area_df["Area_Sq_Km"],
    color=colors
)

ax.set_title(
    "CHENNAI GCC ZONES | AREA COMPARISON",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Area (Square Kilometres)")
ax.set_ylabel("GCC Zone")
ax.grid(axis="x", alpha=0.2)

for bar in bars:
    ax.text(
        bar.get_width(),
        bar.get_y() + bar.get_height() / 2,
        f" {bar.get_width():.2f}",
        va="center",
        fontsize=8
    )

plt.tight_layout()

plt.savefig(
    CHART_DIR / "zone_area_comparison.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 8. REGION-WISE ZONE DISTRIBUTION
# ============================================================

fig, ax = plt.subplots(figsize=(9, 6))

region_plot = region_summary.sort_values(
    "Zone_Count", ascending=True
)

ax.barh(
    region_plot["Region"],
    region_plot["Zone_Count"],
    color=[
        region_colors.get(r, "#A8B0B9")
        for r in region_plot["Region"]
    ]
)

ax.set_title(
    "CHENNAI | ZONE DISTRIBUTION BY REGION",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Number of Zones")
ax.set_ylabel("Region")
ax.grid(axis="x", alpha=0.2)

plt.tight_layout()

plt.savefig(
    CHART_DIR / "region_zone_distribution.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ============================================================
# 9. INTERACTIVE FOLIUM MAP
# ============================================================

center_lat = zones_df["Centroid_Latitude"].mean()
center_lon = zones_df["Centroid_Longitude"].mean()

interactive_map = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=11,
    tiles="CartoDB positron"
)


def zone_style(feature):
    region = feature["properties"]["Region"]

    return {
        "fillColor": region_colors.get(region, "#A8B0B9"),
        "color": "#263746",
        "weight": 1.2,
        "fillOpacity": 0.55
    }


folium.GeoJson(
    geojson_data,
    name="GCC Zones",
    style_function=zone_style,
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
            "Area (sq km):"
        ],
        sticky=True
    )
).add_to(interactive_map)

for _, row in zones_df.iterrows():

    folium.CircleMarker(
        location=[
            row["Centroid_Latitude"],
            row["Centroid_Longitude"]
        ],
        radius=4,
        color="#172B3A",
        fill=True,
        fill_color="#FFFFFF",
        fill_opacity=1,
        tooltip=f"{row['Zone_Name']} - Geographic centroid"
    ).add_to(interactive_map)

folium.LayerControl().add_to(interactive_map)

interactive_map.save(
    MAP_DIR / "chennai_interactive_zone_map.html"
)


# ============================================================
# 10. GENERATE GEOSPATIAL REPORT
# ============================================================

largest_zone = zones_df.loc[
    zones_df["Area_Sq_Km"].idxmax()
]

smallest_zone = zones_df.loc[
    zones_df["Area_Sq_Km"].idxmin()
]

largest_region = region_summary.iloc[0]

report = f"""
============================================================
CHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM
DAY 14 - GEOSPATIAL ANALYSIS REPORT
============================================================

1. DATASET OVERVIEW
-------------------
Source: data/external/chennai_ward_boundaries.kml
Dataset: Greater Chennai Corporation geographic zones
Geographic zones extracted: {len(zones_df)}
Geometries validated: {int(zones_df['Geometry_Valid'].sum())}

2. SPATIAL AREA ANALYSIS
------------------------
Combined geographic area: {combined_area:.4f} sq km
Sum of individual zone areas: {sum_of_zone_areas:.4f} sq km

Largest zone: {largest_zone['Zone_Name']}
Largest zone area: {largest_zone['Area_Sq_Km']:.4f} sq km

Smallest zone: {smallest_zone['Zone_Name']}
Smallest zone area: {smallest_zone['Area_Sq_Km']:.4f} sq km

3. REGIONAL ANALYSIS
--------------------
Region with largest combined mapped area:
{largest_region['Region']}

Number of zones in that region:
{int(largest_region['Zone_Count'])}

4. GEOGRAPHIC QUALITY
---------------------
All individual geometries valid:
{bool(zones_df['Geometry_Valid'].all())}

Combined geometry valid:
{bool(combined_geometry.is_valid)}

Area difference between sum and union:
{overlap_difference:.4f} sq km

5. OUTPUTS
----------
Zone spatial metrics CSV
Region spatial summary CSV
Geographic coverage CSV
GeoJSON geographic boundary file
Static geographic zone map
Zone area comparison chart
Regional zone distribution chart
Interactive Folium map

6. ANALYTICAL LIMITATIONS
-------------------------
This analysis uses geographic boundaries only.

It does not represent ward-level passenger demand,
bus performance, accident counts or traffic congestion.

The area calculations are based on the supplied KML
boundaries and are not independent cadastral measurements.

============================================================
END OF DAY 14 REPORT
============================================================
"""

report_path = OUTPUT_DIR / "day14_geospatial_report.txt"

report_path.write_text(
    report,
    encoding="utf-8"
)

print("\n5. OUTPUT GENERATION")
print("-" * 50)
print("Charts generated: 3")
print("Tables generated: 3")
print("GeoJSON exported: 1")
print("Interactive maps generated: 1")
print("Report generated:", report_path)

print("\nDAY 14 GEOSPATIAL ANALYSIS COMPLETED")
print("=" * 65)
print("Output folder:", OUTPUT_DIR)
