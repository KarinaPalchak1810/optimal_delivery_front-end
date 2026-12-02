# cd "C:\Users\Acer\Desktop\комп. проєкт"
# streamlit run main_interface.py
print("Hello workd")
#interface
import streamlit as st
import pandas as pd
#map 
import folium
from streamlit_folium import st_folium
import pandas as pd
from geopy.geocoders import Nominatim

st.set_page_config(page_title="Оптимальна доставка", layout="wide")
st.title("Оптимальна доставка замовлень")

st.subheader("Оформлення замовлення")
lorries = st.number_input("Кількість вантажівок", min_value=1, max_value=50, value=3, step=1)
t = st.number_input("Вантажопідйомність (т)", min_value=1, max_value=50, value=3, step=1)

trucks = pd.DataFrame({
    "Вантажівка": [f"№{i + 1}" for i in range(int(lorries))],
    "Вантажопідйомність (т)": [t] * int(lorries),
})
trucks = st.data_editor(trucks, hide_index=True, disabled=["Вантажівка"])

st.subheader("Місця призначення")
VYNNYKY = (49.8200, 24.1350)
COLS = ["Адреса", "Тип товару", "Тонаж (т)", "lat", "lon"]

# Пам'ять програми між перезапусками сторінки
if "points" not in st.session_state:
    st.session_state.points = []
if "last_click" not in st.session_state:
    st.session_state.last_click = None
if "ver" not in st.session_state:
    st.session_state.ver = 0

# Таблиця (зверху, над картою)
df = pd.DataFrame(st.session_state.points, columns=COLS)
edited = st.data_editor(
    df,
    key=f"points_table_{st.session_state.ver}",
    hide_index=True,
    column_order=["Адреса", "Тип товару", "Тонаж (т)"],
)
st.session_state.points = edited.to_dict("records")

st.caption("Клікніть на карті, щоб додати місце призначення.")

# Карта з маркерами вже доданих точок
m = folium.Map(location=VYNNYKY, zoom_start=14)
for p in st.session_state.points:
    folium.Marker([p["lat"], p["lon"]], tooltip=p["Адреса"]).add_to(m)

out = st_folium(m, height=500, use_container_width=True,
                returned_objects=["last_clicked"])

# Обробка кліку
click = out.get("last_clicked") if out else None
if click and click != st.session_state.last_click:
    st.session_state.last_click = click
    lat, lon = click["lat"], click["lng"]
    try:
        geolocator = Nominatim(user_agent="vynnyky-delivery-app")
        loc = geolocator.reverse((lat, lon), language="uk")
        address = loc.address if loc else f"{lat:.5f}, {lon:.5f}"
    except Exception:
        address = f"{lat:.5f}, {lon:.5f}"
    st.session_state.points.append(
        {"Адреса": address, "Тип товару": "", "Тонаж (т)": 0.0, "lat": lat, "lon": lon}
    )
    st.session_state.ver += 1   # щоб таблиця оновилася
    st.rerun()
