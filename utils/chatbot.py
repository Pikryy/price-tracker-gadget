import re
import pandas as pd
from utils.scoring import norm

# ---------- kamus ----------
GLOSSARY = [
    (["antutu"], "**AnTuTu** adalah aplikasi benchmark yang mengukur performa HP (CPU, GPU, memori). "
                 "Makin tinggi skornya, makin kencang HP-nya. Skor di atas 800 ribu biasanya sudah mulus untuk game berat."),
    (["mah", "baterai"], "**mAh** adalah kapasitas baterai. Makin besar, makin tahan lama. "
                         "Sekitar 5000 mAh sudah awet untuk pemakaian seharian."),
    (["fast charging", "charging", "cas"], "**Fast charging** adalah pengisian daya cepat. Angka watt (W) menunjukkan kecepatannya: "
                                           "makin besar W, makin cepat penuh."),
    (["chipset", "processor", "prosesor"], "**Chipset/prosesor** adalah otak HP. Snapdragon, MediaTek Dimensity, dan Apple A-series "
                                           "adalah beberapa merek utama. Yang lebih baru dan di segmen lebih tinggi umumnya lebih kencang."),
    (["amoled", "layar", "display"], "**AMOLED** adalah jenis layar dengan warna pekat dan hitam yang dalam, biasanya lebih hemat daya "
                                     "dibanding LCD/IPS pada tampilan gelap."),
    (["storage", "memori internal", "rom"], "**Storage** adalah ruang simpan permanen (foto, aplikasi, file). "
                                            "128 GB cukup untuk kebanyakan orang, 256 GB ke atas untuk yang banyak simpan video."),
    (["ram"], "**RAM** adalah memori kerja untuk menjalankan banyak aplikasi sekaligus. "
              "RAM 8 GB cukup lega untuk multitasking dan game ringan-menengah. "
              "RAM 12 GB memberi ruang lebih untuk multitasking berat dan game besar, tapi selisihnya baru terasa kalau sering membuka banyak aplikasi."),
    (["segmen", "tier"], "**Segmen harga** (Budget, Mid, High, Ultra-Premium) adalah pengelompokan dari dataset berdasarkan rentang harga."),
]

NEEDS = {
    "gaming":  (["gaming", "game", "main game", "ml", "pubg", "genshin", "kencang"], "skor_gaming", "gaming"),
    "kamera":  (["kamera", "foto", "fotografi", "selfie", "vlog", "camera"], "skor_kamera", "kamera"),
    "baterai": (["baterai", "awet", "tahan lama", "batre", "battery"], "skor_baterai", "baterai awet"),
    "umum":    (["kuliah", "kerja", "sehari hari", "harian", "pelajar", "serbaguna", "seimbang"], "skor_umum", "serbaguna"),
    "value":   (["hemat", "value", "worth", "sebanding", "murah"], "skor_value", "value for money"),
}

GADGET_KW = ["hp", "handphone", "smartphone", "ponsel", "gadget", "ram", "storage", "kamera", "baterai",
             "chipset", "processor", "prosesor", "antutu", "layar", "fast charging", "android", "spek", "spesifikasi"]
COMPARE_KW = ["bandingkan", "banding", "vs", "versus", "beda", "bedanya"]
PRICE_KW = ["harga", "berapa", "spek", "spesifikasi", "detail"]
EXPLAIN_KW = ["apa itu", "apa bedanya", "arti", "maksud", "jelaskan", "penjelasan", "apa sih", "beda"]
GREET_KW = ["halo", "hai", "hi", "hello", "selamat pagi", "selamat siang", "selamat sore", "selamat malam", "p"]
STOP = set("harga berapa hp spek spesifikasi detail bandingkan banding versus vs dan sama dengan apa "
           "bedanya beda yang di dari ke untuk dong ya kak tolong lebih bagus mana antara itu".split())

GREETING = ("Halo! Saya asisten rekomendasi gadget. Saya bisa:\n"
            "- merekomendasikan HP sesuai budget dan kebutuhan\n"
            "- mengecek harga dan spesifikasi model tertentu\n"
            "- membandingkan 2 HP\n"
            "- menjelaskan istilah (RAM, AnTuTu, mAh, dll.)\n\n"
            "Coba ketik: *HP gaming di bawah 4 juta*")
DECLINE = ("Maaf, saya hanya bisa membantu soal HP dan gadget. "
           "Mau cari HP berdasarkan budget atau kebutuhan (gaming, kamera, baterai)?")
CLARIFY = ("Boleh saya tahu lebih detail? Berapa budgetnya dan untuk keperluan apa "
           "(gaming, kamera, baterai awet, kuliah/kerja)? Contoh: *HP kamera bagus di bawah 5 juta*")


def rp(x):
    return "Rp " + f"{x:,.0f}".replace(",", ".")


def has_kw(tn, kws):
    s = f" {tn} "
    return any(f" {norm(k)} " in s for k in kws)


