##Tehtävä 28
##folium ei toiminut taaskaan ks. Tehtävä_27.ipynb
#Harjoittele tulosten esittämistä Streamlitillä. Käytä aiemmissa harjoituksissa käsittelemääsi mittausaineistoa ja laskettuja tuloksia.
#a) Piirrä reitti kartalle.
#b) Piirrä laskettu nopeus käyttäen streamlitin omia grafiikkatyökaluja
#c) Piirrä laskettu matka käyttäen matplotlib-kirjastoa

#Tehtävässä kuvataan Pokemon GO -pelissä kävelemääni routen reittiä, jonka Lähtöpiste on Toivalankujalla oleva Poke Stop ja päätepiste on Oulunsalon hautausmaan portilla. 
# Menoreitti näkyy selkeästi, suorempina viivoina, tämä johtui siitä, että Phypoxin pitää olla käynnissä ja aktiivisena. 
# Metomatkalla routella pidin peliä aktiivisena ja välillä vilkaisin Phypoxia ja huomasin ettei tallennus ollut pysynyt tällöin päällä. 
# Saatuani routen valmiiksi pidin paluumatkalla Phypoxin aktiivisena ja se piirsikin ihan hyvän ja tarkan kuvan.
# Paluumatkan kävelin kevyenliikenteenväylää pitkin, enkä seurannut alkuperäistä routen reittiä.

import streamlit as st
from streamlit_folium import st_folium
import pandas as pd
import folium #On myös muita karttakirjastoja
import numpy as np
from pathlib import Path

st.title("Karttakuva")

base_dir = Path(__file__).resolve().parent
data_file = base_dir / "GPSData.csv"
data_url = "https://raw.githubusercontent.com/Jani-OAMK/soveltava_mafy/refs/heads/main/VT7/GPSData.csv"
df = pd.read_csv(data_file if data_file.is_file() else data_url)
#Rajoitetaan epätarkka data pois
df = df[df['Horizontal Accuracy (m)'] < 6].reset_index(drop=True)
lat1 = df['Latitude (°)'].mean()
lon1 = df['Longitude (°)'].mean()

#Haversinen kaava
from math import radians, cos, sin, asin, sqrt
def haversine(lon1, lat1, lon2, lat2):
    """
    Calculate the great circle distance in kilometers between two points on the earth (specified in decimal degree)
    """
    #convert decimal degrees to radians
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    #haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371 # Radius of earth in kilometers.
    return c * r #Palauttaa kahden peräkkäisen GPS-pisteen etäisyyden

#Lasketaan kujettu matka:
df["distance_calc"] = np.zeros(len(df))

#Lasketaan havaintopisteiden välimatka for-loopilla käyttäen
for i in range(len(df)-1):
    lon_1 = df["Longitude (°)"][i]
    lon_2 = df["Longitude (°)"][i+1]
    lat_1 = df["Latitude (°)"][i]
    lat_2 = df["Latitude (°)"][i+1]
    step_distance = haversine(lon_1, lat_1, lon_2, lat_2)
    df.loc[i+1, 'distance_calc'] = step_distance

#Lasketaan kokonaismatka ja keskinopeus
df["total_distance"] = df["distance_calc"].cumsum()
total_distance = df["total_distance"].iloc[-1]

measurement_time_s = df["Time (s)"].iloc[-1] - df["Time (s)"].iloc[0]
average_speed_m_s = total_distance * 1000 / measurement_time_s
average_speed_km_h = average_speed_m_s * 3.6

st.write(f"Haversinen kaavalla laskettu kokonaismatka: {total_distance:.3f} km")
st.write(f"Ja keskivauhti samalta ajanjaksolta: {average_speed_m_s:.2f} m/s, joka on {average_speed_km_h:.2f} km/h")

#Jaetaan reitti menoon ja paluuun suurimman pituusasteen kohdalta
turn_index = df["Longitude (°)"].idxmax()
df["route_part"] = "Paluumatka"
df.loc[:turn_index, "route_part"] = "Menomatka"

