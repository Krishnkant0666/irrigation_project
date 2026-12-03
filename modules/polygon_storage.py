def save_boundary(coordinates):
    with open("output/farm_boundary.txt", "w") as file:
        for point in coordinates:
            file.write(f"{point[0]},{point[1]}\n")