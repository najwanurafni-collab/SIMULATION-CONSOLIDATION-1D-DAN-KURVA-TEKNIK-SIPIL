"""Grafik matplotlib untuk simulator."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from calc import hitung_air, hitung_tanah
from data import (BLUE, DARK_BLUE, LIGHT_BLUE, MEDIUM_BLUE, NAVY, PALE_BLUE,
                   SOFT_BLUE, SOIL_COLORS, STEEL_BLUE)

plt.rcParams.update({
    "figure.facecolor": LIGHT_BLUE,
    "axes.facecolor": PALE_BLUE,
    "font.family": "DejaVu Sans",
    "text.color": NAVY,
    "axes.labelcolor": NAVY,
    "xtick.color": NAVY,
    "ytick.color": NAVY,
    "axes.edgecolor": STEEL_BLUE,
})


def grafik_tanah(ax, St, H, jenis):
    warna = SOIL_COLORS[jenis]
    sisa = max(H - St, 0)
    ax.add_patch(Rectangle((0.2, 0), 1.1, H, facecolor=SOFT_BLUE, edgecolor=NAVY, linewidth=1.5))
    ax.add_patch(Rectangle((2.0, 0), 1.1, sisa, facecolor=warna, edgecolor=NAVY, linewidth=1.5))
    ax.add_patch(Rectangle((0.2, -0.15), 2.9, 0.15, facecolor=NAVY, edgecolor=NAVY))
    ax.add_patch(Rectangle((2.0, sisa), 1.1, 0.20, facecolor=STEEL_BLUE, edgecolor=NAVY))
    ax.add_patch(Rectangle((2.22, sisa + 0.20), 0.66, 0.85, facecolor=BLUE, edgecolor=NAVY))
    ax.plot([2.15, 2.55, 2.95], [sisa + 1.05, sisa + 1.35, sisa + 1.05], color=NAVY, linewidth=2)
    ax.annotate("", xy=(1.65, sisa), xytext=(1.65, H),
                arrowprops=dict(arrowstyle="<->", color=BLUE, linewidth=2))
    ax.text(0.75, -0.48, "SEBELUM", ha="center", fontweight="bold")
    ax.text(2.55, -0.48, "SESUDAH", ha="center", fontweight="bold")
    ax.text(0.5, 0.95, f"Penurunan: {St*100:.2f} cm", transform=ax.transAxes,
            color=BLUE, fontweight="bold")
    ax.set_title(f"01 | VISUALISASI TANAH {jenis.upper()}", color=DARK_BLUE, fontweight="bold")
    ax.set_xlim(0, 3.5)
    ax.set_ylim(-0.7, H + 1.8)
    ax.set_ylabel("Ketinggian / Kedalaman (m)")
    ax.grid(alpha=0.2)


def grafik_air(ax, jenis, H, ds, Cv, waktu):
    ax.set_title("02 | TEKANAN AIR PORI", color=DARK_BLUE, fontweight="bold")
    if jenis == "Pasir":
        ax.text(0.5, 0.5,
                "PASIR\n\nRespons diasumsikan drained.\nTidak dimodelkan dengan\n"
                "persamaan konsolidasi Terzaghi.",
                ha="center", va="center", transform=ax.transAxes,
                color=DARK_BLUE, fontsize=10)
        ax.set_xlabel("Tekanan air pori")
        ax.set_ylabel("Kedalaman (m)")
        ax.set_ylim(H, 0)
        ax.grid(alpha=0.2)
        return

    Hdr = H / 2
    z = np.linspace(0, 1, 150)
    kedalaman = z * Hdr
    Tv = Cv * waktu / Hdr**2
    tekanan = hitung_air(z, Tv) * ds

    ax.fill_betweenx(kedalaman, 0, tekanan, color=SOFT_BLUE, alpha=0.8)
    ax.plot(tekanan, kedalaman, color=BLUE, linewidth=2.5, label="Tekanan saat ini")
    ax.axvline(ds, color=NAVY, linestyle="--", label="Tekanan awal")
    ax.set_xlabel("Tekanan air pori (kPa)")
    ax.set_ylabel("Jarak dari batas drainase (m)")
    ax.set_xlim(0, max(ds * 1.15, 10))
    ax.set_ylim(Hdr, 0)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.2)


def grafik_konsolidasi(ax, jenis, H, sigma0, ds, e0, Cc, Cv, Es, nu, Ca, waktu, hasil):
    t = np.linspace(0, 30, 300)
    penurunan = [
        hitung_tanah(jenis, H, e0, Cc, sigma0, ds, Cv, Es, nu, Ca, ti)["St"] * 100
        for ti in t
    ]
    warna = SOIL_COLORS[jenis]
    ax.plot(t, penurunan, color=warna, linewidth=3, label="Progres Penurunan")
    ax.fill_between(t, 0, penurunan, color=SOFT_BLUE, alpha=0.5)
    ax.axhline(hasil["Sc"] * 100, color=DARK_BLUE, linestyle="--", label="Penurunan Primer Maks")
    if hasil["t90"] is not None:
        ax.axvline(hasil["t90"], color=STEEL_BLUE, linestyle=":", linewidth=2,
                   label=f"U90% ({hasil['t90']:.2f} thn)")
    ax.plot(waktu, hasil["St"] * 100, "o", color=NAVY, markersize=9, label="Waktu Saat Ini")
    ax.set_title("03 | KURVA PENURUNAN", color=DARK_BLUE, fontweight="bold")
    ax.set_xlabel("Waktu (tahun)")
    ax.set_ylabel("Penurunan (cm)")
    ax.set_xlim(0, 30)
    ax.set_ylim(-0.5, max(max(penurunan) * 1.2, 1))
    ax.legend(fontsize=8)
    ax.grid(alpha=0.2)


def buat_figure(jenis, H, e0, Cc, sigma0, ds, Cv, Es, nu, Ca, waktu, hasil):
    fig, ax = plt.subplots(1, 3, figsize=(17, 6), gridspec_kw={"width_ratios": [1, 1, 1.4]})
    grafik_tanah(ax[0], hasil["St"], H, jenis)
    grafik_air(ax[1], jenis, H, ds, Cv, waktu)
    grafik_konsolidasi(ax[2], jenis, H, sigma0, ds, e0, Cc, Cv, Es, nu, Ca, waktu, hasil)
    fig.suptitle(f"1D SOIL CONSOLIDATION SIMULATOR | {jenis.upper()}",
                 fontsize=14, fontweight="bold", color=NAVY)
    fig.tight_layout()
    return fig
