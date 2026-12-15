"""Penjelasan hasil dan rekomendasi tindakan (tanpa dependensi UI)."""
from calc import model_organik

UMUR_RENCANA = 30  # tahun, sama dengan rentang slider


def interpretasi(jenis, H, e0, Cc, sigma0, ds, Cv, Ca, waktu, hasil, izin_cm):
    """Kembalikan dict: level, kesimpulan, penjelasan (list), tindakan (list)."""
    st_kini = hasil["St"] * 100
    akhir = hasil["Sc"] * 100
    if jenis == "Organik":
        r = model_organik(H, e0, Cc, sigma0, ds, Cv, Ca, UMUR_RENCANA)
        akhir += r["St_secondary"] * 100
    lewat = akhir > izin_cm
    sisa = max(akhir - st_kini, 0)

    penjelasan = [f"Pada t = {waktu:.0f} tahun, penurunan yang sudah terjadi {st_kini:.2f} cm."]
    if jenis == "Pasir":
        penjelasan.append(
            f"Pasir permeabel sehingga air cepat keluar: penurunan elastis {akhir:.2f} cm "
            "dianggap selesai saat beban bekerja."
        )
    else:
        U = hasil["U"] * 100
        penjelasan.append(
            f"Derajat konsolidasi {U:.1f}%: sebagian tekanan air pori berlebih sudah terdisipasi, "
            f"sisanya sekitar {100 - U:.1f}% (rata-rata)."
        )
        penjelasan.append(f"U90% tercapai pada sekitar {hasil['t90']:.2f} tahun.")
        ket = f" (primer + sekunder sampai {UMUR_RENCANA} tahun)" if jenis == "Organik" else ""
        penjelasan.append(f"Perkiraan penurunan akhir {akhir:.2f} cm{ket}; sisa {sisa:.2f} cm.")

    banding = "MELEBIHI" if lewat else "masih di bawah"
    kesimpulan = f"Perkiraan penurunan {akhir:.2f} cm {banding} batas izin {izin_cm:.1f} cm."

    tindakan = []
    if jenis == "Pasir":
        tindakan.append("Verifikasi Es dan kepadatan relatif dari SPT/CPT.")
        if lewat:
            tindakan.append("Padatkan tanah (vibrocompaction atau dynamic compaction), "
                            "perbesar fondasi, atau pakai fondasi dalam.")
        tindakan.append("Jika muka air tanah dangkal dan daerah rawan gempa, cek potensi likuefaksi.")
    else:
        tindakan.append("Verifikasi Cc, Cv, e0, dan σp' dengan uji oedometer pada sampel tak terganggu.")
        if lewat:
            tindakan.append("Kurangi penurunan: kurangi beban (material timbunan ringan), "
                            "perbaikan tanah (preloading, stone column, deep soil mixing), "
                            "atau pindahkan beban ke lapisan keras dengan fondasi tiang.")
        if hasil["U"] < 0.90:
            if hasil["t90"] > 1:
                tindakan.append("Konsolidasi lambat: pertimbangkan preloading/surcharge dengan "
                                "PVD (prefabricated vertical drain) untuk mempercepatnya.")
            tindakan.append("Untuk timbunan, tunda pekerjaan perkerasan/struktur sensitif sampai U minimal 90%.")
            tindakan.append("Pantau dengan settlement plate dan piezometer; lakukan pembebanan bertahap "
                            "dan cek stabilitasnya.")
        else:
            tindakan.append("U sudah mencapai 90%: konfirmasi dengan data monitoring (mis. metode Asaoka) "
                            "sebelum konstruksi lanjut.")
        if jenis == "Lanau":
            tindakan.append("Lanau peka terhadap air dan getaran: siapkan drainase dan cek potensi likuefaksi.")
        if jenis == "Organik":
            tindakan.append("Waspadai penurunan sekunder (creep): pertimbangkan surcharge berlebih, "
                            "penggantian tanah bila lapisan dangkal, atau fondasi tiang.")

    tindakan.append("Cek beda penurunan antar titik (acuan gedung tinggi: 1/300) dan daya dukung tanah.")

    if lewat:
        level = "error"
    elif hasil["U"] is not None and hasil["U"] < 0.90:
        level = "warning"
    else:
        level = "success"
    return {"level": level, "kesimpulan": kesimpulan,
            "penjelasan": penjelasan, "tindakan": tindakan}
