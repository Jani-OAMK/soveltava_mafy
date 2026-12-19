## Soveltava matematiikka ja fysiikka ohjelmoinnissa IN00CT09-3010
## Projekti

import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import streamlit as st
import folium #On myös muita karttakirjastoja
from streamlit_folium import st_folium
from pathlib import Path
from math import radians, cos, sin, asin, sqrt
from scipy.signal import butter, filtfilt


st.title("Liikuntamittauksen analyysi")

BASE_DIR = Path(__file__).resolve().parent
RAW_BASE_URL = "https://raw.githubusercontent.com/Jani-OAMK/soveltava_mafy/refs/heads/main/Projekti"

DATASETS = {
    "Phyphox - Sessio 1": ("Data/lin_acc_session1.csv", "Data/loc_session1.csv"),
    "Phyphox - Sessio 2": ("Data/lin_acc_session2.csv", "Data/loc_session2.csv"),
    "Sensor Logger - Sessio 1": ("Data/SL_first_trimmed/Accelerometer_trimmed.csv", "Data/SL_first_trimmed/Location_trimmed.csv"),
    "Sensor Logger - Sessio 2": ("Data/SL_second_trimmed/Accelerometer_trimmed.csv", "Data/SL_second_trimmed/Location_trimmed.csv"),
}

# Näytepisteitä on paljon. Funktiolla saadaan luettu CSV:t ja välimuisti estää niiden turhaan uudelleenlataamisen Streamlitin päivityksissä.
@st.cache_data
def load_session(acc_rel_path: str, loc_rel_path: str):
    local_acc = BASE_DIR / acc_rel_path
    local_loc = BASE_DIR / loc_rel_path
    if local_acc.exists() and local_loc.exists():
        return pd.read_csv(local_acc), pd.read_csv(local_loc)
    return (
        pd.read_csv(f"{RAW_BASE_URL}/{acc_rel_path}"),
        pd.read_csv(f"{RAW_BASE_URL}/{loc_rel_path}"),
    )

valittu_sessio = st.selectbox("Valitse mittaussessio", list(DATASETS))

acc_polku, sijainti_polku = DATASETS[valittu_sessio]
acc_df, sijainti_df = load_session(acc_polku, sijainti_polku)

