import pandas as pd
import streamlit as st

TIER_ORDER = ["Budget Tier", "Mid Tier", "High Tier", "Ultra-Premium Tier"]

@st.cache_data
def load_data(path="data/clean_gadget.csv"):
    return pd.read_csv(path)

def rupiah(x):
    return "Rp " + f"{x:,.0f}".replace(",", ".")