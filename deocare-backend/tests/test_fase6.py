"""Uji Fase 6: ETL snapshot skincare/parfum, deteksi kategori, filter kategori."""

import pytest

from services.cbf_engine import CBFEngine, cocok_kategori, deteksi_kategori, load_dataset_riset
from services.conversation import handle_smalltalk
from tools.seed_katalog import build_rows, map_parfum, map_skincare


# ---------------- ETL mapping ----------------
def test_build_rows_87_produk():
    rows = build_rows()
    assert len(rows) == 87
    assert sum(1 for r in rows if r["kategori"] == "Skincare") == 37
    assert sum(1 for r in rows if r["kategori"] == "Parfum") == 50
    assert all(r["harga"] for r in rows), "semua baris wajib punya harga"
    assert all(r["batasan_harga"] in ("murah", "sedang", "mahal") for r in rows)


def test_batas_kolom_varchar():
    for r in build_rows():
        assert len(r["nama_produk"]) <= 255
        assert len(r["jenis_produk"]) <= 100
        assert len(r["aroma"]) <= 100
        assert len(r["kondisi_kulit"]) <= 150
        assert len(r["batasan_harga"]) <= 50


def test_map_skincare_konversi_gbp():
    r = map_skincare({"product_name": "Uji Serum", "product_type": "Serum",
                      "clean_ingreds": "['niacinamide', 'zinc pca']", "price": "£5.20"})
    assert r["harga"] == 104000  # 5.20 x 20.000 (kurs notebook)
    assert "mencerahkan" in r["manfaat"]          # pengayaan KAMUS_BAHAN
    assert "serum" in r["jenis_produk"].lower()   # pengayaan KAMUS_JENIS


def test_map_parfum_pengayaan_aroma():
    r = map_parfum({"brand": "Uji", "variant": "Vanilla Dream", "concentration": "EDP",
                    "size": 50, "price": 159000, "notes": "Vanilla, Musk, Sandalwood"})
    assert r["harga"] == 159000
    assert "vanila" in r["aroma"]                  # KAMUS_AROMA
    assert "eau de parfum" in r["jenis_produk"]    # KAMUS_KONSENTRASI


# ---------------- Deteksi kategori (port sel 33 notebook) ----------------
@pytest.mark.parametrize("teks,harap", [
    ("serum buat kulit kusam biar glowing", "Skincare"),
    ("saya mau cari pembersih muka untuk kulit kering", "Skincare"),
    ("parfum yang wanginya cool dan strong", "Parfum"),
    ("parfum aroma manis vanila budget 200 ribu", "Parfum"),
    ("rekomendasi deodoran tawas untuk kulit sensitif", "Deodoran"),
    ("mau spray aroma lavender dong", "Deodoran"),  # adaptasi: "spray" masuk Deodoran
    ("halo apa kabar", None),
])
def test_deteksi_kategori(teks, harap):
    assert deteksi_kategori(teks) == harap


def test_cocok_kategori():
    assert cocok_kategori({"kategori": "Skincare"}, "Skincare")
    assert not cocok_kategori({"kategori": "Skincare"}, "Parfum")
    assert cocok_kategori({"kategori": "Perawatan Tubuh, Deodoran"}, "Deodoran")
    assert not cocok_kategori({"kategori": "Parfum"}, "Deodoran")
    assert cocok_kategori({"kategori": "Parfum"}, None)


# ---------------- Intent: kategori baru harus ke mesin CBF ----------------
@pytest.mark.parametrize("pesan", [
    "parfum aroma manis vanila budget 200 ribu",
    "serum buat kulit kusam biar glowing",
    "sunscreen untuk kulit berminyak",
])
def test_kategori_baru_lolos_ke_engine(pesan):
    assert handle_smalltalk(pesan) is None


# ---------------- Engine lintas kategori ----------------
@pytest.fixture(scope="module")
def engine_multi():
    return CBFEngine(load_dataset_riset() + build_rows())


def test_rekomendasi_skincare(engine_multi):
    hasil = engine_multi.recommend("pembersih muka untuk kulit kering dan kasar",
                                   top_n=3, kategori="Skincare")
    assert hasil
    assert all(h["product"]["kategori"] == "Skincare" for h in hasil)


def test_rekomendasi_parfum_budget(engine_multi):
    hasil = engine_multi.recommend("parfum aroma manis vanila", top_n=3,
                                   kategori="Parfum", harga_maks=200000)
    assert hasil
    assert all(h["product"]["kategori"] == "Parfum" for h in hasil)
    assert all(h["product"]["harga"] <= 200000 for h in hasil)


def test_rekomendasi_deodoran_tidak_tercemar(engine_multi):
    hasil = engine_multi.recommend("deodoran tawas untuk kulit sensitif",
                                   top_n=3, kategori="Deodoran")
    assert hasil
    assert all(h["product"]["kategori"] not in ("Skincare", "Parfum") for h in hasil)
