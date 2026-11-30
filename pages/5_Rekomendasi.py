import plotly.express as px
import streamlit as st
from utils.loader import load_data, rupiah

st.set_page_config(page_title="Rekomendasi", page_icon="🎯", layout="wide")
st.title("🎯 Rekomendasi Berdasarkan Kebutuhan")

df = load_data()
KEB = {
    "Gaming": "skor_gaming",
    "Kamera": "skor_kamera",
    "Baterai awet": "skor_baterai",
    "Serbaguna (kuliah/kerja)": "skor_umum",
    "Hemat (value for money)": "skor_value",
}

c1, c2 = st.columns(2)
keb = c1.selectbox("Kebutuhan utama", list(KEB))
maks = int(df["price_idr"].max() // 1e6) + 1
budget = c2.slider("Budget maksimum (juta Rp)", 1, maks, 5)

with st.expander("Filter tambahan"):
    brands = st.multiselect("Merek", sorted(df["brand"].unique()))
    ram_min = st.selectbox("RAM minimal (GB)", [0, 4, 6, 8, 12, 16])

kol = KEB[keb]
d = df[df["price_idr"] <= budget * 1e6]
if brands:
    d = d[d["brand"].isin(brands)]
d = d[d["ram"] >= ram_min]

if d.empty:
    st.warning("Tidak ada HP yang cocok. Naikkan budget atau longgarkan filter.")
    st.stop()

top = d.sort_values(kol, ascending=False).drop_duplicates("model").head(10).reset_index(drop=True)
st.subheader(f"Top {len(top)} untuk {keb.lower()} (maks Rp {budget} juta)")

fig = px.bar(top, x=kol, y="nama", orientation="h", hover_data=["price_idr"],
             labels={kol: "Skor (0-100)", "nama": "", "price_idr": "Harga (Rp)"})
fig.update_layout(yaxis={"categoryorder": "total ascending"})
st.plotly_chart(fig, width="stretch")

tampil = top[["nama", "price_idr", "ram", "storage", "processor",
              "primary_rear_camera", "battery_capacity", kol]].copy()
tampil.columns = ["Nama", "Harga (Rp)", "RAM", "Storage", "Chipset", "Kamera (MP)", "Baterai (mAh)", "Skor"]
st.dataframe(tampil, width="stretch",
             column_config={"Harga (Rp)": st.column_config.NumberColumn(format="Rp %d")})
st.caption("Skor adalah peringkat persentil dari spesifikasi dataset (rumus ada di README). "
           "Skor gaming HP tanpa data AnTuTu diperkirakan dari RAM dan segmen harga.")