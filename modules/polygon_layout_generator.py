from shapely.geometry import Polygon, LineString
import pandas as pd


def generate_clipped_layout(coordinates, spacing):
    polygon_points = []

    for point in coordinates:
        lon = point[0]
        lat = point[1]
        polygon_points.append((lon, lat))

    farm_polygon = Polygon(polygon_points)

    minx, miny, maxx, maxy = farm_polygon.bounds

    lines = []

    y = miny

    while y <= maxy:
        raw_line = LineString([
            (minx, y),
            (maxx, y)
        ])

        clipped = raw_line.intersection(farm_polygon)

        if not clipped.is_empty:
            if clipped.geom_type == "LineString":
                coords = list(clipped.coords)

                lines.append({
                    "start_lon": coords[0][0],
                    "start_lat": coords[0][1],
                    "end_lon": coords[-1][0],
                    "end_lat": coords[-1][1]
                })

            elif clipped.geom_type == "MultiLineString":
                for part in clipped.geoms:
                    coords = list(part.coords)

                    lines.append({
                        "start_lon": coords[0][0],
                        "start_lat": coords[0][1],
                        "end_lon": coords[-1][0],
                        "end_lat": coords[-1][1]
                    })

        y += spacing

    return lines


def clipped_lines_to_dataframe(lines):
    return pd.DataFrame(lines)