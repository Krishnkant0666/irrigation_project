import math


def calculate_pressure_loss(
    pipe_length_m,
    flow_rate_lph,
    pipe_diameter_mm=50,
    hazen_williams_c=140
):
    """
    Hazen-Williams head loss calculation.

    pipe_length_m: pipe length in meters
    flow_rate_lph: flow rate in liters per hour
    pipe_diameter_mm: pipe diameter in mm
    hazen_williams_c: pipe roughness coefficient
        PVC/HDPE usually around 130-150

    Returns pressure/head loss in meters.
    """

    flow_rate_m3s = flow_rate_lph / 1000 / 3600
    pipe_diameter_m = pipe_diameter_mm / 1000

    if flow_rate_m3s <= 0 or pipe_diameter_m <= 0:
        return 0

    head_loss = (
        10.67
        * pipe_length_m
        * (flow_rate_m3s ** 1.852)
        / (
            (hazen_williams_c ** 1.852)
            * (pipe_diameter_m ** 4.87)
        )
    )

    return round(head_loss, 2)


def recommend_zones(
    farm_length,
    pump_hp,
    pressure_loss
):
    """
    Recommend zones based on pump HP and pressure loss.
    """

    allowable_loss = pump_hp * 5

    if pressure_loss <= allowable_loss:
        return 1

    zones = math.ceil(pressure_loss / allowable_loss)

    return max(1, zones)