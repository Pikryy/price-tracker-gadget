import streamlit as st
from utils.loader import load_data, rupiah, TIER_ORDER

st.set_page_config(page_title="Cari Gadget", page_icon="🔍", layout="wide")
st.title("🔍 Cari Gadget")

df = load_data()

# ---------- Sidebar filter ----------
with st.sidebar:
    st.header("Filter")
    kata = st.text_input("Kata kunci nama")
    brands = st.multiselect("Merek", sorted(df["brand"].unique()))
    tiers = st.multiselect("Segmen harga", TIER_ORDER)
    chips = st.multiselect("Merek chipset", sorted(df["processor_brand"].unique()))

    p_min = int(df["price_idr"].min() // 1e6)
    p_max = int(df["price_idr"].max() // 1e6) + 1
    harga = st.slider("Rentang harga (juta Rp)", p_min, p_max, (p_min, p_max))

    rams = st.multiselect("RAM (GB)", sorted(df["ram"].unique()))
    storages = st.multiselect("Storage (GB)", sorted(df["storage"].unique()))
    kamera_min = st.slider("Kamera belakang minimal (MP)", 0, 200, 0)
    baterai_min = st.slider("Baterai minimal (mAh)", 0, 10000, 0, step=500)
    fast = st.checkbox("Hanya yang ada fast charging")

    urut = st.selectbox("Urutkan", [
        "Harga termurah", "Harga termahal", "Skor AnTuTu tertinggi",
        "Baterai terbesar", "Kamera tertinggi",
    ])

# ---------- Terapkan filter ----------
m = df["price_idr"].between(harga[0] * 1e6, harga[1] * 1e6)
if kata:
    m &= df["nama"].str.contains(kata, case=False, na=False)
if brands:
    m &= df["brand"].isin(brands)
if tiers:
    m &= df["price_tier"].isin(tiers)
if chips:
    m &= df["processor_brand"].isin(chips)
if rams:
    m &= df["ram"].isin(rams)
if storages:
    m &= df["storage"].isin(storages)
m &= df["primary_rear_camera"] >= kamera_min
m &= df["battery_capacity"] >= baterai_min
if fast:
    m &= df["is_fast_charging"] == 1

hasil = df[m]

kolom_urut = {
    "Harga termurah": ("price_idr", True),
    "Harga termahal": ("price_idr", False),
    "Skor AnTuTu tertinggi": ("antutu_score", False),
    "Baterai terbesar": ("battery_capacity", False),
    "Kamera tertinggi": ("primary_rear_camera", False),
}
kol, asc = kolom_urut[urut]
hasil = hasil.sort_values(kol, ascending=asc, na_position="last").reset_index(drop=True)

# ---------- Tabel hasil ----------
st.write(f"Ditemukan **{len(hasil):,}** gadget dari {len(df):,}.")

tampil = hasil[[
    "nama", "brand", "price_idr", "price_tier", "processor", "ram", "storage",
    "primary_rear_camera", "battery_capacity", "charging_watt", "antutu_score",
]].rename(columns={
    "nama": "Nama", "brand": "Merek", "price_idr": "Harga (Rp)", "price_tier": "Segmen",
    "processor": "Chipset", "ram": "RAM (GB)", "storage": "Storage (GB)",
    "primary_rear_camera": "Kamera (MP)", "battery_capacity": "Baterai (mAh)",
    "charging_watt": "Charging (W)", "antutu_score": "AnTuTu",
})

st.dataframe(
    tampil,
    width="stretch",
    height=400,
    column_config={"Harga (Rp)": st.column_config.NumberColumn(format="Rp %d")},
)

st.download_button(
    "⬇️ Download hasil filter (CSV)",
    data=hasil.to_csv(index=False).encode("utf-8"),
    file_name="hasil_filter_gadget.csv",
    mime="text/csv",
    disabled=hasil.empty,
)

# ---------- Detail produk ----------
st.divider()
st.subheader("📄 Detail Produk")

if hasil.empty:
    st.warning("Tidak ada hasil. Coba longgarkan filter (rentang harga atau RAM).")
else:
    idx = st.selectbox(
        "Pilih gadget untuk dilihat detailnya",
        hasil.index,
        format_func=lambda i: hasil.loc[i, "nama"],
    )
    g = hasil.loc[idx]

    st.markdown(f"### {g['nama']}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Harga", rupiah(g["price_idr"]))
    c2.metric("Segmen", g["price_tier"])
    c3.metric("RAM / Storage", f"{g['ram']:g} / {g['storage']:g} GB")
    c4.metric("AnTuTu", "-" if str(g["antutu_score"]) == "nan" else f"{g['antutu_score']:,.0f}")

    spek = {
        "Merek": g["brand"],
        "Chipset": f"{g['processor']} ({g['processor_brand']})",
        "Kamera belakang": f"{g['primary_rear_camera']:g} MP ({g['camera_count']:g} kamera)",
        "Kamera depan": f"{g['front_camera']:g} MP",
        "Baterai": f"{g['battery_capacity']:g} mAh",
        "Fast charging": f"{g['charging_watt']:g} W" if g["is_fast_charging"] == 1 else "Tidak ada info",
        "Layar": f"{g['display_type']}, {g['display_size']:g} inci",
        "Harga asli": f"₹{g['price_inr']:,.0f}",
    }
    st.table(spek.items())