import pandas as pd

def read_boundary():
    points = []

    with open("output/farm_boundary.txt", "r") as file:
        for line in file:
            lon, lat = line.strip().split(",")
            points.append({
                "lat": float(lat),
                "lon": float(lon)
            })

    return pd.DataFrame(points)