from modules.crop_logic import get_crop_data
from modules.irrigation_logic import calculate_irrigation
from modules.excel_generator import generate_excel
from modules.cad_generator import generate_dxf

length_m = float(input("Enter farm length in meters: "))
width_m = float(input("Enter farm width in meters: "))
crop_name = input("Enter crop name: ")
pump_hp = float(input("Enter pump power in HP: "))

crop_data = get_crop_data(crop_name)

result = calculate_irrigation(length_m, width_m, crop_data, pump_hp)

generate_excel(result)
generate_dxf(length_m, width_m, result)

print("\nDesign Generated Successfully!")
print("DXF File: output/design.dxf")
print("Excel BOM: output/bom_cost.xlsx")

print("\nSummary:")
for key, value in result.items():
    print(key, ":", value)