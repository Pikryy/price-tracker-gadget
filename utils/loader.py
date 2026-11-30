import pandas as pd
import streamlit as st
from utils.scoring import add_scores, TIER_ORDER  # noqa: F401


@st.cache_data
def load_data(path="data/clean_gadget.csv"):
    return add_scores(pd.read_csv(path))


def rupiah(x):
    return "Rp " + f"{x:,.0f}".replace(",", ".")