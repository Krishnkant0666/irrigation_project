import streamlit as st
import os
import pandas as pd

from modules.layout_generator import generate_layout_lines
from modules.crop_logic import get_crop_data
from modules.irrigation_logic import calculate_irrigation
from modules.excel_generator import generate_excel
from modules.cad_generator import generate_dxf, generate_polygon_dxf
import folium
from folium.plugins import Draw
from streamlit_folium import st_folium
from shapely.geometry import Polygon
from pyproj import Geod
from modules.farm_geometry import get_farm_dimensions
from modules.layout_visualizer import create_layout_preview
from modules.map_line_converter import convert_lines_to_map
from modules.polygon_layout_generator import generate_clipped_layout, clipped_lines_to_dataframe
from modules.pressure_calculator import (
    calculate_pressure_loss,
    recommend_zones
)
from modules.zoning import (create_zones, assign_lines_to_zones)
from modules.zone_visualizer import get_zone_colors
from modules.gemini_assistant import understand_user_command
from geopy.geocoders import Nominatim

st.set_page_config(
    page_title="Irrigation Project",
    page_icon="💧",
    layout="wide"
)

st.title("💧 Irrigation Project")
st.write("AI-based drip irrigation design and cost estimation system")

os.makedirs("output", exist_ok=True)
if "coordinates" not in st.session_state:
    st.session_state.coordinates = None

if "clipped_lines" not in st.session_state:
    st.session_state.clipped_lines = None

st.sidebar.header("AI Assistant")

user_command = st.sidebar.text_input(
    "Ask Gemini to modify design",
    placeholder="Example: Change crop to wheat"
)

if st.sidebar.button("Apply AI Command"):
    ai_result = None

    if user_command:
        ai_result = understand_user_command(user_command)

        st.sidebar.write("AI Parsed Command:")
        st.sidebar.json(ai_result)
        
        if ai_result.get("action") == "change_crop":
            new_crop = ai_result.get("crop", "").lower()

            if new_crop in ["tomatoes", "almonds", "wheat"]:
                st.session_state.crop_name = new_crop
                st.sidebar.success(f"Crop changed to {new_crop}. Please refresh/rerun once.")
                st.rerun()
            else:
                st.sidebar.warning("Crop not found in available crop list.")

        elif ai_result.get("action") == "change_pump":

            new_pump = ai_result.get("pump_hp")

            try:
                new_pump = float(new_pump)

                st.session_state["pump_hp"] = new_pump

                st.sidebar.success(
                    f"Pump changed to {new_pump} HP"
                )

                st.rerun()

            except Exception:
                st.sidebar.warning(
                    "Invalid pump value returned by AI."
                )

        elif ai_result.get("action") == "change_pipe_material":
            st.sidebar.success(
                f"AI understood: change pipe material to {ai_result.get('material')}"
            )

        else:
            st.sidebar.warning("AI could not understand the command clearly.")

st.sidebar.header("Farm Inputs")

length_m = st.sidebar.number_input(
    "Farm Length (meters)",
    min_value=1.0,
    value=100.0
)

width_m = st.sidebar.number_input(
    "Farm Width (meters)",
    min_value=1.0,
    value=60.0
)

if "crop_name" not in st.session_state:
    st.session_state.crop_name = "tomatoes"

crop_name = st.sidebar.selectbox(
    "Select Crop",
    ["tomatoes", "almonds", "wheat"],
    key="crop_name"
)

if "pump_hp" not in st.session_state:
    st.session_state.pump_hp = 5.0

pump_hp = st.sidebar.number_input(
    "Pump Power (HP)",
    min_value=0.5,
    step=0.5,
    key="pump_hp"
)

st.subheader("Select Farm Location on Map")
location_query = st.text_input(
    "Search Farm Location",
    placeholder="Example: Vaishali Nagar, Jaipur, Rajasthan"
)

map_center = [26.2389, 73.0243]

if location_query:
    geolocator = Nominatim(user_agent="irrigation_project")
    location = geolocator.geocode(
    location_query + ", India",
    exactly_one=True,
    addressdetails=True,
    country_codes="in"
)
    if location:
        map_center = [location.latitude, location.longitude]
        st.success(f"Location found: {location_query}")
    else:
        st.warning("Location not found. Please try a more specific name.")

