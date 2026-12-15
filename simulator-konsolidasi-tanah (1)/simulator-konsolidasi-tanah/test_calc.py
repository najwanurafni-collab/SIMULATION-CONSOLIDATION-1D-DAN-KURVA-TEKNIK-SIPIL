import math

from calc import (hitung_Sc, hitung_U, hitung_tanah, hitung_t90, model_pasir,
                       validasi)


def test_Sc_lempung():
    # 4/(1.9)*0.3*log10(150/100)
    assert math.isclose(hitung_Sc(4, 0.9, 0.3, 100, 50), 0.11120, rel_tol=1e-3)


def test_U_batas():
    assert hitung_U(0) == 0.0
    assert hitung_U(10) > 0.999
    assert math.isclose(hitung_U(0.848), 0.90, abs_tol=0.01)


def test_t90():
    assert math.isclose(hitung_t90(2, 0.5), 6.784)


def test_pasir_langsung():
    r = model_pasir(4, 50, 20000, 0.3)
    assert r["St"] == r["Sc"] > 0


def test_organik_sekunder_setelah_t90():
    awal = hitung_tanah("Organik", 4, 1.5, 0.5, 100, 50, 0.15, None, None, 0.04, 1)
    akhir = hitung_tanah("Organik", 4, 1.5, 0.5, 100, 50, 0.15, None, None, 0.04, 30)
    assert awal["St_secondary"] == 0
    assert akhir["St_secondary"] > 0


def test_validasi():
    assert validasi("Lempung", 0, 0.9, 0.3, 100, 50, 0.5, None, None, 0) is not None
    assert validasi("Lempung", 4, 0.9, 0.3, 100, 50, 0.5, None, None, 0) is None


def test_ganti_jenis_tanah_tidak_error():
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file("app.py", default_timeout=60).run()
    for label in ("Tanah Pasir (Sand)", "Tanah Organik (Organic Soil)", "Tanah Pasir (Sand)"):
        at.selectbox(key="label_tanah").set_value(label).run()
        at.slider[0].set_value(10).run()
        at.slider[0].set_value(20).run()
        assert not at.exception