my_map = folium.Map(location=[lat1, lon1], zoom_start=15)
route_styles = {
    "Menomatka": ("green", "Menomatka"),
    "Paluumatka": ("red", "Paluumatka"),
}
for route_part, (color, label) in route_styles.items():
    route_df = df[df["route_part"] == route_part]
    route_layer = folium.FeatureGroup(name=label)
    folium.PolyLine(
        route_df[['Latitude (°)', 'Longitude (°)']],
        color=color,
        weight=3.5,
        opacity=1,
    ).add_to(route_layer)
    route_layer.add_to(my_map)
    
folium.Marker(
    location=[df.loc[turn_index, 'Latitude (°)'], df.loc[turn_index, 'Longitude (°)']],
    popup="Reitin käännepiste",
    icon=folium.Icon(color="orange", icon="star"),
).add_to(my_map)

folium.LayerControl().add_to(my_map)
my_map.fit_bounds(
    [[df['Latitude (°)'].min(), df['Longitude (°)'].min()],
     [df['Latitude (°)'].max(), df['Longitude (°)'].max()]],
    padding=(20, 20),
    max_zoom=17,
)

st_folium(
    my_map,
    width=800,
    height=600,
    center=(lat1, lon1),
    zoom=16,
    returned_objects=[],
)

st.caption(
    "Vihreä = menomatka, punainen = paluumatka, oranssi tähti = kääntymispiste, eli Routen maali. "
)

paluumatka = df.loc[df.index > turn_index]
paluumatka_km = paluumatka["distance_calc"].sum()
paluumatka_aika_s = df["Time (s)"].iloc[-1] - df.loc[turn_index, "Time (s)"]
paluumatka_avg_speed = paluumatka_km / (paluumatka_aika_s / 3600)

st.write(f"Paluumatkan pituus: {paluumatka_km:.3f} km")
st.write(f"Paluumatkan keskinopeus: {paluumatka_avg_speed:.2f} km/h")

#Lasketaan arvio milloin paluumatka alkaa, toisaalta pyörin siellä hetken, ennen kuin lähdin takaisinpäin
#Voisi olla järkevämpää määrittää paluuajan alkukohta liikkeen mukaan
#Esim. kun nopeus tai kuljettu aika länteen päin eli Direction (°) 260-280 olisi esim 1.3 m/s tai 3s ja jos otettaisiin kuljetusta ajasta tuo esim 3s, niin sitten sen hetken time(s) arvosta miinustettaisiin se kuljettu aika.
return_start = df.loc[df["route_part"] == "Paluumatka"].iloc[0]
return_start_time_s = return_start["Time (s)"]

st.write(f"Paluumatka alkaa noin kohdassa {return_start_time_s:.1f} s")

#Piiretään kuvaajia:
#Streamlitin grafiikka:
st.subheader("Kuljettu matka — Streamlit")
st.line_chart(
    df,
    x='Time (s)',
    y='total_distance',
    x_label='Aika (s)',
    y_label='Etäisyys (km)',
)

#Kuvaaja matplotlibillä:
import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize = (10,5))
ax.scatter(
    return_start["Time (s)"],
    return_start["Speed (m/s)"],
    color="red",
    s=40,
    zorder=1,
    label="Laskennallinen paluumatkan alkukohta noin",
)
ax.legend()
plt.plot(df['Time (s)'], df['Speed (m/s)'])
ax.set_title("Nopeus — Matplotlib")
plt.xlabel('Aika(s)')
plt.ylabel('Nopeus(m/s)')
st.pyplot(fig, alt="Nopeus mittaajan kävelyreitin ajan funktiona")


#Ajetaan terminaalissa: steamlit run GPS.py
#ladattava versio ajetaan py -3 -m streamlit run VT7.py

#Streamlit voidaan ajaa myös GitHubin raw-osoitteesta (blob-osoite palauttaa HTML-sivun).
<<<<<<< Updated upstream
#   py -3 -m streamlit run https://raw.githubusercontent.com/Jani-OAMK/soveltava_mafy/refs/heads/main/VT7/VT7.py
=======
#   py -3 -m streamlit run https://raw.githubusercontent.com/Jani-OAMK/soveltava_mafy/refs/heads/main/VT7/VT7.py
>>>>>>> Stashed changes
