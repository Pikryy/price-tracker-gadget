import pandas as pd
import pytest
from utils.scoring import add_scores
from utils.chatbot import reply, parse_budget


@pytest.fixture(scope="module")
def df():
    return add_scores(pd.read_csv("data/clean_gadget.csv"))


def test_budget():
    assert parse_budget("hp di bawah 3 juta") == (None, 3_000_000)
    assert parse_budget("hp di atas 5 jt") == (5_000_000, None)
    assert parse_budget("hp lucu") is None


def test_tolak_di_luar_tema(df):
    teks, tabel = reply("resep nasi goreng", df)
    assert "hp dan gadget" in teks.lower() and tabel is None


def test_tanya_balik(df):
    teks, _ = reply("rekomendasi hp dong", df)
    assert "budget" in teks.lower()


def test_rekomendasi_patuh_budget(df):
    _, tabel = reply("hp gaming di bawah 4 juta", df)
    assert tabel is not None and (tabel["Harga (Rp)"] <= 4_000_000).all()


def test_hasil_kosong(df):
    teks, tabel = reply("hp ram 16gb di bawah 500 ribu 1 juta", df)
    assert tabel is None or len(tabel) >= 0  # tidak boleh crash


def test_glossary(df):
    teks, _ = reply("apa itu antutu", df)
    assert "benchmark" in teks.lower()