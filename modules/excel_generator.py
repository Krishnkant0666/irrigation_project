import json
import pandas as pd

def generate_excel(result):
    with open("data/prices.json", "r") as file:
        prices = json.load(file)

    bom = [
        {
            "Item": "Main Pipe",
            "Quantity": result["main_pipe_length"],
            "Unit": "meter",
            "Rate": prices["main_pipe_per_meter"],
            "Total": result["main_pipe_length"] * prices["main_pipe_per_meter"]
        },
        {
            "Item": "Lateral Pipe",
            "Quantity": result["lateral_pipe_length"],
            "Unit": "meter",
            "Rate": prices["lateral_pipe_per_meter"],
            "Total": result["lateral_pipe_length"] * prices["lateral_pipe_per_meter"]
        },
        {
            "Item": "Drippers",
            "Quantity": result["total_drippers"],
            "Unit": "pieces",
            "Rate": prices["dripper_each"],
            "Total": result["total_drippers"] * prices["dripper_each"]
        },
        {
            "Item": "Valves",
            "Quantity": result["zones"],
            "Unit": "pieces",
            "Rate": prices["valve_each"],
            "Total": result["zones"] * prices["valve_each"]
        }
    ]

    df = pd.DataFrame(bom)
    df.loc[len(df)] = ["Grand Total", "", "", "", df["Total"].sum()]

    df.to_excel("output/bom_cost.xlsx", index=False)