m = folium.Map(
    location=map_center,
    zoom_start=17,
    tiles="OpenStreetMap"
)

Draw(
    export=True,
    draw_options={
        "polyline": False,
        "rectangle": True,
        "polygon": True,
        "circle": False,
        "marker": False,
        "circlemarker": False
    }
).add_to(m)

map_data = st_folium(
    m,
    width=900,
    height=500
)

#st.subheader("Map Data Output")
#st.write(map_data)

estimated_length = None
estimated_width = None
if map_data and map_data.get("last_active_drawing"):
    from modules.polygon_storage import save_boundary
    drawing = map_data["last_active_drawing"]
    coordinates = drawing["geometry"]["coordinates"][0]
    st.session_state.coordinates = coordinates
    save_boundary(coordinates)

    geod = Geod(ellps="WGS84")

    lons = [point[0] for point in coordinates]
    lats = [point[1] for point in coordinates]

    area, perimeter = geod.polygon_area_perimeter(lons, lats)
    area = abs(area)

    st.success("Farm boundary captured successfully!")
    st.metric("Farm Area", f"{area:.2f} sq meters")
    st.metric("Farm Area", f"{area / 4046.86:.2f} acres")
    boundary_points = []

    for point in coordinates:
        boundary_points.append({
        "lat": point[1],
        "lon": point[0]
        })

        boundary_df = pd.DataFrame(boundary_points)

        #st.subheader("Saved Farm Boundary")
        #st.write(boundary_df)

        #st.map(
        #boundary_df,
        #latitude="lat",
        #longitude="lon"
        #)
    
    estimated_length = get_farm_dimensions(
    coordinates
    )

    estimated_width = area / estimated_length
    crop_data = get_crop_data(crop_name)

    row_spacing = crop_data["row_spacing"]

    layout_lines = generate_layout_lines(
    estimated_length,
    estimated_width,
    row_spacing
    )

    st.subheader("Layout Preview")

    st.write(f"Crop Row Spacing: {row_spacing} meters")
    st.write(f"Number of Laterals: {len(layout_lines)}")    

    layout_df = create_layout_preview(layout_lines)

    st.subheader("Irrigation Lines Preview")

    st.dataframe(layout_df)

    st.subheader("Irrigation Layout Visualization")

    for line in layout_lines[:10]:
        st.write(
        f"Line: ({line['x1']:.2f}, {line['y1']:.2f}) → "
        f"({line['x2']:.2f}, {line['y2']:.2f})"
         )
    clipped_lines = generate_clipped_layout(
    coordinates,
    0.00015
    )
    st.session_state.clipped_lines = clipped_lines
    clipped_df = clipped_lines_to_dataframe(clipped_lines)

    st.subheader("Clipped Irrigation Lines")

    st.write(f"Clipped Lines Created: {len(clipped_lines)}")
    st.dataframe(clipped_df)

    map_lines = []

    for line in clipped_lines:
        map_lines.append([
        [line["start_lat"], line["start_lon"]],
        [line["end_lat"], line["end_lon"]]
    ])

    st.subheader("Map Irrigation Lines Generated")
    st.write(f"Map Lines Created: {len(map_lines)}")

    st.subheader("Final Irrigation Layout on Map")

    layout_map = folium.Map(
    location=[coordinates[0][1], coordinates[0][0]],
    zoom_start=17,
    tiles="OpenStreetMap"
    )

    # Draw farm boundary
    boundary_latlon = []

    for point in coordinates:
        boundary_latlon.append([point[1], point[0]])

    folium.Polygon(
    locations=boundary_latlon,
    color="green",
    fill=True,
    fill_opacity=0.2
    ).add_to(layout_map)

    # Draw irrigation lines

    st.subheader("Irrigation Layout Preview")

    preview_data = []

    for line in layout_lines:
        if "x1" in line:
            preview_data.append({
            "Line Start X": line["x1"],
            "Line Start Y": line["y1"],
            "Line End X": line["x2"],
            "Line End Y": line["y2"]
            })
        else:
            preview_data.append({
            "Line Start": line["start"],
            "Line End": line["end"]
            })

    st.dataframe(preview_data)

    st.metric(
    "Estimated Length",
    f"{estimated_length:.2f} m"
    )

    st.metric(
    "Estimated Width",
    f"{estimated_width:.2f} m"
    )   

    flow_rate_lph = len(layout_lines) * 2

    pressure_loss = calculate_pressure_loss(
        estimated_length,
        flow_rate_lph,
        pipe_diameter_mm=50,
        hazen_williams_c=140
    )

    recommended_zones = recommend_zones(
        estimated_length,
        pump_hp,
        pressure_loss
    )

    zone_colors = get_zone_colors()

    grouped_lines = assign_lines_to_zones(
        map_lines,
        recommended_zones
    )

    for item in grouped_lines:

        zone_number = item["zone"]

        color = zone_colors[
            (zone_number - 1)
            % len(zone_colors)
        ]

        folium.PolyLine(
            locations=item["line"],
            color=color,
            weight=2
        ).add_to(layout_map)

    st_folium(
        layout_map,
        width=900,
        height=500
    )


    st.subheader("Pressure Analysis")

    st.metric(
        "Hazen-Williams Pressure Loss",
        f"{pressure_loss:.2f} m"
    )

    st.write(
        f"Estimated Flow Rate: {flow_rate_lph:.2f} LPH"
    )

    st.metric(
    "Recommended Zones",
    recommended_zones
    )

    zone_data = create_zones(
    estimated_length,
    recommended_zones
    )

    st.subheader("Automatic Zone Layout")

    st.dataframe(zone_data)
    st.subheader("Zone Colors")

    for i in range(recommended_zones):

        color = zone_colors[
            i % len(zone_colors)
        ]

        st.write(
            f"Zone {i+1}: {color}"
        )

    if recommended_zones > 1:
        st.warning(
            f"Pump may not efficiently irrigate the entire farm at once. "
            f"Recommended irrigation zones: {recommended_zones}"
        )
    else:
        st.success(
            "Pump capacity appears sufficient for a single irrigation zone."
        )

