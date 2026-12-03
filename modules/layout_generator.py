def generate_layout_lines(length, width, spacing):
    lines = []

    y = 0

    while y <= width:
        lines.append({
            "x1": 0,
            "y1": y,
            "x2": length,
            "y2": y
        })

        y += spacing

    return lines