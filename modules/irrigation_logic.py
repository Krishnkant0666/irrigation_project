import math

def calculate_irrigation(length_m, width_m, crop_data, pump_hp):
    row_spacing = crop_data["row_spacing"]
    plant_spacing = crop_data["plant_spacing"]
    water_lph = crop_data["water_lph"]

    number_of_rows = math.floor(width_m / row_spacing)
    plants_per_row = math.floor(length_m / plant_spacing)

    total_plants = number_of_rows * plants_per_row
    total_drippers = total_plants

    main_pipe_length = width_m
    lateral_pipe_length = number_of_rows * length_m

    total_water_required_lph = total_drippers * water_lph

    pump_capacity_lph = pump_hp * 3000

    zones = math.ceil(total_water_required_lph / pump_capacity_lph)

    return {
        "number_of_rows": number_of_rows,
        "plants_per_row": plants_per_row,
        "total_plants": total_plants,
        "total_drippers": total_drippers,
        "main_pipe_length": main_pipe_length,
        "lateral_pipe_length": lateral_pipe_length,
        "total_water_required_lph": total_water_required_lph,
        "pump_capacity_lph": pump_capacity_lph,
        "zones": zones
    }