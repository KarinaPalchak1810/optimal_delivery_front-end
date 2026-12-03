# cd "C:\Users\Acer\Desktop\комп. проєкт"
# cd "C:\Users\lidia\OneDrive\Документи\programming_hw"
# streamlit run main_interface.py

# interface
import streamlit as st
import pandas as pd

# map
import folium
from streamlit_folium import st_folium
from geopy.geocoders import Nominatim

st.set_page_config(page_title="Оптимальна доставка", layout="wide")
st.title("Оптимальна доставка замовлень")

VYNNYKY = (49.8200, 24.1350)
COLS = ["Адреса", "Тип товару", "Тонаж (т)", "lat", "lon"]



# Пам'ять програми між перезапусками сторінки
if "points" not in st.session_state:
    st.session_state.points = []
if "last_click" not in st.session_state:
    st.session_state.last_click = None
if "ver" not in st.session_state:
    st.session_state.ver = 0

left, right = st.columns([1, 1.5])

with left:
    st.subheader("Оформлення замовлення")
    trucks = st.text_input("Кількість вантажівок", "3")
    capacity = st.text_input("Вантажопідйомність (т)", "3")
    if not trucks.isdigit() or not capacity.isdigit():
        st.error("Введіть ціле число")

    st.subheader("Місця призначення")
    df = pd.DataFrame(st.session_state.points, columns=COLS)
    edited = st.data_editor(
        df,
        key=f"points_table_{st.session_state.ver}",
        hide_index=True,
        column_order=["Адреса", "Тип товару", "Тонаж (т)"], height=250
    )
    st.session_state.points = edited.to_dict("records")
    if st.button("Завершити замовлення"):
        points = st.session_state.points
        if not trucks.isdigit() or not capacity.isdigit():
            st.error("Введіть кількість вантажівок і вантажопідйомність")
        elif len(points) == 0:
            st.error("Додайте хоча б один пункт призначення")
        else:
            # 2 і 3. рахуємо суму ваг і дивимось, чи у кожної точки вага > 0
            total = 0
            weights_ok = True
            too_heavy = False
            for p in points:
                total += p["Тонаж (т)"]
                if p["Тонаж (т)"] <= 0:
                    weights_ok = False
                if p["Тонаж (т)"] > int(capacity):
                    too_heavy = True

            if not weights_ok:
                st.error("У кожного пункту вага має бути більшою за 0")
            elif too_heavy:
                st.error("Є вантаж, більший за вантажопідйомність однієї вантажівки")
            elif total > int(trucks) * int(capacity):
                st.error("Вантажі не поміщаються у вантажівки")
            else:
                # 4. усе добре - збираємо граф
                points_for_graph = []
                for p in points:
                    points_for_graph.append({
                        "address": p["Адреса"],
                        "lat": p["lat"],
                        "lon": p["lon"],
                        "weight": p["Тонаж (т)"],
                    })
                graph = {
                    "trucks": int(trucks),
                    "capacity": int(capacity),
                    "points": points_for_graph,
                }
                st.session_state.graph = graph
                st.success("Замовлення збережено!")


with right:
    st.caption("Клікніть на карті, щоб додати місце призначення.")
    m = folium.Map(location=VYNNYKY, zoom_start=14)
    for p in st.session_state.points:
        folium.Marker([p["lat"], p["lon"]], tooltip=p["Адреса"]).add_to(m)

    out = st_folium(
        m, height=500, use_container_width=True, returned_objects=["last_clicked"]
    )

# ----- ОБРОБКА КЛІКУ (Каріна) -----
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
    st.session_state.ver += 1
    st.rerun()
