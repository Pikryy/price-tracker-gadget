import re
import numpy as np
import pandas as pd

TIER_ORDER = ["Budget Tier", "Mid Tier", "High Tier", "Ultra-Premium Tier"]


def norm(s):
    """huruf kecil, simbol jadi spasi: 'vivo S2 5G' -> 'vivo s2 5g'"""
    return re.sub(r"[^a-z0-9]+", " ", str(s).lower()).strip()


def _pct(s):
    return s.rank(pct=True)  # 0-1, NaN tetap NaN


def add_scores(df):
    df = df.copy()
    ram_n = _pct(df["ram"])
    tier_n = df["price_tier"].map({t: i for i, t in enumerate(TIER_ORDER)}) / 3

    # Gaming: pakai AnTuTu kalau ada, kalau kosong diperkirakan dari RAM + segmen harga
    antutu_n = _pct(df["antutu_score"])
    gaming = np.where(antutu_n.notna(), 0.7 * antutu_n + 0.3 * ram_n, 0.5 * ram_n + 0.5 * tier_n)
    df["skor_gaming"] = (gaming * 100).round(1)
    df["gaming_estimasi"] = df["antutu_score"].isna()

    df["skor_kamera"] = ((0.6 * _pct(df["primary_rear_camera"])
                          + 0.2 * _pct(df["front_camera"])
                          + 0.2 * _pct(df["camera_count"])) * 100).round(1)

    df["skor_baterai"] = ((0.7 * _pct(df["battery_capacity"])
                           + 0.3 * _pct(df["charging_watt"])) * 100).round(1)

    df["skor_umum"] = ((df["skor_gaming"] + df["skor_kamera"] + df["skor_baterai"]) / 3).round(1)

    # Value for money
    value = df["skor_umum"] / np.sqrt(df["price_idr"] / 1e6)
    df["skor_value"] = (_pct(value) * 100).round(1)

    # kolom bantu untuk chatbot
    df["model_norm"] = df["model"].map(norm)
    df["brand_norm"] = df["brand"].map(norm)
    df["chip_norm"] = df["processor_brand"].map(norm)
    return df