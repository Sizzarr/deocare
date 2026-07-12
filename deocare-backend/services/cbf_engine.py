"""Mesin rekomendasi Content-Based Filtering (CBF).

Port 1:1 dari notebook penelitian `Skripsi_CBF_Chatbot_Rekomendasi_Produk.ipynb`
(sel Preprocessing, TF-IDF, Cosine Similarity, fungsi rekomendasi, dan chatbot):

- `bersihkan_teks`  : case folding -> cleaning -> tokenisasi (token > 2 huruf)
                      -> stopword (Sastrawi ID + English) -> stemming Sastrawi
                      dengan cache kata.
- Dokumen "konten"  : fitur penciri (jenis_produk, aroma, cocok_untuk/kondisi
                      kulit) diulang 2x sebagai pembobot, sesuai notebook.
- TF-IDF            : TfidfVectorizer(ngram_range=(1, 2), min_df=1,
                      sublinear_tf=True) di-fit pada korpus produk SAJA;
                      query di-transform (tidak fit ulang per request).
- Rekomendasi       : top-N (default 3) + alasan berupa term TF-IDF yang
                      sama-sama berbobot pada query dan produk.
- `ekspansi_query`  : kamus SINONIM notebook (append, bukan replace).
- `deteksi_harga`   : parsing budget angka ("maks 30rb", "budget 200 ribu").

Adaptasi produksi (di luar notebook, sengaja didokumentasikan):
- Korpus = dataset riset notebook (data/dataset_riset.json, 70 produk deodoran)
  + katalog live Supabase. Entri riset bermerek Deocare dilewati karena sudah
  diwakili katalog live (menghindari duplikat).
- Kata harga kualitatif ("murah"/"mahal") difilter memakai median harga korpus.
- Model di-cache di memori; dibangun ulang saat katalog berubah (invalidate()).
"""

import json
import re
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from core.config import logger

# ---------------------------------------------------------------------------
# Preprocessing (port sel 23 notebook)
# ---------------------------------------------------------------------------
try:
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
    from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

    _stemmer = StemmerFactory().create_stemmer()
    _STOP_ID = set(StopWordRemoverFactory().get_stop_words())
except Exception:  # pragma: no cover - lingkungan tanpa Sastrawi
    _stemmer = None
    _STOP_ID = set()
    logger.warning("Sastrawi tidak tersedia; stemming dinonaktifkan.")

STOPWORDS = _STOP_ID | set(ENGLISH_STOP_WORDS) | {"yang", "untuk", "dengan", "dan", "ml", "gr", "g"}

_stem_cache: Dict[str, str] = {}


def stem_kata(kata: str) -> str:
    if _stemmer is None:
        return kata
    if kata not in _stem_cache:
        _stem_cache[kata] = _stemmer.stem(kata)
    return _stem_cache[kata]


def bersihkan_teks(teks: str, do_stem: bool = True) -> str:
    teks = str(teks).lower()                                   # case folding
    teks = re.sub(r"[^a-z\s]", " ", teks)                      # cleaning
    token = [t for t in teks.split() if len(t) > 2 and t not in STOPWORDS]
    if do_stem:
        token = [stem_kata(t) for t in token]                  # stemming
    return " ".join(token)


# ---------------------------------------------------------------------------
# Ekspansi query & deteksi entitas (port sel 30 & 33 notebook)
# ---------------------------------------------------------------------------
SINONIM = {
    "facewash": "pembersih muka", "face wash": "pembersih muka",
    "cuci muka": "pembersih muka", "sabun muka": "pembersih muka",
    "moisturizer": "pelembap", "sunscreen": "tabir surya spf sunscreen",
    "wangi": "aroma wangi", "bau enak": "aroma wangi", "strong": "strong tahan lama pekat",
    "soft": "soft lembut", "cool": "cool segar", "glowing": "cerah mencerahkan glow",
    "bruntusan": "jerawat komedo", "kusam": "kusam mencerahkan",
    "keringat berlebih": "anti keringat mengurangi keringat ketiak",
    "bau ketek": "bau badan ketiak", "bau badan": "bau badan ketiak",
}


def ekspansi_query(q: str) -> str:
    q = q.lower()
    for k, v in SINONIM.items():
        if k in q:
            q += " " + v
    return q


