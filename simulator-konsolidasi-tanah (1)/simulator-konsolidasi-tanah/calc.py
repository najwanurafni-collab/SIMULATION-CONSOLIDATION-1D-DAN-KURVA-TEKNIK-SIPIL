"""Fungsi perhitungan konsolidasi (tanpa dependensi UI)."""
import numpy as np

_M = (2 * np.arange(100) + 1) * np.pi / 2


def hitung_Sc(H, e0, Cc, sigma0, ds):
    """Penurunan konsolidasi primer akhir (m)."""
    return H / (1 + e0) * Cc * np.log10((sigma0 + ds) / sigma0)


def hitung_U(Tv):
    """Derajat konsolidasi rata-rata (0-1)."""
    if Tv <= 0:
        return 0.0
    jumlah = np.sum(2 / _M**2 * np.exp(-(_M**2) * Tv))
    return float(np.clip(1 - jumlah, 0, 1))


def hitung_air(z, Tv):
    """Tekanan air pori berlebih ternormalisasi (0-1) pada z = Z/Hdr."""
    z = np.asarray(z, dtype=float)
    if Tv <= 0:
        return np.ones(len(z))
    tekanan = np.sum(
        2 / _M[:, None] * np.sin(_M[:, None] * z[None, :])
        * np.exp(-(_M[:, None] ** 2) * Tv),
        axis=0,
    )
    return np.clip(tekanan, 0, 1)


def hitung_t90(Hdr, Cv):
    return 0.848 * Hdr**2 / Cv


def hitung_t99(Hdr, Cv):
    return 1.78 * Hdr**2 / Cv


def model_konsolidasi(H, e0, Cc, sigma0, ds, Cv, waktu):
    Hdr = H / 2  # double drainage
    Sc = hitung_Sc(H, e0, Cc, sigma0, ds)
    Tv = Cv * waktu / Hdr**2
    U = hitung_U(Tv)
    return {"Sc": Sc, "St": U * Sc, "Tv": Tv, "U": U,
            "t90": hitung_t90(Hdr, Cv), "t99": hitung_t99(Hdr, Cv), "Hdr": Hdr}


def model_pasir(H, ds, Es, nu):
    M = Es * (1 - nu) / ((1 + nu) * (1 - 2 * nu))  # modulus terkekang
    Sc = H * ds / M
    return {"Sc": Sc, "St": Sc, "Tv": None, "U": None,
            "t90": None, "t99": None, "Hdr": H / 2}


def model_organik(H, e0, Cc, sigma0, ds, Cv, Ca, waktu):
    Hdr = H / 2
    Sc_primary = hitung_Sc(H, e0, Cc, sigma0, ds)
    Tv = Cv * waktu / Hdr**2
    U = hitung_U(Tv)
    St_primary = U * Sc_primary
    t90 = hitung_t90(Hdr, Cv)
    t99 = hitung_t99(Hdr, Cv)
    # Konsolidasi sekunder dihitung setelah U90
    if waktu > t90:
        St_secondary = Ca * H / (1 + e0) * np.log10(waktu / t90)
    else:
        St_secondary = 0.0
    return {"Sc": Sc_primary, "St": St_primary + St_secondary,
            "St_primary": St_primary, "St_secondary": St_secondary,
            "Tv": Tv, "U": U, "t90": t90, "t99": t99, "Hdr": Hdr}


def hitung_tanah(jenis, H, e0, Cc, sigma0, ds, Cv, Es, nu, Ca, waktu):
    if jenis in ("Lempung", "Lanau"):
        return model_konsolidasi(H, e0, Cc, sigma0, ds, Cv, waktu)
    if jenis == "Pasir":
        return model_pasir(H, ds, Es, nu)
    if jenis == "Organik":
        return model_organik(H, e0, Cc, sigma0, ds, Cv, Ca, waktu)
    raise ValueError(f"Jenis tanah tidak dikenal: {jenis}")


def validasi(jenis, H, e0, Cc, sigma0, ds, Cv, Es, nu, Ca):
    """Kembalikan pesan error (str) atau None bila parameter valid."""
    if H <= 0 or sigma0 <= 0 or ds < 0:
        return "H dan σ0' harus > 0, serta Δσ tidak boleh negatif."
    if jenis == "Pasir":
        if Es <= 0 or nu <= -1 or nu >= 0.5:
            return "Untuk pasir: Es harus > 0 dan -1 < ν < 0.5."
        return None
    if e0 <= -1 or Cv <= 0 or Cc <= 0:
        return "e0 harus > -1, serta Cv dan Cc harus > 0."
    if Ca < 0:
        return "Cα tidak boleh negatif."
    return None


def status_konsolidasi(jenis, hasil):
    if jenis == "Pasir":
        return "Penurunan elastis diasumsikan terjadi segera."
    if hasil["U"] < 0.90:
        return "Konsolidasi belum mencapai 90%."
    if hasil["U"] < 0.99:
        return "Konsolidasi telah mencapai 90%."
    return "Konsolidasi primer telah mencapai 99%."
