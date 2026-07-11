"""Uji lapisan percakapan template (intent non-rekomendasi)."""

import pytest

from services.conversation import handle_smalltalk


@pytest.mark.parametrize("pesan,harap", [
    ("halo", "greeting"),
    ("makasih ya", "thanks"),
    ("bye", "goodbye"),
    ("kamu siapa", "bot_identity"),
    ("kamu bisa apa", "bot_capability"),
    ("apa itu deocare", "about_brand"),
    ("apa bedanya spray dan batu tawas", "table_info"),
    ("deocare jual apa saja", "table_info"),
    ("mau tanya bedanya spray dan tawas", "table_info"),
    ("cara pakai batu tawas gimana", "faq"),
    ("mau beli dimana", "faq"),
    ("efek samping ada ga", "faq"),
    ("", "empty"),
])
def test_intent_template(pesan, harap):
    r = handle_smalltalk(pesan)
    assert r is not None and r["intent"] == harap


@pytest.mark.parametrize("pesan", [
    "tolong bantu saya pilih deodoran murah",   # regresi bug lama (bot_capability)
    "mau spray aroma lavender dong",            # regresi bug fase 2 (table_info)
    "cari spray aroma lavender",
    "rekomendasi deodoran tawas untuk kulit sensitif",
    "deodoran buat bau badan maks 30rb",
])
def test_permintaan_produk_lolos_ke_mesin_cbf(pesan):
    assert handle_smalltalk(pesan) is None
