"""Uji mesin CBF (port pipeline notebook skripsi) — offline, dataset riset."""

import pytest

from services.cbf_engine import (
    CBFEngine, bersihkan_teks, deteksi_harga, deteksi_kata_harga,
    ekspansi_query, load_dataset_riset,
)


@pytest.fixture(scope="module")
def engine():
    return CBFEngine(load_dataset_riset())


def test_dataset_riset_70_produk():
    riset = load_dataset_riset()
    assert len(riset) == 70
    assert all("komposisi" in p and "kondisi_kulit" in p for p in riset)


def test_bersihkan_teks_stemming():
    assert "hilang" in bersihkan_teks("menghilangkan bau badan")


def test_ekspansi_query_sinonim():
    assert "ketiak" in ekspansi_query("bau ketek parah")


@pytest.mark.parametrize("teks,harap", [
    ("deodoran maks 30rb", 30000),
    ("parfum budget 200 ribu", 200000),
    ("di bawah 25 ribu", 25000),
    ("deodoran murah", None),
])
def test_deteksi_harga(teks, harap):
    assert deteksi_harga(teks) == harap


def test_deteksi_kata_harga():
    assert deteksi_kata_harga("yang murah dong") == "murah"
    assert deteksi_kata_harga("yang premium") == "mahal"
    assert deteksi_kata_harga("deodoran spray") is None


def test_rekomendasi_top3_relevan(engine):
    hasil = engine.recommend("rekomendasi deodoran tawas tanpa aroma untuk kulit sensitif", top_n=3)
    assert len(hasil) == 3
    assert all(0 < h["skor"] <= 1.0 for h in hasil)
    teratas = hasil[0]["product"]
    gabung = (teratas["nama_produk"] + " " + teratas["jenis_produk"]).lower()
    assert "tawas" in gabung or "crystal" in gabung


def test_filter_budget(engine):
    hasil = engine.recommend("deodoran buat bau badan", top_n=3, harga_maks=30000)
    assert hasil
    assert all(h["product"]["harga"] <= 30000 for h in hasil)


def test_filter_kata_murah(engine):
    hasil = engine.recommend("deodoran bau badan", top_n=3, kata_harga="murah")
    assert all(h["product"]["harga"] <= engine.median_harga for h in hasil)


def test_query_kosong(engine):
    assert engine.recommend("") == []


def test_alasan_term_terisi(engine):
    hasil = engine.recommend("deodoran spray aroma lavender", top_n=1)
    assert hasil and hasil[0]["alasan_term"]
