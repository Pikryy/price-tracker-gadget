import streamlit as st
from utils.loader import load_data
from utils.chatbot import reply, GREETING

st.set_page_config(page_title="Chatbot", page_icon="🤖", layout="wide")
st.title("🤖 Asisten Rekomendasi Gadget")
st.caption("Jawaban berdasarkan dataset, bukan karangan. Hanya membahas HP dan gadget.")

df = load_data()

if "chat" not in st.session_state:
    st.session_state.chat = [{"role": "assistant", "content": GREETING, "table": None}]
if "pending" not in st.session_state:
    st.session_state.pending = None


def kirim(q):
    st.session_state.pending = q


with st.sidebar:
    if st.button("🗑️ Hapus percakapan"):
        st.session_state.chat = [{"role": "assistant", "content": GREETING, "table": None}]
        st.rerun()

CEPAT = [
    "HP gaming di bawah 4 juta",
    "Kamera terbaik budget 5 juta",
    "HP baterai 6000 mAh fast charging",
    "Apa itu skor AnTuTu?",
    "Apa bedanya RAM 8GB dan 12GB?",
]
cols = st.columns(len(CEPAT))
for c, q in zip(cols, CEPAT):
    c.button(q, on_click=kirim, args=(q,), width="stretch")


def tampilkan_tabel(t):
    if t is not None:
        cfg = {"Harga (Rp)": st.column_config.NumberColumn(format="Rp %d")} if "Harga (Rp)" in t.columns else {}
        st.dataframe(t, width="stretch", column_config=cfg)


for msg in st.session_state.chat:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        tampilkan_tabel(msg["table"])

prompt = st.chat_input("Tanya soal HP, misalnya: HP kuliah di bawah 3 juta")
if st.session_state.pending:
    prompt, st.session_state.pending = st.session_state.pending, None

if prompt:
    st.session_state.chat.append({"role": "user", "content": prompt, "table": None})
    with st.chat_message("user"):
        st.markdown(prompt)
    teks, tabel = reply(prompt, df)
    st.session_state.chat.append({"role": "assistant", "content": teks, "table": tabel})
    with st.chat_message("assistant"):
        st.markdown(teks)
        tampilkan_tabel(tabel)