# ---------- ekstraksi parameter ----------
def parse_budget(t):
    val = None
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:juta|jt)\b", t)
    if m:
        val = float(m.group(1).replace(",", ".")) * 1e6
    else:
        m = re.search(r"rp\.?\s*(\d[\d.]*)", t) or re.search(r"\b(\d{1,3}(?:\.\d{3}){2,})\b", t)
        if m:
            val = float(m.group(1).rstrip(".").replace(".", ""))
    if val is None:
        return None
    if re.search(r"di ?atas|minimal|lebih dari|>", t):
        return (val, None)
    if re.search(r"sekitar|kisaran|kira-kira|around", t):
        return (val * 0.8, val * 1.2)
    return (None, val)


def parse_specs(t):
    def first(*pats):
        for p in pats:
            m = re.search(p, t)
            if m:
                return float(m.group(1))
        return None

    return {
        "ram": first(r"ram\s*(\d+)", r"(\d+)\s*gb\s*ram"),
        "storage": first(r"(?:storage|memori|internal|rom)\s*(\d+)", r"(\d+)\s*gb\s*(?:storage|memori|internal)"),
        "battery": first(r"(\d{4,5})\s*mah"),
        "fast": bool(re.search(r"fast ?charg|cas cepat|charging cepat", t)),
    }


def find_brands(tn, df):
    s = f" {tn} "
    return [b for b in df["brand_norm"].unique() if len(b) > 1 and f" {b} " in s]


def find_chips(tn, df, brands):
    s = f" {tn} "
    return [c for c in df["chip_norm"].unique()
            if c not in ("unknown", "") and c not in brands and f" {c} " in s]


def detect_need(tn):
    for _, (kws, col, label) in NEEDS.items():
        if has_kw(tn, kws):
            return col, label
    return None


# ---------- pencarian model ----------
def find_models(tn, df):
    s = f" {tn} "
    found = [m for m in df["model_norm"].unique() if len(m) >= 3 and f" {m} " in s]
    found.sort(key=len, reverse=True)
    kept = []
    for m in found:
        if not any(m in k for k in kept):
            kept.append(m)
    return kept


def fuzzy_model(fragment, df):
    toks = [w for w in fragment.split() if w not in STOP]
    if not toks or (len(toks) < 2 and not any(c.isdigit() for c in toks[0])):
        return None
    mask = pd.Series(True, index=df.index)
    for w in toks:
        mask &= df["model_norm"].str.contains(rf"\b{re.escape(w)}\b", regex=True)
    cands = df.loc[mask, "model_norm"].unique()
    return min(cands, key=len) if len(cands) else None


def resolve_models(tn, df):
    models = find_models(tn, df)
    if len(models) < 2 and has_kw(tn, COMPARE_KW + PRICE_KW):
        for part in re.split(r"\b(?:dan|vs|versus|sama|dengan)\b", tn):
            m = fuzzy_model(part.strip(), df)
            if m and m not in models:
                models.append(m)
    return models


# ---------- tabel & jawaban ----------
def _tabel(rows):
    t = rows[["nama", "price_idr", "ram", "storage", "processor", "primary_rear_camera",
              "battery_capacity", "charging_watt", "antutu_score"]].copy()
    t.columns = ["Nama", "Harga (Rp)", "RAM (GB)", "Storage (GB)", "Chipset",
                 "Kamera (MP)", "Baterai (mAh)", "Charging (W)", "AnTuTu"]
    return t.reset_index(drop=True)


def _ringkas(r):
    antutu = "-" if pd.isna(r["antutu_score"]) else f"{r['antutu_score']:,.0f}"
    return (f"RAM {r['ram']:g} GB, storage {r['storage']:g} GB, {r['processor']}, "
            f"kamera {r['primary_rear_camera']:g} MP, baterai {r['battery_capacity']:g} mAh, AnTuTu {antutu}")


def info_model(m, df):
    rows = df[df["model_norm"] == m].sort_values("price_idr").head(4)
    nama = rows.iloc[0]["model"]
    teks = f"**{nama}** tersedia dalam {len(rows)} varian di data:\n"
    for _, r in rows.iterrows():
        teks += f"- {r['nama']}: **{rp(r['price_idr'])}** ({r['price_tier']}). {_ringkas(r)}\n"
    teks += "\n*Harga dari dataset (konversi ₹ ke Rp), bukan harga pasar terkini.*"
    return teks, _tabel(rows)