def deteksi_harga(teks: str) -> Optional[int]:
    """Deteksi budget angka pada kalimat, mis. 'maks 30rb', 'budget 200 ribu'."""
    t = teks.lower().replace(".", "")
    m = re.search(r"(?:di ?bawah|maks(?:imal)?|budget|kurang dari|max)\s*(?:rp\s*)?(\d+)\s*(rb|ribu|k|jt|juta)?", t)
    if not m:
        return None
    n = int(m.group(1))
    sat = m.group(2) or ""
    if sat in ("rb", "ribu", "k"):
        n *= 1000
    if sat in ("jt", "juta"):
        n *= 1_000_000
    return n if n >= 1000 else n * 1000


"""Deteksi kategori produk (port sel 33 notebook).

Adaptasi produksi: kata "spray" ditambahkan ke daftar Deodoran karena
deodoran spray adalah produk inti katalog (di notebook kata ini tidak
diperlukan sebab spray hanya ada pada kategori deodoran).
"""
KATEGORI_KATA = {
    "Deodoran": ["deodoran", "deodorant", "deo", "tawas", "ketiak", "bau badan",
                 "keringat", "roll on", "roll-on", "bau ketek", "spray"],
    "Skincare": ["skincare", "serum", "pembersih", "facewash", "face wash", "cuci muka",
                 "pelembap", "moisturizer", "toner", "masker", "sunscreen", "krim",
                 "jerawat", "wajah", "muka", "eksfoliasi", "mata panda"],
    "Parfum": ["parfum", "perfume", "wangi", "aroma", "fragrance", "edp", "edt", "minyak wangi"],
}


def deteksi_kategori(teks: str) -> Optional[str]:
    t = teks.lower()
    skor = {k: sum(kata in t for kata in v) for k, v in KATEGORI_KATA.items()}
    terbaik = max(skor, key=skor.get)
    return terbaik if skor[terbaik] > 0 else None


def cocok_kategori(product: Dict[str, Any], kategori: Optional[str]) -> bool:
    """Skincare/Parfum dicocokkan eksak; selain itu dianggap Deodoran."""
    if kategori is None:
        return True
    k = str(product.get("kategori") or "")
    if kategori in ("Skincare", "Parfum"):
        return k == kategori
    return k not in ("Skincare", "Parfum")


def deteksi_kata_harga(teks: str) -> Optional[str]:
    """Adaptasi produksi: kata harga kualitatif -> filter median harga korpus."""
    t = teks.lower()
    if re.search(r"\bmurah\b|\bhemat\b|\bterjangkau\b|\bekonomis\b", t):
        return "murah"
    if re.search(r"\bmahal\b|\bpremium\b", t):
        return "mahal"
    return None


# ---------------------------------------------------------------------------
# Korpus: dataset riset notebook + katalog live Supabase
# ---------------------------------------------------------------------------
_DATASET_RISET_PATH = Path(__file__).resolve().parent.parent / "data" / "dataset_riset.json"


def _kategori_harga(harga: float) -> str:
    if harga <= 15000:
        return "murah"
    if harga <= 30000:
        return "sedang"
    return "mahal"


def load_dataset_riset() -> List[Dict[str, Any]]:
    """Muat dataset riset notebook dan petakan ke skema produk web."""
    with open(_DATASET_RISET_PATH, encoding="utf-8") as f:
        raw = json.load(f)
    hasil = []
    for p in raw:
        hasil.append({
            "id": None,  # bukan produk katalog; tidak punya halaman detail
            "sumber": "riset",
            "nama_produk": p["nama_produk"],
            "kategori": p.get("kategori", "Deodoran"),
            "jenis_produk": p.get("jenis_produk", ""),
            "aroma": p.get("aroma", ""),
            "manfaat": p.get("manfaat", ""),
            "komposisi": p.get("bahan", ""),
            "kondisi_kulit": "kulit " + str(p.get("jenis_kulit", "")).lower(),
            "keterangan": p.get("deskripsi", ""),
            "harga": p.get("harga"),
            "batasan_harga": _kategori_harga(float(p.get("harga") or 0)),
            "gambar_url": "",
            "shopee_url": "",
        })
    return hasil


