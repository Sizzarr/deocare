import re
from typing import List, Dict, Any, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from core.config import logger

try:
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
    stemmer = StemmerFactory().create_stemmer()
except Exception:
    stemmer = None
    logger.warning("Sastrawi StemmerFactory failed to load.")

from data.nlp_constants import (
    TYPO_MAP, PHRASE_REPLACEMENTS, STOPWORDS, GREETING_WORDS, THANKS_WORDS, GOODBYE_WORDS,
    INTENT_WORDS, PRODUCT_WORDS, RECOMMENDATION_PHRASES, PRODUCT_LIST_PATTERNS,
    ABOUT_KEYWORDS, BOT_IDENTITY_KEYWORDS, BOT_CAPABILITY_KEYWORDS, BOT_USAGE_KEYWORDS,
    FAQ_KEYWORDS, FAQ_ANSWERS, BOT_ANSWERS, TABLE_INFO
)


def clean_symbols(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^a-zA-Z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def contains_any_phrase(text: str, keywords: List[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def apply_typo_correction(text: str) -> str:
    words = text.split()
    corrected = [TYPO_MAP.get(word, word) for word in words]
    return " ".join(corrected)


def apply_synonyms(text: str) -> str:
    for old in sorted(PHRASE_REPLACEMENTS, key=len, reverse=True):
        new = PHRASE_REPLACEMENTS[old]
        text = text.replace(old, new)
    return text


def remove_stopwords(text: str) -> str:
    words = [word for word in text.split() if word not in STOPWORDS]
    return " ".join(words)


def stem_text(text: str) -> str:
    if stemmer is None:
        return text
    return stemmer.stem(text)


def normalize_for_intent(text: str) -> str:
    if not text:
        return ""
    text = clean_symbols(text)
    text = apply_typo_correction(text)
    text = apply_synonyms(text)
    text = clean_symbols(text)
    return text.strip()


def normalize_text(text: str, use_stemming: bool = True) -> str:
    if not text:
        return ""
    text = normalize_for_intent(text)
    text = remove_stopwords(text)
    if use_stemming:
        text = stem_text(text)
    return text.strip()


def is_short_match(text: str, phrase_set: set, max_words: int = 3) -> bool:
    if text in phrase_set:
        return True
    words = text.split()
    if len(words) <= max_words and contains_any_phrase(text, list(phrase_set)):
        return True
    return False


def is_greeting_only(text: str) -> bool:
    words = text.split()
    return bool(words) and len(words) <= 2 and any(word in GREETING_WORDS for word in words)


def split_field_values(field_text: str) -> List[str]:
    text = str(field_text or "")
    parts = re.split(r",|/|\||\bdan\b|\batau\b", text, flags=re.IGNORECASE)
    return [part.strip() for part in parts if part.strip()]


def get_matched_field_value(query_text: str, field_text: str) -> Optional[str]:
    for value in split_field_values(field_text):
        value_norm = normalize_for_intent(value)
        if value_norm and value_norm in query_text:
            return value

    field_norm = normalize_for_intent(field_text)
    for token in field_norm.split():
        if len(token) > 3 and token in query_text:
            return token
    return None


def is_sensitive_query(query: str) -> bool:
    text = normalize_for_intent(query)
    return "sensitif" in text or "kulit sensitif" in text


def is_hairy_armpit_query(query: str) -> bool:
    text = normalize_for_intent(query)
    return "berbulu" in text or "bulu lebat" in text or "ketiak bulu" in text


def product_unsuitable_for_sensitive(product: Dict[str, Any]) -> bool:
    fields = ["kondisi_kulit", "keterangan"]
    text = clean_symbols(" ".join(str(product.get(field, "")) for field in fields))
    has_warning = "tidak cocok" in text or "tidak disarankan" in text
    return has_warning and "sensitif" in text


def product_unsuitable_for_hairy_armpit(product: Dict[str, Any]) -> bool:
    fields = ["kondisi_kulit", "keterangan"]
    text = clean_symbols(" ".join(str(product.get(field, "")) for field in fields))
    has_warning = "tidak cocok" in text or "tidak disarankan" in text
    return has_warning and ("berbulu" in text or "bulu lebat" in text)


def build_product_text(product: Dict[str, Any]) -> str:
    fields = [
        "jenis_produk",
        "aroma",
        "manfaat",
        "batasan_harga",
        "keterangan",
    ]
    combined_text = " ".join(str(product.get(field, "")) for field in fields)
    return normalize_text(combined_text)


def build_reason(product: Dict[str, Any], query: str) -> str:
    query_text = normalize_for_intent(query)
    query_normalized = normalize_text(query, use_stemming=False)
    reasons = []

    jenis = str(product.get("jenis_produk", ""))
    aroma = str(product.get("aroma", ""))
    batasan_harga = str(product.get("batasan_harga", ""))
    manfaat = clean_symbols(str(product.get("manfaat", "")))
    keterangan = clean_symbols(str(product.get("keterangan", "")))

    product_text = f"{clean_symbols(jenis)} {clean_symbols(aroma)} {clean_symbols(batasan_harga)} {manfaat} {keterangan}"

    matched_jenis = get_matched_field_value(query_text, jenis)
    if matched_jenis:
        reasons.append(f"jenis produknya sesuai, yaitu {product.get('jenis_produk')}")

    matched_aroma = get_matched_field_value(query_text, aroma)
    if matched_aroma:
        reasons.append(f"aromanya sesuai, yaitu {matched_aroma}")

    harga_norm = clean_symbols(batasan_harga)
    if harga_norm and (harga_norm in query_text or harga_norm in query_normalized):
        reasons.append(f"batasan harganya sesuai, yaitu {product.get('batasan_harga')}")

    if is_sensitive_query(query):
        if not product_unsuitable_for_sensitive(product):
            reasons.append("tidak memiliki catatan tidak cocok untuk kulit sensitif")

    if "bau" in query_text and "bau" in product_text:
        reasons.append("berkaitan dengan kebutuhan mengurangi bau badan")

    if "keringat" in query_text and "keringat" in product_text:
        reasons.append("berkaitan dengan kebutuhan mengurangi keringat")

    if "noda" in query_text and "noda" in product_text:
        reasons.append("memiliki keterangan tidak meninggalkan noda")

    if "tanpa aroma" in query_text or "non fragrance" in query_text or "original" in query_text:
        if "tanpa aroma" in product_text or "non fragrance" in product_text or "original" in product_text:
            reasons.append("sesuai untuk pengguna yang mencari produk tanpa aroma")

    if not reasons:
        return "Cocok karena atribut jenis produk, aroma, manfaat, batasan harga, dan keterangannya paling dekat dengan kebutuhan yang kamu tulis."

    return "Cocok karena " + ", ".join(reasons) + "."


def detect_table_product(text: str) -> Optional[str]:
    if "roll crystal" in text or "roll kristal" in text or "roll" in text:
        return "roll_crystal"
    if "batu tawas" in text or "tawas alam" in text or "tawas kristal" in text or "natural crystal" in text:
        return "batu_tawas"
    if "spray" in text or "semprot" in text:
        return "spray"
    return None


def detect_table_field(text: str) -> Optional[str]:
    if "manfaat" in text or "fungsi" in text or "kegunaan" in text:
        return "manfaat"
    if "komposisi" in text or "bahan" in text or "kandungan" in text:
        return "komposisi"
    if "varian" in text or "aroma" in text or "wangi" in text:
        return "aroma"
    if "jenis kulit" in text or "kulit apa" in text or "cocok untuk kulit" in text or "kulit sensitif" in text:
        return "jenis_kulit"
    if "keterangan" in text or "deskripsi" in text or "penjelasan" in text:
        return "keterangan"
    if "kategori" in text:
        return "kategori"
    if "jenis produk" in text or "bentuk produk" in text:
        return "jenis_produk"
    return None


def is_product_list_question(text: str) -> bool:
    return contains_any_phrase(text, PRODUCT_LIST_PATTERNS)


def is_table_info_question(text: str) -> bool:
    product_key = detect_table_product(text)
    field_key = detect_table_field(text)
    if is_product_list_question(text):
        return True
    if product_key and field_key:
        return True
    if product_key and ("itu apa" in text or "apa itu" in text or "jelaskan" in text):
        return True
    if "bedanya" in text or "beda" in text or "perbedaan" in text:
        if "spray" in text or "tawas" in text or "roll" in text:
            return True
    return False


def get_table_info_answer(message: str) -> str:
    text = normalize_for_intent(message)

    if is_product_list_question(text):
        return (
            "Deocare memiliki tiga jenis produk utama: Spray, Batu Tawas Natural Crystal, dan Roll Crystal. "
            "Varian yang tersedia antara lain Swifty, Baby Powder, Vanilla, Lavender, Black Opium, Original, Alam, Bunga, dan Segar."
        )

    if "bedanya" in text or "beda" in text or "perbedaan" in text:
        return (
            "Spray cocok untuk yang ingin deodorant praktis dengan pilihan aroma dan cocok untuk semua jenis kulit. "
            "Batu Tawas cocok untuk yang ingin produk natural, hemat, dan mudah dibawa, tetapi tidak disarankan untuk kulit sensitif. "
            "Roll Crystal cocok untuk yang ingin produk tanpa aroma, praktis, tidak lengket, dan proteksi lama, tetapi tidak disarankan untuk kulit sensitif dan ketiak berbulu lebat."
        )

    product_key = detect_table_product(text)
    field_key = detect_table_field(text)

    if not product_key:
        return "Aku belum tahu produk mana yang kamu maksud. Coba tanya lebih spesifik, misalnya manfaat Spray, komposisi Batu Tawas, atau Roll Crystal cocok untuk kulit apa."

    product = TABLE_INFO[product_key]
    product_name = product["nama_produk"]

    if not field_key:
        return (
            f"{product_name} adalah produk {product['jenis_produk']} dari Deocare. "
            f"Varian/Aroma: {product['aroma']}. "
            f"Manfaat: {product['manfaat']} "
            f"Komposisi: {product['komposisi']} "
            f"Jenis kulit: {product['jenis_kulit']}"
        )

    label_map = {
        "nama_produk": "Nama produk",
        "kategori": "Kategori",
        "jenis_produk": "Jenis produk",
        "aroma": "Aroma/Varian",
        "manfaat": "Manfaat",
        "komposisi": "Komposisi",
        "jenis_kulit": "Jenis kulit",
        "keterangan": "Keterangan",
    }

    label = label_map.get(field_key, field_key)
    value = product.get(field_key, "")

    return f"{label} dari {product_name}: {value}"


def has_product_signal(text: str) -> bool:
    words = set(text.split())
    phrase_signals = [
        "bau badan", "bau ketiak", "baby powder", "black opium", "tanpa aroma",
        "kulit sensitif", "deodoran murah", "deodoran mahal", "yang mahal",
        "yang murah", "batu tawas", "spray lavender", "roll crystal", "non fragrance",
    ]
    return bool(words.intersection(PRODUCT_WORDS)) or contains_any_phrase(text, phrase_signals)


def is_recommendation_query(text: str) -> bool:
    words = set(text.split())
    has_direct_intent = bool(words.intersection(INTENT_WORDS))
    has_phrase_intent = contains_any_phrase(text, RECOMMENDATION_PHRASES)
    
    if (has_direct_intent or has_phrase_intent) and has_product_signal(text):
        return True
        
    signal_count = sum(1 for word in words if word in PRODUCT_WORDS)
    if has_product_signal(text) and signal_count >= 1:
        return True
        
    return False


def detect_intent(message: str) -> str:
    raw_text = clean_symbols(message)
    text = normalize_for_intent(message)

    if not text:
        return "empty"

    if is_greeting_only(raw_text) or is_greeting_only(text):
        return "greeting"

    if is_short_match(raw_text, THANKS_WORDS) or is_short_match(text, THANKS_WORDS):
        return "thanks"

    if is_short_match(raw_text, GOODBYE_WORDS) or is_short_match(text, GOODBYE_WORDS):
        return "goodbye"

    if contains_any_phrase(text, BOT_IDENTITY_KEYWORDS):
        return "bot_identity"

    if contains_any_phrase(text, BOT_CAPABILITY_KEYWORDS):
        return "bot_capability"

    if contains_any_phrase(text, BOT_USAGE_KEYWORDS):
        return "bot_usage"

    if contains_any_phrase(text, ABOUT_KEYWORDS):
        return "about_brand"

    if is_table_info_question(text):
        return "table_info"

    if any(keyword in text for keyword in FAQ_KEYWORDS.keys()) and not is_recommendation_query(text):
        return "faq"

    if is_recommendation_query(text):
        return "recommendation"

    if any(keyword in text for keyword in FAQ_KEYWORDS.keys()):
        return "faq"

    return "fallback"


def get_faq_answer(message: str) -> str:
    text = normalize_for_intent(message)
    for keyword, faq_type in FAQ_KEYWORDS.items():
        if keyword in text:
            return FAQ_ANSWERS.get(faq_type, FAQ_ANSWERS["keamanan"])
    return FAQ_ANSWERS["keamanan"]


def format_product(product: Dict[str, Any], score: float, query: str) -> Dict[str, Any]:
    keterangan = product.get("keterangan")
    return {
        "id": product.get("id"),
        "nama_produk": product.get("nama_produk"),
        "kategori": product.get("kategori") or "Deodoran",
        "jenis_produk": product.get("jenis_produk"),
        "aroma": product.get("aroma"),
        "manfaat": product.get("manfaat"),
        "batasan_harga": product.get("batasan_harga"),
        "harga": product.get("harga"),
        "komposisi": product.get("komposisi"),
        "kondisi_kulit": product.get("kondisi_kulit"),
        "keterangan": keterangan,
        "gambar_url": product.get("gambar_url"),
        "shopee_url": product.get("shopee_url"),
        "deskripsi_display": keterangan,
        "score": round(float(score) * 100, 2),
        "alasan": build_reason(product, query),
    }


def recommend_products(query: str, products: List[Dict[str, Any]], min_score: float = 2.0) -> List[Dict[str, Any]]:
    user_query = normalize_text(query)
    
    if not user_query:
        return []

    product_texts = [build_product_text(product) for product in products]
    documents = [user_query] + product_texts

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(documents)

    user_vector = tfidf_matrix[0:1]
    product_vectors = tfidf_matrix[1:]
    similarities = cosine_similarity(user_vector, product_vectors).flatten()

    results = []
    sensitive_query = is_sensitive_query(query)
    hairy_query = is_hairy_armpit_query(query)
    
    query_text = normalize_for_intent(query)
    is_murah_query = "murah" in query_text or "hemat" in query_text or "terjangkau" in query_text
    is_mahal_query = "mahal" in query_text or "premium" in query_text

    for product, score in zip(products, similarities):
        harga_norm = clean_symbols(str(product.get("batasan_harga", "")))
        
        if is_murah_query and "mahal" in harga_norm:
            continue
        if is_mahal_query and "murah" in harga_norm:
            continue
            
        if sensitive_query:
            if product_unsuitable_for_sensitive(product):
                continue
            else:
                score += 0.2

        if hairy_query:
            if product_unsuitable_for_hairy_armpit(product):
                continue
            else:
                score += 0.2

        score_percent = round(float(score) * 100, 2)

        if score_percent < min_score:
            continue

        results.append(format_product(product, score, query))

    results = sorted(results, key=lambda item: item["score"], reverse=True)
    return results[:3]
