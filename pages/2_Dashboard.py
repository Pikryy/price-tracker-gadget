import plotly.express as px
import streamlit as st
from utils.loader import load_data, TIER_ORDER

st.set_page_config(page_title="Dashboard", page_icon="📊", layout="wide")
st.title("📊 Dashboard")

df = load_data()

# Filter global dashboard
with st.sidebar:
    tiers = st.multiselect("Segmen harga", TIER_ORDER, default=TIER_ORDER)
df = df[df["price_tier"].isin(tiers)]

if df.empty:
    st.warning("Pilih minimal satu segmen.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Jumlah HP", f"{len(df):,}")
c2.metric("Jumlah merek", df["brand"].nunique())
c3.metric("Median harga", f"Rp {df['price_idr'].median() / 1e6:.1f} jt")
c4.metric("Median baterai", f"{df['battery_capacity'].median():,.0f} mAh")

# Baris 1
a, b = st.columns(2)
with a:
    top = df["brand"].value_counts().head(10).reset_index()
    top.columns = ["Merek", "Jumlah"]
    fig = px.bar(top, x="Jumlah", y="Merek", orientation="h", title="10 merek dengan model terbanyak")
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, width="stretch")
with b:
    tier = df["price_tier"].value_counts().reindex(TIER_ORDER).dropna().reset_index()
    tier.columns = ["Segmen", "Jumlah"]
    st.plotly_chart(px.pie(tier, names="Segmen", values="Jumlah", title="Distribusi segmen harga"),
                    width="stretch")

# Baris 2
a, b = st.columns(2)
with a:
    populer = df["brand"].value_counts().head(10).index
    rata = (df[df["brand"].isin(populer)].groupby("brand")["price_idr"].mean()
            .sort_values().reset_index())
    fig = px.bar(rata, x="price_idr", y="brand", orientation="h",
                 title="Harga rata-rata per merek (10 merek terbanyak)",
                 labels={"price_idr": "Harga rata-rata (Rp)", "brand": "Merek"})
    st.plotly_chart(fig, width="stretch")
with b:
    st.plotly_chart(
        px.histogram(df, x="price_idr", nbins=40, title="Distribusi harga",
                     labels={"price_idr": "Harga (Rp)"}),
        width="stretch",
    )

# Baris 3
a, b = st.columns(2)
with a:
    d = df.assign(ram_gb=df["ram"].astype(int).astype(str))
    urut = sorted(d["ram_gb"].unique(), key=int)
    st.plotly_chart(
        px.box(d, x="ram_gb", y="price_idr", category_orders={"ram_gb": urut},
               title="Hubungan RAM dengan harga",
               labels={"ram_gb": "RAM (GB)", "price_idr": "Harga (Rp)"}),
        width="stretch",
    )
with b:
    an = df.dropna(subset=["antutu_score"])
    st.plotly_chart(
        px.scatter(an, x="price_idr", y="antutu_score", color="price_tier",
                   hover_name="nama", opacity=0.6,
                   title=f"Harga vs skor AnTuTu ({len(an):,} HP yang punya skor)",
                   labels={"price_idr": "Harga (Rp)", "antutu_score": "AnTuTu"}),
        width="stretch",
    )

# Tabel merek dengan performa tertinggi
st.subheader("Merek dengan rata-rata AnTuTu tertinggi")
perf = (df.dropna(subset=["antutu_score"]).groupby("brand")
        .agg(rata_antutu=("antutu_score", "mean"), jumlah=("nama", "count"))
        .query("jumlah >= 5").sort_values("rata_antutu", ascending=False).head(10).round(0))
perf.columns = ["Rata-rata AnTuTu", "Jumlah model"]
st.dataframe(perf, width="stretch")
st.caption("Hanya merek dengan minimal 5 model yang punya skor AnTuTu.")