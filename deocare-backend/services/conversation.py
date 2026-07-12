"""Lapisan percakapan tipis (bukan mesin AI).

Menangani pesan non-rekomendasi memakai template: sapaan, terima kasih,
pamit, identitas bot, info brand, info tabel produk, dan FAQ. Semua pesan
lain diteruskan ke mesin CBF (services/cbf_engine.py).

Aturan anti salah-klasifikasi: jika pesan mengandung kata produk
(deodoran/tawas/spray/dll.) maka pertanyaan kapabilitas bot dan FAQ
dilewati agar permintaan seperti "tolong bantu saya pilih deodoran murah"
tetap masuk ke mesin rekomendasi.
"""

import re
from typing import Any, Dict, List, Optional

from data.nlp_constants import (
    ABOUT_KEYWORDS, BOT_ANSWERS, BOT_CAPABILITY_KEYWORDS, BOT_IDENTITY_KEYWORDS,
    BOT_USAGE_KEYWORDS, FAQ_ANSWERS, FAQ_KEYWORDS, GOODBYE_WORDS, GREETING_WORDS,
    PRODUCT_LIST_PATTERNS, TABLE_INFO, THANKS_WORDS,
)

# Kata yang menandakan pesan adalah permintaan produk -> langsung ke mesin CBF
PRODUCT_HINTS = {
    "deodoran", "deodorant", "deo", "tawas", "spray", "roll", "crystal",
    "kristal", "stick", "rekomendasi", "carikan", "saranin", "sarankan",
    # kategori skincare & parfum (Fase 6)
    "parfum", "perfume", "skincare", "serum", "sunscreen", "pelembap",
    "moisturizer", "toner", "masker", "facewash",
}

# Frasa FAQ yang tidak ambigu: tetap dijawab template walau menyebut produk
# (mis. "cara pakai batu tawas gimana"), asalkan bukan permintaan rekomendasi.
STRONG_FAQ = {
    "cara pakai": "cara_pakai",
    "cara menggunakan": "cara_pakai",
    "pakai bagaimana": "cara_pakai",
    "efek samping": "keamanan",
    "beli dimana": "pembelian",
    "cara beli": "pembelian",
    "link beli": "pembelian",
}

RECO_HINTS = {"rekomendasi", "carikan", "saranin", "sarankan", "cari", "butuh", "mau", "pengen", "ingin"}

# Kata tanya informasi: bila muncul, pesan tetap boleh dijawab template info/FAQ
# walau mengandung kata niat (mis. "mau tanya bedanya spray dan tawas").
INFO_QUESTION_WORDS = ["bedanya", "beda", "perbedaan", "itu apa", "apa itu", "jelaskan",
                       "apa saja", "apa aja", "jual apa", "punya apa", "dimana"]


def _bersih(teks: str) -> str:
    teks = str(teks or "").lower().strip()
    teks = re.sub(r"[^a-z0-9\s]", " ", teks)
    return re.sub(r"\s+", " ", teks).strip()


def _contains_any(teks: str, keywords) -> bool:
    return any(k in teks for k in keywords)


def _is_short_match(teks: str, phrase_set, max_words: int = 3) -> bool:
    if teks in phrase_set:
        return True
    words = teks.split()
    return len(words) <= max_words and _contains_any(teks, list(phrase_set))


def _jawab(intent: str, tipe: str, message: str) -> Dict[str, Any]:
    return {"type": tipe, "intent": intent, "message": message,
            "show_products": False, "products": []}


# ---------------------------------------------------------------------------
# Info tabel produk (template konten, dipertahankan dari sistem lama)
# ---------------------------------------------------------------------------
def _detect_table_product(text: str) -> Optional[str]:
    if "roll crystal" in text or "roll kristal" in text or "roll" in text:
        return "roll_crystal"
    if "batu tawas" in text or "tawas alam" in text or "tawas kristal" in text or "natural crystal" in text:
        return "batu_tawas"
    if "spray" in text or "semprot" in text:
        return "spray"
    return None


def _detect_table_field(text: str) -> Optional[str]:
    if "manfaat" in text or "fungsi" in text or "kegunaan" in text:
        return "manfaat"
    if "komposisi" in text or "bahan" in text or "kandungan" in text:
        return "komposisi"
    if "varian" in text or "aroma" in text or "wangi" in text:
        return "aroma"
    if "jenis kulit" in text or "kulit apa" in text or "cocok untuk kulit" in text:
        return "jenis_kulit"
    if "keterangan" in text or "deskripsi" in text or "penjelasan" in text:
        return "keterangan"
    if "kategori" in text:
        return "kategori"
    return None


