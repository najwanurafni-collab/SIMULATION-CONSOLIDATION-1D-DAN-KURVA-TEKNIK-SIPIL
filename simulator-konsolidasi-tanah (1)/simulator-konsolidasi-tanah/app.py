"""1D Multi-Soil Consolidation Simulator - versi Streamlit."""
import time

import matplotlib.pyplot as plt
import streamlit as st

from calc import hitung_tanah, status_konsolidasi, validasi
from data import SOIL_DATA, SOIL_LABELS
from interpretasi import interpretasi
from plots import buat_figure

st.set_page_config(page_title="Simulator Konsolidasi Tanah 1D", page_icon="🏗️", layout="wide")

# ---------- Header ----------
st.markdown(
    """
    <div style="background:linear-gradient(135deg,#174A72,#2878B8);color:white;
                padding:18px;border-radius:12px;text-align:center;
                box-shadow:0 4px 6px rgba(0,0,0,0.15);margin-bottom:15px;">
        <h2 style="margin:0;color:white;">1D MULTI-SOIL CONSOLIDATION SIMULATOR</h2>
        <p style="margin:5px 0 0 0;">Interactive Soil Mechanics App | Blue Ocean Edition</p>
    </div>
    """,
    unsafe_allow_html=True,
)


# ---------- State & parameter bawaan ----------
def muat_default():
    d = SOIL_DATA[SOIL_LABELS[st.session_state["label_tanah"]]]
    st.session_state["e0"] = d["e0"]
    st.session_state["Cc"] = d["Cc"] if d["Cc"] is not None else 0.30
    st.session_state["Cv"] = d["Cv"] if d["Cv"] is not None else 0.50
    st.session_state["Es"] = d["Es"] if d["Es"] is not None else 20000.0
    st.session_state["nu"] = d["nu"] if d["nu"] is not None else 0.30
    st.session_state["Ca"] = d["Ca"]


if "label_tanah" not in st.session_state:
    st.session_state["label_tanah"] = list(SOIL_LABELS)[0]
    muat_default()

# Streamlit menghapus state milik widget yang tidak ditampilkan (mis. e0 saat Pasir).
# Menulis ulang nilainya tiap run membuat key tersebut tetap ada.
for _k in ("e0", "Cc", "Cv", "Es", "nu", "Ca"):
    st.session_state[_k] = st.session_state[_k]

# ---------- Sidebar: input ----------
with st.sidebar:
    st.header("Parameter")
    st.selectbox("Jenis Tanah", list(SOIL_LABELS), key="label_tanah", on_change=muat_default)
    jenis = SOIL_LABELS[st.session_state["label_tanah"]]

    st.subheader("Parameter Umum")
    H = st.number_input("H - tebal lapisan (m)", value=4.0, step=0.5, format="%.2f")
    sigma0 = st.number_input("σ0' (kPa)", value=100.0, step=10.0, format="%.2f")
    ds = st.number_input("Δσ (kPa)", value=50.0, step=10.0, format="%.2f")
    izin_cm = st.number_input(
        "Batas penurunan izin (cm)", min_value=0.1, value=15.0, step=1.0,
        help="SNI 8460:2017 untuk bangunan tinggi: < 15 cm + b/600 (b = lebar, cm). "
             "Sesuaikan dengan toleransi struktur Anda.",
    )

    st.subheader(f"Parameter Tanah {jenis}")
    if jenis == "Pasir":
        st.number_input("Es (kPa)", key="Es", step=1000.0, format="%.1f")
        st.number_input("ν", key="nu", step=0.05, format="%.2f")
        st.caption("Model: penurunan elastis 1D. e0, Cc, dan Cv tidak digunakan.")
    else:
        st.number_input("e0", key="e0", step=0.05, format="%.2f")
        st.number_input("Cc", key="Cc", step=0.05, format="%.2f")
        st.number_input("Cv (m²/tahun)", key="Cv", step=0.05, format="%.2f")
        if jenis == "Organik":
            st.number_input("Cα", key="Ca", step=0.01, format="%.3f")
            st.caption("Model: konsolidasi primer + sekunder.")
        else:
            st.caption("Model: konsolidasi Terzaghi 1D.")

e0, Cc, Cv = st.session_state["e0"], st.session_state["Cc"], st.session_state["Cv"]
Es, nu, Ca = st.session_state["Es"], st.session_state["nu"], st.session_state["Ca"]

# ---------- Kontrol waktu ----------
col_slider, col_play = st.columns([5, 1])
with col_slider:
    waktu_slider = st.slider("Waktu (tahun)", 0, 30, 0, 1)
with col_play:
    st.write("")
    putar = st.button("▶ Putar animasi", use_container_width=True)

error = validasi(jenis, H, e0, Cc, sigma0, ds, Cv, Es, nu, Ca)
if error:
    st.error(f"PERINGATAN: {error}")
    st.stop()

area = st.empty()


def tampilkan(waktu):
    hasil = hitung_tanah(jenis, H, e0, Cc, sigma0, ds, Cv, Es, nu, Ca, float(waktu))
    with area.container():
        fig = buat_figure(jenis, H, e0, Cc, sigma0, ds, Cv, Es, nu, Ca, float(waktu), hasil)
        st.pyplot(fig)
        plt.close(fig)

        st.subheader("Ringkasan Hasil Simulasi")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Waktu simulasi", f"{waktu:.2f} tahun")
        c2.metric("Penurunan saat ini", f"{hasil['St']*100:.2f} cm")
        c3.metric("Penurunan primer maks.", f"{hasil['Sc']*100:.2f} cm")
        if hasil["U"] is not None:
            c4.metric("Derajat konsolidasi (U)", f"{hasil['U']*100:.2f} %")
            d1, d2, d3 = st.columns(3)
            d1.metric("Faktor waktu (Tv)", f"{hasil['Tv']:.4f}")
            d2.metric("Waktu U90%", f"{hasil['t90']:.2f} tahun")
            d3.metric("Waktu U99%", f"{hasil['t99']:.2f} tahun")
        else:
            c4.metric("Derajat konsolidasi (U)", "Tidak dihitung")
        if jenis == "Organik":
            st.metric("Penurunan sekunder saat ini", f"{hasil['St_secondary']*100:.2f} cm")

        st.caption(
            f"Jenis: {jenis} | Model: {SOIL_DATA[jenis]['model']} | "
            f"Drainase: double drainage (Hdr = H/2)"
        )
        st.info(f"STATUS: {status_konsolidasi(jenis, hasil)}")

        info = interpretasi(jenis, H, e0, Cc, sigma0, ds, Cv, Ca, waktu, hasil, izin_cm)
        st.subheader("Penjelasan Hasil")
        getattr(st, info["level"])(info["kesimpulan"])
        st.markdown("\n".join(f"- {x}" for x in info["penjelasan"]))
        st.subheader("Yang Perlu Dilakukan Civil Engineer")
        st.markdown("\n".join(f"- {x}" for x in info["tindakan"]))
        st.caption("Rekomendasi awal untuk pembelajaran (model 1D, lempung dianggap normally "
                   "consolidated). Desain nyata perlu data penyelidikan tanah dan cek oleh ahli geoteknik.")


if putar:
    for t in range(0, 31):
        tampilkan(t)
        time.sleep(0.15)
else:
    tampilkan(waktu_slider)