def compare(models, df):
    rows = pd.concat([df[df["model_norm"] == m].sort_values("price_idr").head(1) for m in models[:3]])
    rows = rows.reset_index(drop=True)
    tabel = pd.DataFrame({
        r["nama"]: {
            "Harga": rp(r["price_idr"]), "Chipset": r["processor"],
            "RAM / Storage": f"{r['ram']:g} / {r['storage']:g} GB",
            "Kamera belakang": f"{r['primary_rear_camera']:g} MP",
            "Baterai": f"{r['battery_capacity']:g} mAh",
            "Charging": f"{r['charging_watt']:g} W",
            "Skor performa": r["skor_gaming"], "Skor kamera": r["skor_kamera"],
            "Skor baterai": r["skor_baterai"], "Skor value": r["skor_value"],
        } for _, r in rows.iterrows()
    })
    unggul = lambda col: rows.loc[rows[col].idxmax(), "nama"]
    teks = ("Perbandingan (varian termurah tiap model):\n"
            f"- Performa: **{unggul('skor_gaming')}**\n"
            f"- Kamera: **{unggul('skor_kamera')}**\n"
            f"- Baterai: **{unggul('skor_baterai')}**\n"
            f"- Paling hemat (value): **{unggul('skor_value')}**\n"
            f"- Termurah: **{rows.loc[rows['price_idr'].idxmin(), 'nama']}**")
    return teks, tabel


def recommend(df, budget, specs, brands, chips, need):
    lo, hi = budget if budget else (None, None)

    def saring(pakai_harga=True):
        m = pd.Series(True, index=df.index)
        if pakai_harga and lo:
            m &= df["price_idr"] >= lo
        if pakai_harga and hi:
            m &= df["price_idr"] <= hi
        if specs["ram"]:
            m &= df["ram"] >= specs["ram"]
        if specs["storage"]:
            m &= df["storage"] >= specs["storage"]
        if specs["battery"]:
            m &= df["battery_capacity"] >= specs["battery"]
        if specs["fast"]:
            m &= df["is_fast_charging"] == 1
        if brands:
            m &= df["brand_norm"].isin(brands)
        if chips:
            m &= df["chip_norm"].isin(chips)
        return df[m]

    hasil = saring()
    kriteria = []
    if hi:
        kriteria.append(f"maks {rp(hi)}")
    if lo:
        kriteria.append(f"min {rp(lo)}")
    if specs["ram"]:
        kriteria.append(f"RAM ≥ {specs['ram']:g} GB")
    if specs["storage"]:
        kriteria.append(f"storage ≥ {specs['storage']:g} GB")
    if specs["battery"]:
        kriteria.append(f"baterai ≥ {specs['battery']:g} mAh")
    if specs["fast"]:
        kriteria.append("fast charging")
    if brands:
        kriteria.append("merek " + ", ".join(brands))
    krit = f" ({'; '.join(kriteria)})" if kriteria else ""

    if hasil.empty:
        saran = "Tidak ada HP yang cocok dengan kriteria itu."
        longgar = saring(pakai_harga=False)
        if (lo or hi) and not longgar.empty:
            saran += f" Dengan syarat lain yang sama, harga termurah adalah **{rp(longgar['price_idr'].min())}**. Coba naikkan budget."
        else:
            saran += " Coba kurangi syarat (RAM, storage, atau merek)."
        return saran, None

    col, label = need if need else ("skor_value", "value for money")
    top = hasil.sort_values(col, ascending=False).drop_duplicates("model").head(3)
    teks = f"Rekomendasi untuk kebutuhan **{label}**{krit}, dari {len(hasil):,} HP yang cocok:\n"
    for i, (_, r) in enumerate(top.iterrows(), 1):
        teks += f"{i}. **{r['nama']}**: {rp(r['price_idr'])}. {_ringkas(r)}. Skor {label}: {r[col]:.0f}/100\n"
    if col == "skor_gaming" and top["gaming_estimasi"].any():
        teks += "\n*Sebagian skor gaming diperkirakan dari RAM dan segmen harga karena data AnTuTu kosong.*"
    return teks, _tabel(top)


# ---------- fungsi utama ----------
def reply(text, df):
    """Mengembalikan (teks_jawaban, tabel_atau_None)."""
    t = text.lower().strip()
    tn = norm(t)
    if not tn:
        return "Ketik pertanyaanmu ya.", None
    if len(tn.split()) <= 3 and has_kw(tn, GREET_KW):
        return GREETING, None

    models = resolve_models(tn, df)
    budget, specs = parse_budget(t), parse_specs(t)
    brands = find_brands(tn, df)
    chips = find_chips(tn, df, brands)
    need = detect_need(tn)

    if len(models) >= 2 and has_kw(tn, COMPARE_KW):
        return compare(models, df)
    if has_kw(tn, EXPLAIN_KW) and not models:
        for kws, jawaban in GLOSSARY:
            if has_kw(tn, kws):
                return jawaban, None
    if models:
        return info_model(models[0], df)

    ada_spek = any([specs["ram"], specs["storage"], specs["battery"], specs["fast"]])
    in_topic = has_kw(tn, GADGET_KW) or brands or chips or ada_spek or (need and need[1] != "value")
    if not in_topic:
        return DECLINE, None
    if not (budget or ada_spek or brands or chips or need):
        return CLARIFY, None
    return recommend(df, budget, specs, brands, chips, need)