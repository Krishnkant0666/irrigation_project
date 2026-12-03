def create_zones(farm_length, zones):
    """
    Split farm length into irrigation zones.
    """

    zone_length = farm_length / zones

    zone_data = []

    start = 0

    for i in range(zones):
        end = start + zone_length

        zone_data.append({
            "zone": i + 1,
            "start": round(start, 2),
            "end": round(end, 2)
        })

        start = end

    return zone_data

def assign_lines_to_zones(
    map_lines,
    zone_count
):
    grouped_lines = []

    lines_per_zone = max(
        1,
        len(map_lines) // zone_count
    )

    current_zone = 0

    for index, line in enumerate(map_lines):

        if (
            index > 0
            and index % lines_per_zone == 0
            and current_zone < zone_count - 1
        ):
            current_zone += 1

        grouped_lines.append({
            "zone": current_zone + 1,
            "line": line
        })

    return grouped_lines