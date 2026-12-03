from pyproj import Geod
import math

def get_farm_dimensions(coordinates):
    geod = Geod(ellps="WGS84")

    max_distance = 0

    for i in range(len(coordinates)):
        for j in range(i + 1, len(coordinates)):
            lon1, lat1 = coordinates[i]
            lon2, lat2 = coordinates[j]

            _, _, distance = geod.inv(
                lon1, lat1,
                lon2, lat2
            )

            max_distance = max(
                max_distance,
                distance
            )

    return round(max_distance, 2)