def build_corpus() -> List[Dict[str, Any]]:
    """Katalog live Supabase + dataset riset (tanpa duplikat Deocare)."""
    live: List[Dict[str, Any]] = []
    try:
        from routes.product_routes import get_products
        live = get_products()
    except Exception as e:
        logger.warning(f"Gagal memuat katalog live, memakai dataset riset saja: {e}")

    riset = [p for p in load_dataset_riset() if "deocare" not in p["nama_produk"].lower()]
    return list(live) + riset


# ---------------------------------------------------------------------------
# Mesin CBF (port sel 26 & 30 notebook)
# ---------------------------------------------------------------------------
def build_konten(p: Dict[str, Any]) -> str:
    """Dokumen konten per produk; field penciri diulang 2x (sesuai notebook)."""
    kategori = str(p.get("kategori") or "")
    jenis = str(p.get("jenis_produk") or "")
    aroma = str(p.get("aroma") or "")
    manfaat = str(p.get("manfaat") or "")
    bahan = str(p.get("komposisi") or "")
    cocok = str(p.get("kondisi_kulit") or "")
    nama = str(p.get("nama_produk") or "")
    return (kategori + " " + (jenis + " ") * 2 + (aroma + " ") * 2
            + manfaat + " " + bahan + " " + (cocok + " ") * 2 + nama)


class CBFEngine:
    def __init__(self, products: List[Dict[str, Any]]):
        self.products = products
        konten_bersih = [bersihkan_teks(build_konten(p)) for p in products]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, sublinear_tf=True)
        self.tfidf_matrix = self.vectorizer.fit_transform(konten_bersih)
        self.feat = np.array(self.vectorizer.get_feature_names_out())
        harga = [float(p.get("harga") or 0) for p in products if p.get("harga")]
        self.median_harga = float(np.median(harga)) if harga else 0.0

    def recommend(self, query: str, top_n: int = 3,
                  harga_maks: Optional[int] = None,
                  kata_harga: Optional[str] = None,
                  kategori: Optional[str] = None) -> List[Dict[str, Any]]:
        """Top-N produk paling mirip dengan query + alasan term yang cocok."""
        q_bersih = bersihkan_teks(ekspansi_query(query))
        if not q_bersih:
            return []

        q_vec = self.vectorizer.transform([q_bersih])
        skor = cosine_similarity(q_vec, self.tfidf_matrix).ravel()
        q_arr = q_vec.toarray().ravel()

        urutan = np.argsort(-skor)
        hasil = []
        for i in urutan:
            if skor[i] <= 0:
                break
            p = self.products[i]
            if not cocok_kategori(p, kategori):
                continue
            harga = float(p.get("harga") or 0)
            if harga_maks is not None and harga > harga_maks:
                continue
            if kata_harga == "murah" and harga > self.median_harga:
                continue
            if kata_harga == "mahal" and harga < self.median_harga:
                continue

            # alasan: term query yang juga berbobot pada produk (port notebook)
            p_arr = self.tfidf_matrix[int(i)].toarray().ravel()
            sama = np.where((q_arr > 0) & (p_arr > 0))[0]
            urut_term = sama[np.argsort(-p_arr[sama])][:4]
            alasan = ", ".join(self.feat[urut_term])

            hasil.append({"product": p, "skor": float(skor[i]), "alasan_term": alasan})
            if len(hasil) >= top_n:
                break
        return hasil


# ---------------------------------------------------------------------------
# Cache engine (dibangun sekali; invalidate saat admin mengubah produk)
# ---------------------------------------------------------------------------
_lock = threading.Lock()
_engine: Optional[CBFEngine] = None


def get_engine() -> CBFEngine:
    global _engine
    with _lock:
        if _engine is None:
            corpus = build_corpus()
            _engine = CBFEngine(corpus)
            logger.info(f"CBF engine dibangun: {len(corpus)} produk, "
                        f"{_engine.tfidf_matrix.shape[1]} fitur TF-IDF")
        return _engine


def invalidate() -> None:
    """Panggil setelah create/update/delete produk agar model dibangun ulang."""
    global _engine
    with _lock:
        _engine = None
