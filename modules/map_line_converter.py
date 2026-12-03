def convert_lines_to_map(layout_lines, coordinates):
    """
    Converts local irrigation layout lines into approximate map lat/lon lines.
    For now, it maps x/y meter layout approximately inside the selected polygon boundary.
    """

    lons = [point[0] for point in coordinates]
    lats = [point[1] for point in coordinates]

    min_lon = min(lons)
    max_lon = max(lons)
    min_lat = min(lats)
    max_lat = max(lats)

    map_lines = []

    max_x = max(line["x2"] for line in layout_lines)
    max_y = max(line["y1"] for line in layout_lines)

    for line in layout_lines:
        lat1 = min_lat + (line["y1"] / max_y) * (max_lat - min_lat)
        lon1 = min_lon + (line["x1"] / max_x) * (max_lon - min_lon)

        lat2 = min_lat + (line["y2"] / max_y) * (max_lat - min_lat)
        lon2 = min_lon + (line["x2"] / max_x) * (max_lon - min_lon)

        map_lines.append([
            [lat1, lon1],
            [lat2, lon2]
        ])

    return map_lines