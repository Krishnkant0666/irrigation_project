import pandas as pd

def create_layout_preview(layout_lines):
    data = []

    for line in layout_lines:
        data.append({
            "Start X": line["x1"],
            "Start Y": line["y1"],
            "End X": line["x2"],
            "End Y": line["y2"]
        })

    return pd.DataFrame(data)