import pandas as pd
import plotly.express as px
import streamlit as st
from utils.loader import load_data, rupiah

st.set_page_config(page_title="Bandingkan", page_icon="⚖️", layout="wide")
st.title("⚖️ Bandingkan Gadget")

df = load_data().sort_values("nama").reset_index(drop=True)

pilih = st.multiselect(
    "Pilih 2-3 gadget",
    df.index,
    max_selections=3,
    format_func=lambda i: df.loc[i, "nama"],
    placeholder="Ketik nama HP...",
)

if len(pilih) < 2:
    st.info("Pilih minimal 2 gadget untuk dibandingkan.")
    st.stop()

p = df.loc[pilih]
p = p.assign(label=p["nama"])

baris = {
    "Harga": p["price_idr"].map(rupiah),
    "Segmen": p["price_tier"],
    "Chipset": p["processor"],
    "RAM (GB)": p["ram"].map("{:g}".format),
    "Storage (GB)": p["storage"].map("{:g}".format),
    "Kamera belakang (MP)": p["primary_rear_camera"].map("{:g}".format),
    "Kamera depan (MP)": p["front_camera"].map("{:g}".format),
    "Baterai (mAh)": p["battery_capacity"].map("{:,.0f}".format),
    "Fast charging (W)": p["charging_watt"].map("{:g}".format),
    "Layar": p["display_type"] + ", " + p["display_size"].map("{:g}\"".format),
    "AnTuTu": p["antutu_score"].map(lambda x: "-" if pd.isna(x) else f"{x:,.0f}"),
}
tabel = pd.DataFrame(baris)
tabel.index = p["label"]
st.table(tabel.T)

# Grafik: nilai tiap spesifikasi dibanding yang tertinggi (0-100%)
st.subheader("Perbandingan relatif")
metrik = {
    "price_idr": "Harga",
    "ram": "RAM",
    "primary_rear_camera": "Kamera",
    "battery_capacity": "Baterai",
}
rel = p[list(metrik)] / p[list(metrik)].max() * 100
rel.index = p["label"]
rel = rel.rename(columns=metrik).reset_index().melt(
    id_vars="label", var_name="Spesifikasi", value_name="Persen dari tertinggi")
st.plotly_chart(
    px.bar(rel, x="Spesifikasi", y="Persen dari tertinggi", color="label", barmode="group"),
    width="stretch",
)
st.caption("Bar tertinggi = 100%. Untuk harga, bar lebih rendah berarti lebih murah.")