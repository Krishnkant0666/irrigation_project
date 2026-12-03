import ezdxf


def generate_dxf(length_m, width_m, result):
    doc = ezdxf.new()
    msp = doc.modelspace()

    msp.add_lwpolyline([
        (0, 0),
        (length_m, 0),
        (length_m, width_m),
        (0, width_m),
        (0, 0)
    ])

    #main pipe
    msp.add_line((0, 0), (0, width_m))

    #lateral pipe
    row_spacing = width_m / result["number_of_rows"]

    y = 0
    for i in range(result["number_of_rows"]):
        msp.add_line((0, y), (length_m, y))
        y += row_spacing

    doc.saveas("output/design.dxf")


def generate_polygon_dxf(coordinates, clipped_lines):
    doc = ezdxf.new()
    msp = doc.modelspace()

    boundary_points = []

    for point in coordinates:
        lon = point[0]
        lat = point[1]
        boundary_points.append((lon, lat))

    msp.add_lwpolyline(boundary_points, close=True)

    for line in clipped_lines:
        msp.add_line(
            (line["start_lon"], line["start_lat"]),
            (line["end_lon"], line["end_lat"])
        )

    doc.saveas("output/polygon_design.dxf")