if map_data and map_data.get("last_clicked"):
    lat = map_data["last_clicked"]["lat"]
    lng = map_data["last_clicked"]["lng"]

    st.success(f"Selected Location: {lat}, {lng}")
    



if st.sidebar.button("Generate Design"):
    try:
        crop_data = get_crop_data(crop_name)

        if estimated_length and estimated_width:
            final_length = estimated_length
            final_width = estimated_width
        else:
            final_length = length_m
            final_width = width_m

        result = calculate_irrigation(
            final_length,
            final_width,
            crop_data,
            pump_hp
        )

        generate_dxf(final_length, final_width, result)
        generate_excel(result)

        if st.session_state.coordinates and st.session_state.clipped_lines:
            generate_polygon_dxf(
                st.session_state.coordinates,
                st.session_state.clipped_lines
            )

        st.success("Design generated successfully!")
        st.info(f"Design generated using Length: {final_length:.2f} m and Width: {final_width:.2f} m")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Plants", result["total_plants"])

        with col2:
            st.metric("Total Drippers", result["total_drippers"])

        with col3:
            st.metric("Zones Required", result["zones"])

        st.subheader("Irrigation Calculation Summary")
        st.json(result)

        st.subheader("Download Files")

        with open("output/design.dxf", "rb") as file:
            st.download_button(
                label="Download DXF Design",
                data=file,
                file_name="design.dxf",
                mime="application/dxf"
            )

        if os.path.exists("output/polygon_design.dxf"):
            with open("output/polygon_design.dxf", "rb") as file:
                st.download_button(
                    label="Download Polygon DXF Design",
                    data=file,
                    file_name="polygon_design.dxf",
                    mime="application/dxf"
            )

        with open("output/bom_cost.xlsx", "rb") as file:
            st.download_button(
                label="Download BOM Cost Sheet",
                data=file,
                file_name="bom_cost.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )

    except Exception as e:
        st.error(f"Error: {e}")