def _is_table_info(text: str) -> bool:
    if _contains_any(text, PRODUCT_LIST_PATTERNS):
        return True
    product = _detect_table_product(text)
    if product and _detect_table_field(text):
        return True
    if product and ("itu apa" in text or "apa itu" in text or "jelaskan" in text):
        return True
    if ("bedanya" in text or "beda" in text or "perbedaan" in text) and \
            ("spray" in text or "tawas" in text or "roll" in text):
        return True
    return False


def _table_info_answer(text: str) -> str:
    if _contains_any(text, PRODUCT_LIST_PATTERNS):
        return ("Deocare memiliki tiga jenis produk utama: Spray, Batu Tawas Natural Crystal, "
                "dan Roll Crystal. Varian yang tersedia antara lain Swifty, Baby Powder, Vanilla, "
                "Lavender, Black Opium, Original, Alam, Bunga, dan Segar.")

    if "bedanya" in text or "beda" in text or "perbedaan" in text:
        return ("Spray cocok untuk yang ingin deodorant praktis dengan pilihan aroma dan cocok "
                "untuk semua jenis kulit. Batu Tawas cocok untuk yang ingin produk natural, hemat, "
                "dan mudah dibawa, tetapi tidak disarankan untuk kulit sensitif. Roll Crystal cocok "
                "untuk yang ingin produk tanpa aroma, praktis, tidak lengket, dan proteksi lama, "
                "tetapi tidak disarankan untuk kulit sensitif dan ketiak berbulu lebat.")

    product_key = _detect_table_product(text)
    if not product_key:
        return ("Aku belum tahu produk mana yang kamu maksud. Coba tanya lebih spesifik, misalnya "
                "manfaat Spray, komposisi Batu Tawas, atau Roll Crystal cocok untuk kulit apa.")

    product = TABLE_INFO[product_key]
    field_key = _detect_table_field(text)
    if not field_key:
        return (f"{product['nama_produk']} adalah produk {product['jenis_produk']} dari Deocare. "
                f"Varian/Aroma: {product['aroma']}. Manfaat: {product['manfaat']} "
                f"Komposisi: {product['komposisi']} Jenis kulit: {product['jenis_kulit']}")

    label = {"kategori": "Kategori", "jenis_produk": "Jenis produk", "aroma": "Aroma/Varian",
             "manfaat": "Manfaat", "komposisi": "Komposisi", "jenis_kulit": "Jenis kulit",
             "keterangan": "Keterangan"}.get(field_key, field_key)
    return f"{label} dari {product['nama_produk']}: {product.get(field_key, '')}"


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def handle_smalltalk(message: str) -> Optional[Dict[str, Any]]:
    """Kembalikan respons template, atau None bila pesan harus ke mesin CBF."""
    text = _bersih(message)

    if not text:
        return _jawab("empty", "fallback", "Tulis pertanyaan atau kebutuhan produk dulu ya.")

    words = text.split()
    if len(words) <= 2 and any(w in GREETING_WORDS for w in words):
        return _jawab("greeting", "chat",
                      "Halo, aku Deo Asisten. Aku bisa bantu kamu memilih produk Deocare "
                      "yang cocok sesuai kebutuhanmu.")

    if _is_short_match(text, THANKS_WORDS):
        return _jawab("thanks", "chat", BOT_ANSWERS["thanks"])

    if _is_short_match(text, GOODBYE_WORDS):
        return _jawab("goodbye", "chat", BOT_ANSWERS["goodbye"])

    if _contains_any(text, ABOUT_KEYWORDS):
        return _jawab("about_brand", "info", BOT_ANSWERS["about_brand"])

    # Permintaan rekomendasi ("mau/cari/rekomendasi ...") langsung ke mesin CBF,
    # kecuali jelas-jelas bertanya informasi (bedanya, apa itu, dimana, dll.)
    is_reco = any(w in RECO_HINTS for w in words)
    wants_info = _contains_any(text, INFO_QUESTION_WORDS)
    if is_reco and not wants_info:
        return None

    if _is_table_info(text):
        return _jawab("table_info", "info", _table_info_answer(text))

    if not any(w in RECO_HINTS for w in words):
        for keyword, faq_type in STRONG_FAQ.items():
            if keyword in text:
                return _jawab("faq", "faq", FAQ_ANSWERS[faq_type])

    has_product_hint = any(w in PRODUCT_HINTS for w in words)
    if not has_product_hint:
        if _contains_any(text, BOT_IDENTITY_KEYWORDS):
            return _jawab("bot_identity", "info", BOT_ANSWERS["bot_identity"])
        if _contains_any(text, BOT_CAPABILITY_KEYWORDS):
            return _jawab("bot_capability", "info", BOT_ANSWERS["bot_capability"])
        if _contains_any(text, BOT_USAGE_KEYWORDS):
            return _jawab("bot_usage", "info", BOT_ANSWERS["bot_usage"])
        for keyword, faq_type in FAQ_KEYWORDS.items():
            if keyword in text:
                return _jawab("faq", "faq", FAQ_ANSWERS[faq_type])

    return None
