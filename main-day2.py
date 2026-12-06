import streamlit as st
import pandas as pd
from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from geopy.extra.rate_limiter import RateLimiter
import os
import tempfile

st.title("Оптимальна доставка")
file_delivery = st.file_uploader("Вкладіть текстовий файл,де данні записані в такому форматі: Адреса, товар, вага. Вкінці файлу має бути інформація про вантажівки у форматі: #Номер вантажівки, вантажопідйомність")
if file_delivery is None:
    st.stop()
geolocator = Nominatim(user_agent="optimal-delivery-app-karina-2026", timeout=10)
geocode = RateLimiter(geolocator.geocode, min_delay_seconds=1)
def check_existance_address(user_input):
    try:
        location = geocode(user_input)
        return location is not None
    except Exception:
        st.error("Помилка сервісу перевірки адрес!")
        return False

def read_file(file_path):
    result_address = []
    lorries = []
    with open (file_path, 'r', encoding='UTF_8') as file:
        for line in file:
            if not line.startswith('#'):
                clear_line = line.strip(' .,;')
                address, goods, kg = clear_line.split(',')
                address = address.lstrip('м. ')
                goods = goods.strip()
                kg = kg.strip()
                if check_existance_address(address) and "Винники" in address:
                    result_address.append([[address],[goods],[kg]])
            else:
                line = line.lstrip('#')
                clear_line = line.strip()
                try:
                    number_lorry, t = clear_line.split(',')
                    number_lorry = number_lorry.strip()
                    t = t.strip()
                except Exception:
                    continue
                lorries.append([number_lorry, t])
    return (result_address, lorries)
with tempfile.NamedTemporaryFile(delete=False) as tmp:
    tmp.write(file_delivery.getvalue())
    tmp_path = tmp.name
address, lorry = read_file(tmp_path)
os.remove(tmp_path)
button_create_table = st.button('Оформити замовлення')
def create_table_loc(loc):
    location = []
    tovar = []
    vaga = []
    for i in loc:
        location.append(i[0])
        tovar.append(i[1])
        vaga.append(i[2])
    table_data = {
        'Місто': location,
        'Товар': tovar,
        'Вага' : vaga
    }
    table = pd.DataFrame(table_data)
    st.dataframe(table)

locations = []
for i in address:
    locations.append(i[0][0])
def create_table_lorry(l):
    number_car = []
    t = []
    for i in l:
        number_car.append(i[0])
        t.append(i[1])
    table_data = {
        "Номер вантажівки" : number_car,
        'Вантажопідйомність' : t
    }
    table = pd.DataFrame(table_data)
    st.dataframe(table)

coordinates = {}
def get_coordinates(address):
    if address not in coordinates:
        location = geocode(address)
        coordinates[address] = (location.latitude, location.longitude)
    return coordinates[address]
def define_km(a, b):
    distance = geodesic(get_coordinates(a), get_coordinates(b)).km
    return round(float(distance),2)
def km_table(a):
    places = a + ["Склад"]
    coordinates['Склад'] = [49.820161, 24.146288]
    table = pd.DataFrame(0.0, index=places, columns=places, dtype='float64')
    for i in places:
        for j in places:
            if i!=j:
                table.loc[i, j] = define_km(i,j)
    st.dataframe(table)
if button_create_table:
    st.session_state.created = True
if st.session_state.get('created', False):
    create_table_loc(address)
    create_table_lorry(lorry)
    if st.button('Скласти маршрут'):
        km_table(locations)