# Haversinen kaava
def haversine(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(radians, [lon1, lat1, lon2, lat2])

    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * asin(sqrt(a))
    r = 6371 # Maan säde kilometreinä
    return c * r

def laske_gps_matka(gps_df):
    gps_df = gps_df.sort_values("Time (s)").reset_index(drop=True).copy()
    if len(gps_df) < 2:
        raise ValueError("GPS-matkan laskentaan tarvitaan vähintään kaksi havaintoa.")

    gps_df["distance_calc"] = 0.0
    for i in range(1, len(gps_df)):
        gps_df.loc[i, "distance_calc"] = haversine(
            gps_df.loc[i - 1, "Longitude (°)"],
            gps_df.loc[i - 1, "Latitude (°)"],
            gps_df.loc[i, "Longitude (°)"],
            gps_df.loc[i, "Latitude (°)"],
        )

    gps_df["total_distance"] = gps_df["distance_calc"].cumsum()
    total_distance = float(gps_df["total_distance"].iloc[-1])
    measurement_time_s = float(gps_df["Time (s)"].iloc[-1] - gps_df["Time (s)"].iloc[0])
    if measurement_time_s <= 0:
        raise ValueError("GPS-aikaleimojen kokonaiskeston tulee olla positiivinen.")

    average_speed_m_s = total_distance * 1000 / measurement_time_s
    average_speed_km_h = average_speed_m_s * 3.6
    return gps_df, total_distance, average_speed_m_s, average_speed_km_h


# GPS- ja kiihtyvyysdata käsitellään erillään.
gps_df, total_distance, average_speed_m_s, average_speed_km_h = laske_gps_matka(sijainti_df)
lat1 = gps_df["Latitude (°)"].mean()
lon1 = gps_df["Longitude (°)"].mean()
t = acc_df["Time (s)"]
s = acc_df["Linear Acceleration y (m/s^2)"]

st.write(f"Haversinen kaavalla laskettu kokonaismatka: {total_distance:.3f} km")
st.write(f"Ja keskivauhti samalta ajanjaksolta: {average_speed_m_s:.2f} m/s, joka on {average_speed_km_h:.2f} km/h")

my_map = folium.Map(location=[lat1, lon1], zoom_start=15)

folium.PolyLine(
    gps_df[["Latitude (°)", "Longitude (°)"]],
    color="green",
    weight=3.5,
    opacity=1,
).add_to(my_map)
    
my_map.fit_bounds(
    [[gps_df["Latitude (°)"].min(), gps_df["Longitude (°)"].min()],
     [gps_df["Latitude (°)"].max(), gps_df["Longitude (°)"].max()]],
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
    f"Näytössä: {valittu_sessio}"
)


# Pirretään kuvaajia:
# Streamlitin grafiikka:
st.subheader("Kuljettu matka — Streamlit")
st.line_chart(
    gps_df,
    x='Time (s)',
    y='total_distance',
    x_label='Aika (s)',
    y_label='Etäisyys (km)',
)

# Nopeuskuvaaja:
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(gps_df["Time (s)"], gps_df["Velocity (m/s)"])
ax.set_title("Nopeus — Matplotlib")
ax.set_xlabel("Aika (s)")
ax.set_ylabel("Nopeus (m/s)")
st.pyplot(fig, alt="Nopeus mittaajan kävelyreitin ajan funktiona")


##
# Tehtävä 2 - mukainen kiihtyvyyden itseisarvo
acc_df["Absolute acceleration (m/s^2)"] = np.sqrt(
    acc_df["Linear Acceleration x (m/s^2)"] ** 2
    + acc_df["Linear Acceleration y (m/s^2)"] ** 2
    + acc_df["Linear Acceleration z (m/s^2)"] ** 2
)
fig, ax = plt.subplots(figsize=(15, 8))
ax.plot(acc_df["Time (s)"], acc_df["Linear Acceleration x (m/s^2)"], "k", label="x")
ax.plot(acc_df["Time (s)"], acc_df["Linear Acceleration y (m/s^2)"], "r", label="y")
ax.plot(acc_df["Time (s)"], acc_df["Linear Acceleration z (m/s^2)"], "b", label="z")
ax.plot(acc_df["Time (s)"], acc_df["Absolute acceleration (m/s^2)"], "y", label="itseisarvo")
ax.set_title("Kiihtyvyysmittaus")
ax.legend()
ax.grid()
ax.set_ylabel("Kiihtyvyys (m/s²)")
ax.set_xlabel("Aika (s)")
st.pyplot(fig, alt="Kiihtyvyyden kolme akselikomponenttia ja niiden kokonaisvoimakkuus ajan funktiona")


##
# Tehtävä 11 - tyyliin sopiva kiihtyvyyden komponentti
# Komponentista y on nähtävillä askeleet kaikkein selkeimmin.
fig, ax = plt.subplots(figsize=(12, 4))
ax.plot(acc_df["Time (s)"], acc_df["Linear Acceleration y (m/s^2)"], label="y")
# ax.plot(acc_df["Time (s)"], acc_df["Linear Acceleration x (m/s^2)"], label="x")
# ax.plot(acc_df["Time (s)"], acc_df["Linear Acceleration z (m/s^2)"], label="z")
ax.grid()
ax.legend()
ax.set_xlabel("Aika (s)")
ax.set_ylabel("Kiihtyvyys (m/s²)")
st.pyplot(fig, alt="Kiihtyvyyden y-komponentti ajan funktiona")

##Suodatus
#Tuodaan filtterifunktiot
def butter_lowpass_filter(data, cutoff, fs, nyq, order):
    normal_cutoff = cutoff / nyq
    # Get the filter coefficients
    b, a = butter(order, normal_cutoff, btype='low', analog=False)
    y = filtfilt(b, a, data)
    return y

# Filtterien parametrit
T = np.max(acc_df["Time (s)"]) - np.min(acc_df["Time (s)"])
n = len(acc_df)
f_s = n / T
nyq = f_s/2 #Nyqvistin taajuus
order = 3 #Kertaluku
cutoff = 4.0 #Cut-off taajuus (Hz), koska mukana on kävelyn lisäksi myös hölkkää ja juoksua, joissa askellus nopeampaa kuin kävelyssä.

acc_df["acc_filt"] = butter_lowpass_filter(
    acc_df["Linear Acceleration y (m/s^2)"], cutoff, f_s, nyq, order
)

fig, ax = plt.subplots(figsize=(12, 5))
ax.plot(acc_df["Time (s)"], acc_df["Linear Acceleration y (m/s^2)"], label="Alkuperäinen")
ax.plot(acc_df["Time (s)"], acc_df["acc_filt"], label="Suodatettu")
aikavali = st.slider(
    "Valitse suodatetun kiihtyvyysdatan tarkasteluväli (s)",
    min_value=0.0,
    max_value=float(T),
    value=(0.0, 20.0),
    step=5.0,
)
ax.set_xlim(aikavali)
ax.grid()
#ax.set_ylim(-20, 20)
ax.set_xlabel("Aika (s)")
ax.set_ylabel("Kiihtyvyys (m/s²)")
ax.legend()
st.pyplot(fig, alt="Y-komponentin alkuperäinen ja suodatettu kiihtyvyyssignaali ajan funktiona")

# Askelmäärä suodatetusta signaalista
acc_df["acc_diff"] = acc_df["acc_filt"].diff()

nollan_ylitykset = 0
huiput = 0
for i in range(n-1):
    if acc_df["acc_diff"].iloc[i] * acc_df["acc_diff"].iloc[i+1] < 0:
        huiput = huiput +1
    if acc_df["acc_filt"].iloc[i] * acc_df["acc_filt"].iloc[i+1] < 0:
        nollan_ylitykset = nollan_ylitykset + 1
# Jokaiseen askeleseen liittyy kaksi huippua (minimi ja maksimi) ja kaksi nollan ylitystä (täysi funktion jakso)
st.metric("Askelmäärä nollan ylityksiä laskettuna on:", f"{nollan_ylitykset/2:.0f} askelta.")
st.metric("Askelmäärä huipuista laskettuna on:", f"{huiput/2:.0f} askelta.")


##
# Fourier muunnos & tehospektri, analyysit ja askelmäärä
# Signaaliksi valitty y ja määritellään alussa

# Fourier-muunnos ja tehospektri
def laske_psd(aika, kiihtyvyys):
    aika = np.asarray(aika, dtype=float)
    kiihtyvyys = np.asarray(kiihtyvyys, dtype=float)

    if aika.shape != kiihtyvyys.shape:
        raise ValueError("Aika- ja kiihtyvyysarvojen määrän tulee olla sama.")

    validi = np.isfinite(aika) & np.isfinite(kiihtyvyys)
    aika = aika[validi]
    kiihtyvyys = kiihtyvyys[validi]

    jarjestys = np.argsort(aika)
    aika = aika[jarjestys]
    kiihtyvyys = kiihtyvyys[jarjestys]

    n = len(kiihtyvyys)

    if n < 2:
        return None, None

    aikaerot = np.diff(aika)
    if np.any(aikaerot <= 0):
        raise ValueError("Aikaleimojen tulee olla yksikäsitteiset ja kasvavassa järjestyksessä.")
    dt = np.median(aikaerot)
    if not np.isfinite(dt) or dt <= 0:
        return None, None

    # Keskiarvon poisto estää tasakomponenttia hallitsemasta PSD:tä.
    signaali = kiihtyvyys - np.mean(kiihtyvyys)
    
    # FFT olettaa tasaväliset näytteet; käytetään havaittujen aikaerojen mediaania.
    fourier = np.fft.rfft(signaali)
    psd = np.abs(fourier)**2 / n
    freq = np.fft.rfftfreq(n, d=dt)

    return freq, psd

freq, psd = laske_psd(t, s)
if freq is not None:
    fig, ax = plt.subplots(figsize=(12, 4))

    ax.plot(freq, psd)
    ax.set_xlim(0, 6)
    ax.set_xlabel("Taajuus (Hz)")
    ax.set_ylabel("Teho")
    ax.set_title("Koko mittauksen tehospektri")

    st.pyplot(
        fig,
        alt="Koko mittauksen tehospektri, jossa kävelyn ja juoksun taajuuspiikit näkyvät 0-6 Hz välillä",
    )

# Datassa on eri taajuuksia; kävely, hölkkä ja juoksu, niin taajuus vaihtelee ja koko arvosta laskettuna juoksun luoma taajuus piikki aiheuttaa vääristymää askelmäärässä

st.info(
    "Askelmäärä laskettiin 10 sekunnin aikaikkunoissa, koska kävelyvauhti "
    "vaihtui mittauksen aikana kävelystä juoksuun. Koko mittauksen yksi "
    "hallitseva taajuus korostaisi juoksua ja yliarvioisi askelmäärän."
)
ikkunan_pituus = 10.0
start_aika = t.min()
loppu_aika = t.max()

ikkuna_askeleet = []
kokonaisaskeleet = 0.0

while start_aika < loppu_aika:
    ikkuna_loppu = start_aika + ikkunan_pituus
    mask = (t >= start_aika) & (t < ikkuna_loppu)

    if np.sum(mask) >= 2:
        ikkuna_t = t[mask].to_numpy()
        ikkuna_s = s[mask].to_numpy()

        window_freq, window_psd = laske_psd(ikkuna_t, ikkuna_s)
        # Oletetaan, että ikkunan 1–4 Hz:n voimakkain piikki vastaa askeltaajuutta.
        if window_freq is not None:
            valikoima = (
                (window_freq >= 1.0) &
                (window_freq <= 4.0)
            )

            valitut_taajuudet = window_freq[valikoima]
            valitut_psd = window_psd[valikoima]

            if len(valitut_taajuudet) > 0:
                f_max = valitut_taajuudet[
                    np.argmax(valitut_psd)
                ]
                # Taajuus kerrotaan ikkunan kestolla, joten askelrytmin oletetaan pysyvä ikkunan sisällä suunnilleen tasaisena.
                window_duration = ikkuna_t[-1] - ikkuna_t[0]
                window_steps = f_max * window_duration

                kokonaisaskeleet += window_steps
                ikkuna_askeleet.append(
                    (start_aika, f_max, window_steps)
                )

    start_aika = ikkuna_loppu

st.subheader("Fourier-analyysin askelmäärä")
st.metric(
    "Askelmäärä 10 sekunnin ikkunoissa",
    f"{kokonaisaskeleet:.0f} askelta",
)


# Vaaditun askelpituuden laskenta
askelmaara_suod = nollan_ylitykset / 2
askelpituus_m = (total_distance * 1000) / askelmaara_suod

st.metric("Keskimääräinen askelpituus", f"{askelpituus_m:.2f} m")

st.subheader("Yhteenveto ja sovellusten vertailu")

st.write(
    "Vaikka kaksi eri sovellusta käyttävät samoja antureita, mittaukset tehdään samanaikaisesti, "
    "niin kiihtyvyysarvot ja niistä lasketut askelmäärät eivät ole samoilla asetuksilla täysin identtisiä."
)
st.write(
    "GPS-näytteenottotaajuuksissa oli eroa: Sensor Logger tallensi sijaintia ~3,2 Hz "
    "taajuudella ja Phyphox 1 Hz taajuudella. GPS-mittauksessa oleva pieni satunnainen "
    "heitto yhdistettynä tiheämpään näytteenottotaajuuteen toi Sensor Loggerille "
    "4-6,5 % pidemmän lasketun matkan (0,578 km vs. 0,543 km ja 0,672 km vs. 0,645 km)."
)

st.info(
    "Loppuyhteenveto: Sessio 2:n pitkällä suoralla aluksi kävelin, sitten hölkkäsin, "
    "juoksin ja lopussa jälleen kävelin. Laskin askeleita lyhtytolppien välisellä "
    "matkalla sekä hölkätessä (n. 35 askelta) että juostessa (n. 32 askelta), ja "
    "mittausdata tukee havaintoja:"
)
st.write("Session 2")
vauhti_taulukko = pd.DataFrame({
    "Liikkumistapa": ["Kävely", "Hölkkä", "Juoksu"],
    "Aikaväli (S1)": ["0–260 s", "280–300 s", "300–330 s"],
    "Aikaväli (S2)": ["0–220 s & 340–350 s", "240–280 s", "280–320 s"],
    "Nopeus (km/h)": ["3,7–5,5", "9,7–9,9", "10,4–10,6"],
    "Askeltaajuus (Hz)": ["1,68–2,05", "3,00", "2,90–3,10"],
    "Askelpituus (m)": ["0,61–0,74", "0,90–0,92", "0,94–1,01"],
    "Valotolppaväli (laskettu)": ["—", "35 × 0,92 m ≈ 32,2 m", "32 × 1,00 m ≈ 32,0 m"],
})

#st.dataframe(vauhti_taulukko, hide_index=True, use_container_width=True)
st.table(vauhti_taulukko)