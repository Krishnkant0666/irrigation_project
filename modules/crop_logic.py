import json

def get_crop_data(crop_name):
    with open("data/crops.json", "r") as file:
        crops = json.load(file)

    crop_name = crop_name.lower()

    if crop_name not in crops:
        raise ValueError("Crop not found in database")

    return crops[crop_name]