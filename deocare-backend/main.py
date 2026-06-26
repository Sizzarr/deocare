# pyright: reportOptionalMemberAccess=false
# pyright: reportOperatorIssue=false
# pyright: reportReturnType=false
# pyright: reportOptionalSubscript=false
# pyright: reportIndexIssue=false
# pyright: reportArgumentType=false
# pyright: reportCallIssue=false
# pyright: reportAttributeAccessIssue=false

import os
import re
from typing import List, Dict, Any, Optional

# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
# pyrefly: ignore [missing-import]
from fastapi import FastAPI, HTTPException, Depends, UploadFile, File
# pyrefly: ignore [missing-import]
from fastapi.middleware.cors import CORSMiddleware
# pyrefly: ignore [missing-import]
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
# pyrefly: ignore [missing-import]
from pydantic import BaseModel
# pyrefly: ignore [missing-import]
from supabase import create_client, Client
# pyrefly: ignore [missing-import]
import jwt
# pyrefly: ignore [missing-import]
import bcrypt
import shutil
from pathlib import Path
# pyrefly: ignore [missing-import]
import datetime

# pyrefly: ignore [missing-import]
from sklearn.feature_extraction.text import TfidfVectorizer
# pyrefly: ignore [missing-import]
from sklearn.metrics.pairwise import cosine_similarity


try:
    # pyrefly: ignore [missing-import]
    from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

    stemmer = StemmerFactory().create_stemmer()
except Exception:
    stemmer = None


load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL dan SUPABASE_KEY wajib diisi di file .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

app = FastAPI(title="Deocare Chatbot Recommendation API")


FRONTEND_URL = os.getenv("FRONTEND_URL", "*")
origins = [url.strip() for url in FRONTEND_URL.split(",")] if FRONTEND_URL != "*" else ["*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class RecommendRequest(BaseModel):
    query: str
    min_score: float = 2.0


class ChatRequest(BaseModel):
    message: str
    min_score: float = 2.0

class LoginRequest(BaseModel):
    username: str
    password: str

class RefreshRequest(BaseModel):
    refresh_token: str

class ProductCreate(BaseModel):
    nama_produk: str
    kategori: str
    jenis_produk: str
    aroma: str
    manfaat: str
    batasan_harga: str
    harga: int
    komposisi: str
    kondisi_kulit: str
    keterangan: str
    gambar_url: str
    shopee_url: str

class ProductUpdate(BaseModel):
    nama_produk: str
    kategori: str
    jenis_produk: str
    aroma: str
    manfaat: str
    batasan_harga: str
    harga: int
    komposisi: str
    kondisi_kulit: str
    keterangan: str
    gambar_url: str
    shopee_url: str

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_REFRESH_SECRET = os.getenv("JWT_REFRESH_SECRET")

if not JWT_SECRET or not JWT_REFRESH_SECRET:
    raise RuntimeError("JWT_SECRET dan JWT_REFRESH_SECRET wajib diisi di file .env")

JWT_ALGORITHM = "HS256"
security = HTTPBearer()

import warnings as _warnings

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    print(f"[VERIFY] Token (first 30): {token[:30]}...")
    print(f"[VERIFY] JWT_SECRET: {JWT_SECRET[:10]}... (len={len(JWT_SECRET)})")
    try:
        with _warnings.catch_warnings():
            _warnings.simplefilter("ignore")
            payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        print(f"[VERIFY] OK! payload={payload}")
        return payload
    except Exception as e:
        print(f"[VERIFY] FAILED: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=401, detail=f"Token error: {type(e).__name__}")

@app.post("/admin/upload")
async def upload_image(file: UploadFile = File(...), credentials: HTTPAuthorizationCredentials = Depends(security)):
    admin = verify_token(credentials)
    
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File yang diunggah harus berupa gambar")
        
    try:
        file_bytes = await file.read()
        # Generate unique filename to avoid collisions
        timestamp = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
        safe_filename = re.sub(r'[^a-zA-Z0-9_.-]', '_', file.filename)
        unique_filename = f"{timestamp}_{safe_filename}"
        
        # Upload to Supabase Storage
        res = supabase.storage.from_("deocare-images").upload(
            file=file_bytes,
            path=unique_filename,
            file_options={"content-type": file.content_type}
        )
        
        # Get public URL
        public_url = supabase.storage.from_("deocare-images").get_public_url(unique_filename)
        
        return {"url": public_url}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Gagal mengunggah gambar: {str(e)}")


TYPO_MAP = {
    # typo produk dan istilah umum
    "deodorant": "deodoran",
    "deodrant": "deodoran",
    "deodorantnya": "deodoran",
    "deodorannya": "deodoran",
    "deo": "deodoran",
    "ketek": "ketiak",
    "ketiaknya": "ketiak",
    "keringet": "keringat",
    "keringetan": "keringat",
    "keringatnya": "keringat",
    "murh": "murah",
    "murmer": "murah",
    "muraaah": "murah",
    "sensitip": "sensitif",
    "sensitive": "sensitif",
    "iritas": "iritasi",
    "gatel": "gatal",
    "gatell": "gatal",
    "lavneder": "lavender",
    "lavendar": "lavender",
    "babypowder": "baby powder",
    "blackopium": "black opium",
    "origina": "original",
    "fragnance": "fragrance",
    "nonfragrance": "non fragrance",

    # normalisasi imbuhan dan bahasa chat
    "produknya": "produk",
    "produkny": "produk",
    "jenisnya": "jenis",
    "jenisny": "jenis",
    "variannya": "varian",
    "varianya": "varian",
    "aromanya": "aroma",
    "wanginya": "wangi",
    "harganya": "harga",
    "manfaatnya": "manfaat",
    "komposisinya": "komposisi",
    "bahannya": "bahan",
    "kandungannya": "kandungan",
    "pakainya": "pakai",
    "pakenya": "pakai",
    "pake": "pakai",
    "gunain": "pakai",
    "menggunakan": "pakai",
    "pemakaian": "pakai",
    "caranya": "cara",
    "gimana": "bagaimana",
    "gmna": "bagaimana",
    "gmn": "bagaimana",
    "belinya": "beli",
    "beliin": "beli",
    "pesennya": "pesan",
    "pesanannya": "pesan",
    "rekomendasiin": "rekomendasi",
    "rekomendasikan": "rekomendasi",
    "saranin": "rekomendasi",
    "sarankan": "rekomendasi",
    "pilihin": "pilih",
    "aja": "saja",
    "yg": "yang",
}


PHRASE_REPLACEMENTS = {
    "bau ketiak": "bau badan",
    "ketiak bau": "bau badan",
    "ketek bau": "bau badan",
    "ketekku bau": "bau badan",
    "bau asem": "bau badan",
    "bau badan berlebih": "bau badan",
    "keringat berlebih": "keringat",
    "banyak keringat": "keringat",
    "anti keringat": "mengurangi keringat",
    "tanpa wangi": "tanpa aroma non fragrance original",
    "ga wangi": "tanpa aroma non fragrance original",
    "gak wangi": "tanpa aroma non fragrance original",
    "nggak wangi": "tanpa aroma non fragrance original",
    "tidak wangi": "tanpa aroma non fragrance original",
    "no fragrance": "tanpa aroma non fragrance original",
    "non fragrance": "tanpa aroma non fragrance original",
    "bebas aroma": "tanpa aroma non fragrance original",
    "wangi": "aroma",
    "harum": "aroma",
    "parfum": "aroma",
    "iritasi": "kulit sensitif",
    "merah": "kulit sensitif",
    "gatal": "kulit sensitif",
    "kulit gampang merah": "kulit sensitif",
    "kulit mudah iritasi": "kulit sensitif",
    "harga terjangkau": "murah hemat terjangkau",
    "hemat": "murah hemat terjangkau",
    "murah": "murah hemat terjangkau",
    "premium": "mahal premium",
    "tahan lama": "perlindungan 24 jam tahan lama",
    "tidak noda": "tidak meninggalkan noda",
    "bekas noda": "tidak meninggalkan noda",
    "noda baju": "tidak meninggalkan noda",
}


STOPWORDS = {
    "aku", "saya", "gw", "gue", "gua", "lu", "lo", "kamu", "min", "admin",
    "mau", "ingin", "pengen", "butuh", "tolong", "dong", "carikan", "cari",
    "produk", "yang", "untuk", "dengan", "dan", "atau", "di", "ke", "dari",
    "nih", "ya", "gitu", "saja", "sih", "banget", "lebih", "paling", "ada", "punya",
}


GREETING_WORDS = {
    "halo", "hai", "hello", "hi", "helo", "pagi", "siang", "sore", "malam", "assalamualaikum"
}


THANKS_WORDS = {
    "makasih",
    "terima kasih",
    "thanks",
    "thank you",
    "sip",
    "oke makasih",
    "ok makasih",
}


GOODBYE_WORDS = {
    "bye",
    "dadah",
    "sampai jumpa",
    "makasih bye",
}


INTENT_WORDS = {
    "cari", "carikan", "rekomendasi", "pilih", "cocok", "butuh",
    "mau", "ingin", "pengen", "saran", "sarankan",
    "bagus", "enak", "terbaik", "wangi", "laris", "seller"
}


PRODUCT_WORDS = {
    "deodoran", "deodorant", "deo", "tawas", "spray", "roll", "crystal", "kristal",
    "bau", "badan", "ketiak", "keringat", "murah", "hemat", "terjangkau", "sedang",
    "mahal", "premium", "lavender", "swifty", "baby", "powder", "vanilla", "black",
    "opium", "original", "tanpa", "aroma", "fragrance", "sensitif", "iritasi",
    "gatal", "noda", "harian", "natural", "alami", "parfum", "bulu", "berbulu",
    "bagus", "enak", "terbaik", "wangi", "laris", "seller"
}


RECOMMENDATION_PHRASES = [
    "produk untuk",
    "produk yang cocok",
    "yang cocok",
    "cocok untuk",
    "buat kulit",
    "untuk kulit",
    "untuk bau badan",
    "untuk keringat",
    "yang murah",
    "yang hemat",
    "yang aroma",
    "yang wangi",
    "yang tanpa aroma",
    "yang natural",
    "yang alami",
    "mau yang",
    "ingin yang",
    "butuh yang",
    "cari yang",
]


PRODUCT_LIST_PATTERNS = [
    "produk apa",
    "produk apa saja",
    "ada produk apa",
    "jenis produk",
    "jenis apa saja",
    "jenisnya apa",
    "macam produk",
    "varian produk",
    "pilihan produk",
    "deocare punya apa",
    "deocare jual apa",
    "jual apa",
    "barang apa",
    "tipe produk",
    "ada apa aja",
    "ada apa saja",
    "disini ada apa aja",
]


ABOUT_KEYWORDS = [
    "deocare itu apa",
    "apa itu deocare",
    "tentang deocare",
    "brand deocare",
    "deocare myeongban",
    "myeongban itu apa",
]


BOT_IDENTITY_KEYWORDS = [
    "kamu siapa",
    "kamu itu apa",
    "ini bot apa",
    "ini chatbot apa",
    "deo assistant itu apa",
    "assistant itu apa",
    "asisten apa",
    "bot apa",
]


BOT_CAPABILITY_KEYWORDS = [
    "kamu bisa apa",
    "bisa apa saja",
    "fitur kamu apa",
    "fitur bot",
    "apa saja yang bisa kamu lakukan",
    "apa yang bisa kamu bantu",
    "kamu bisa bantu apa",
    "bisa bantu saya",
    "bantu saya",
    "help",
    "tolong bantu",
    "ngapain aja",
    "ngapain saja",
    "bisa ngapain",
]


BOT_USAGE_KEYWORDS = [
    "cara pakai bot",
    "cara menggunakan bot",
    "cara pakai chatbot",
    "cara menggunakan chatbot",
    "cara tanya",
    "contoh pertanyaan",
    "contoh chat",
    "cara minta rekomendasi",
]


FAQ_KEYWORDS = {
    "cara pakai": "cara_pakai",
    "cara menggunakan": "cara_pakai",
    "dipakai": "cara_pakai",
    "pakainya": "cara_pakai",
    "pakai bagaimana": "cara_pakai",
    "berapa kali": "cara_pakai",
    "kulit sensitif aman": "keamanan",
    "aman": "keamanan",
    "efek samping": "keamanan",
    "beli dimana": "pembelian",
    "link beli": "pembelian",
    "cara beli": "pembelian",
    "shopee": "pembelian",
    "harga": "harga",
    "berapa harganya": "harga",
    "komposisi": "komposisi",
    "bahan": "komposisi",
    "kandungan": "komposisi",
    "parfum": "aroma",
}


FAQ_ANSWERS = {
    "cara_pakai": (
        "Gunakan Deocare pada ketiak yang bersih, sebaiknya setelah mandi atau sebelum beraktivitas. "
        "Untuk Spray, semprotkan secukupnya lalu tunggu sampai kering. "
        "Untuk Batu Tawas, basahi sedikit lalu gosok perlahan. "
        "Untuk Roll Crystal, oleskan langsung dan tunggu sampai kering."
    ),
    "keamanan": (
        "Untuk kulit sensitif, pilihan yang lebih aman adalah Deocare Spray karena cocok untuk semua jenis kulit. "
        "Batu Tawas Natural Crystal dan Roll Crystal tidak disarankan untuk kulit sensitif."
    ),
    "pembelian": (
        "Kamu bisa klik tombol Beli pada produk yang dipilih untuk menuju halaman pembelian di Shopee."
    ),
    "harga": (
        "Untuk kategori harga, Batu Tawas termasuk murah, Spray termasuk sedang, dan Roll Crystal termasuk mahal. "
        "Kalau cari yang paling hemat, Batu Tawas lebih cocok."
    ),
    "komposisi": (
        "Komposisi utama produk Deocare adalah bahan berbasis tawas seperti Crystal Alum atau Batu Tawas. "
        "Beberapa varian Spray juga memakai Natural Essential Oil sebagai sumber aroma."
    ),
    "aroma": (
        "Deocare memiliki varian Swifty, Baby Powder, Vanilla, Lavender, Black Opium, dan Original/Non Fragrance. "
        "Kalau ingin aroma lembut, pilih Baby Powder atau Lavender. Kalau ingin netral, pilih Original/Non Fragrance."
    ),
}


BOT_ANSWERS = {
    "bot_identity": (
        "Aku Deo Assistant, chatbot rekomendasi produk Deocare yang membantu mencocokkan kebutuhanmu dengan produk yang paling sesuai."
    ),
    "bot_capability": (
        "Aku bisa membantu memilih produk Deocare, menjelaskan perbedaan spray, batu tawas, dan roll crystal, "
        "memberi info cara pakai, serta membantu memilih berdasarkan aroma, jenis kulit, dan budget."
    ),
    "bot_usage": (
        "Tulis kebutuhanmu dengan kalimat biasa, misalnya cari deodoran murah, ingin aroma lavender, "
        "butuh produk tanpa aroma, atau rekomendasi untuk kulit sensitif."
    ),
    "thanks": (
        "Sama-sama. Kalau masih bingung pilih produk, tulis saja kebutuhanmu seperti aroma, budget, atau masalah yang ingin diatasi."
    ),
    "goodbye": (
        "Oke, sampai jumpa. Semoga kamu menemukan produk Deocare yang paling cocok."
    ),
}


TABLE_INFO = {
    "spray": {
        "nama_produk": "Deocare Myeongban Natural Deodorant Spray",
        "kategori": "Perawatan Tubuh, Deodoran",
        "jenis_produk": "Spray",
        "aroma": "Swifty, Baby Powder, Vanilla, Lavender, Black Opium, Original/Non Fragrance",
        "manfaat": (
            "Menghilangkan bau badan, memberikan perlindungan alami hingga 24 jam, "
            "tidak meninggalkan noda, dan membantu mencegah ketiak gelap."
        ),
        "komposisi": "Crystal Alum, Natural Essential Oil.",
        "jenis_kulit": "Semua jenis kulit.",
        "keterangan": "Membantu mengurangi keringat dan bau badan berlebih.",
    },
    "batu_tawas": {
        "nama_produk": "Deocare Myeongban Deodorant Batu Tawas Natural Crystal",
        "kategori": "Perawatan Tubuh, Deodoran",
        "jenis_produk": "Batu Tawas/Kristal",
        "aroma": "Alam, Bunga, Segar",
        "manfaat": (
            "Anti-bakteri, anti-jamur, anti-bau, anti-keringat, melembabkan, "
            "membantu mencegah bau badan dan bau ketiak."
        ),
        "komposisi": "Alum.",
        "jenis_kulit": "Tidak cocok untuk kulit sensitif.",
        "keterangan": "Deodoran batu tawas alami siap pakai, travel size, dan cocok digunakan sehari-hari.",
    },
    "roll_crystal": {
        "nama_produk": "Deocare Myeongban Natural Deodorant Roll Crystal",
        "kategori": "Perawatan Tubuh, Deodoran",
        "jenis_produk": "Roll/Kristal Tawas",
        "aroma": "Tanpa aroma / Original",
        "manfaat": (
            "Anti-bakteri, anti-jamur, anti-bau, anti-keringat, membantu memutihkan, "
            "anti alergi, tidak lengket, tidak meninggalkan noda, dan proteksi 24 jam."
        ),
        "komposisi": "Batu tawas.",
        "jenis_kulit": "Tidak cocok untuk jenis kulit sensitif dan berbulu lebat.",
        "keterangan": (
            "Deodoran tawas alami berbentuk kristal yang aman digunakan setiap hari, hemat, "
            "dan dapat membantu menghilangkan penyebab bau badan."
        ),
    },
}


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


def get_products() -> List[Dict[str, Any]]:
    response = supabase.table("products").select("*").execute()
    products = response.data or []

    if not products:
        raise HTTPException(status_code=404, detail="Data produk masih kosong")

    return products


def build_product_text(product: Dict[str, Any]) -> str:
    """
    Fitur yang dipakai untuk TF-IDF + Cosine Similarity sesuai keputusan final:
    jenis_produk, aroma, manfaat, batasan_harga, dan keterangan.

    Kolom lain seperti nama_produk, kategori, harga, komposisi, kondisi_kulit,
    gambar_url, shopee_url, dan created_at tidak ikut dihitung sebagai fitur TF-IDF.
    """
    fields = [
        "jenis_produk",
        "aroma",
        "manfaat",
        "batasan_harga",
        "keterangan",
    ]

    combined_text = " ".join(str(product.get(field, "")) for field in fields)
    return normalize_text(combined_text)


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
    fields = [
        "kondisi_kulit",
        "keterangan",
    ]
    text = clean_symbols(" ".join(str(product.get(field, "")) for field in fields))
    has_warning = "tidak cocok" in text or "tidak disarankan" in text
    return has_warning and "sensitif" in text


def product_unsuitable_for_hairy_armpit(product: Dict[str, Any]) -> bool:
    fields = [
        "kondisi_kulit",
        "keterangan",
    ]
    text = clean_symbols(" ".join(str(product.get(field, "")) for field in fields))
    has_warning = "tidak cocok" in text or "tidak disarankan" in text
    return has_warning and ("berbulu" in text or "bulu lebat" in text)


def build_reason(product: Dict[str, Any], query: str) -> str:
    query_text = normalize_for_intent(query)
    query_normalized = normalize_text(query, use_stemming=False)
    reasons = []

    jenis = str(product.get("jenis_produk", ""))
    aroma = str(product.get("aroma", ""))
    batasan_harga = str(product.get("batasan_harga", ""))
    manfaat = clean_symbols(str(product.get("manfaat", "")))
    keterangan = clean_symbols(str(product.get("keterangan", "")))

    # Product text untuk alasan juga dibatasi ke fitur TF-IDF final.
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
        return (
            "Aku belum tahu produk mana yang kamu maksud. Coba tanya lebih spesifik, misalnya manfaat Spray, komposisi Batu Tawas, atau Roll Crystal cocok untuk kulit apa."
        )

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
        "bau badan",
        "bau ketiak",
        "baby powder",
        "black opium",
        "tanpa aroma",
        "kulit sensitif",
        "deodoran murah",
        "deodoran mahal",
        "yang mahal",
        "yang murah",
        "batu tawas",
        "spray lavender",
        "roll crystal",
        "non fragrance",
    ]

    return bool(words.intersection(PRODUCT_WORDS)) or contains_any_phrase(text, phrase_signals)


def is_recommendation_query(text: str) -> bool:
    words = set(text.split())
    has_direct_intent = bool(words.intersection(INTENT_WORDS))
    has_phrase_intent = contains_any_phrase(text, RECOMMENDATION_PHRASES)
    
    # If they use direct intent or phrases, and mention products, it's a recommendation
    if (has_direct_intent or has_phrase_intent) and has_product_signal(text):
        return True
        
    # If they just type traits without explicit verbs (e.g. "kalau yang mahal apa ya")
    # we should still treat it as a recommendation if they mention product signals.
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

    # Pertanyaan info produk harus dijawab teks saja, bukan menampilkan card produk.
    if is_table_info_question(text):
        return "table_info"

    # FAQ juga tidak menampilkan produk, kecuali user jelas meminta rekomendasi.
    if any(keyword in text for keyword in FAQ_KEYWORDS.keys()) and not is_recommendation_query(text):
        return "faq"

    # Produk baru muncul kalau user jelas meminta dicari/dipilihkan.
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
        # Disiapkan agar frontend lama yang masih membaca deskripsi_display tidak langsung rusak.
        "deskripsi_display": keterangan,
        "score": round(float(score) * 100, 2),
        "alasan": build_reason(product, query),
    }


def recommend_products(query: str, min_score: float = 2.0) -> List[Dict[str, Any]]:
    user_query = normalize_text(query)

    if not user_query:
        raise HTTPException(status_code=400, detail="Input rekomendasi tidak boleh kosong")

    products = get_products()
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
        
        # Strict price filtering
        if is_murah_query and "mahal" in harga_norm:
            continue
        if is_mahal_query and "murah" in harga_norm:
            continue
            
        if sensitive_query:
            if product_unsuitable_for_sensitive(product):
                continue
            else:
                score += 0.2  # Boost if suitable

        if hairy_query:
            if product_unsuitable_for_hairy_armpit(product):
                continue
            else:
                score += 0.2  # Boost if suitable

        score_percent = round(float(score) * 100, 2)

        if score_percent < min_score:
            continue

        results.append(format_product(product, score, query))

    results = sorted(results, key=lambda item: item["score"], reverse=True)

    return results


@app.get("/")
def root():
    return {
        "message": "Deocare Chatbot Recommendation API berjalan",
        "endpoints": ["/products", "/products/{product_id}", "/recommend", "/chat", "/admin/*"],
        "method": "NLP klasik + TF-IDF + Cosine Similarity tanpa API AI eksternal",
        "fitur_tfidf": ["jenis_produk", "aroma", "manfaat", "batasan_harga", "keterangan"],
        "rule": "Produk hanya ditampilkan jika user meminta rekomendasi. Pertanyaan umum dijawab dengan teks.",
    }

# ==========================================
# ADMIN ENDPOINTS (Auth, CRUD, History)
# ==========================================

@app.post("/admin/login")
def login(request: LoginRequest):
    response = supabase.table("admins").select("*").eq("username", request.username).execute()
    admins = response.data
    if not admins:
        raise HTTPException(status_code=401, detail="Username atau password salah")
    
    admin = admins[0]
    if not bcrypt.checkpw(request.password.encode('utf-8'), admin["password_hash"].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Username atau password salah")
        
    # Access token (1 jam)
    access_exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)
    access_payload = {
        "sub": str(admin["id"]),
        "username": admin["username"],
        "exp": access_exp
    }
    access_token = jwt.encode(access_payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
    # Refresh token (7 hari)
    refresh_exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=7)
    refresh_payload = {
        "sub": str(admin["id"]),
        "username": admin["username"],
        "exp": refresh_exp
    }
    refresh_token = jwt.encode(refresh_payload, JWT_REFRESH_SECRET, algorithm=JWT_ALGORITHM)
    
    return {
        "token": access_token, 
        "refresh_token": refresh_token,
        "username": admin["username"]
    }

@app.post("/admin/refresh")
def refresh_token_endpoint(request: RefreshRequest):
    try:
        with _warnings.catch_warnings():
            _warnings.simplefilter("ignore")
            payload = jwt.decode(request.refresh_token, JWT_REFRESH_SECRET, algorithms=[JWT_ALGORITHM])
            
        access_exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)
        new_payload = {
            "sub": payload["sub"],
            "username": payload["username"],
            "exp": access_exp
        }
        new_access_token = jwt.encode(new_payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
        return {"token": new_access_token}
    except Exception:
        raise HTTPException(status_code=401, detail="Refresh token tidak valid atau kadaluarsa")

def log_history(product_id: int, admin_id: int, action: str, changes: dict):
    supabase.table("product_history").insert({
        "product_id": product_id,
        "admin_id": admin_id,
        "action": action,
        "changes": changes
    }).execute()

@app.post("/admin/products")
def create_product(product: ProductCreate, admin: dict = Depends(verify_token)):
    product_dict = dict(product)
    response = supabase.table("products").insert(product_dict).execute()
    new_product = response.data[0]
    
    log_history(new_product["id"], int(admin["sub"]), "create", {"new": new_product})
    return new_product

@app.put("/admin/products/{product_id}")
def update_product(product_id: int, product: ProductUpdate, admin: dict = Depends(verify_token)):
    old_res = supabase.table("products").select("*").eq("id", product_id).execute()
    if not old_res.data:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan")
    old_product = old_res.data[0]
    
    product_dict = dict(product)
    response = supabase.table("products").update(product_dict).eq("id", product_id).execute()
    updated_product = response.data[0]
    
    changes = {"before": old_product, "after": updated_product}
    log_history(product_id, int(admin["sub"]), "update", changes)
    return updated_product

@app.delete("/admin/products/{product_id}")
def delete_product(product_id: int, admin: dict = Depends(verify_token)):
    old_res = supabase.table("products").select("*").eq("id", product_id).execute()
    if not old_res.data:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan")
    old_product = old_res.data[0]
    
    supabase.table("products").delete().eq("id", product_id).execute()
    
    log_history(product_id, int(admin["sub"]), "delete", {"deleted": old_product})
    return {"message": "Produk dihapus"}

@app.get("/admin/history")
def get_history(admin: dict = Depends(verify_token)):
    hist_res = supabase.table("product_history").select("*").order("created_at", desc=True).limit(50).execute()
    admins_res = supabase.table("admins").select("id, username").execute()
    
    admin_map = {a["id"]: a["username"] for a in admins_res.data}
    
    results = []
    for h in hist_res.data:
        h["admin_name"] = admin_map.get(h["admin_id"], f"Admin #{h['admin_id']}")
        
        prod_name = "Unknown"
        if h["action"] == "create" and "new" in h["changes"]:
            prod_name = h["changes"]["new"].get("nama_produk", "")
        elif h["action"] == "update" and "after" in h["changes"]:
            prod_name = h["changes"]["after"].get("nama_produk", "")
        elif h["action"] == "delete" and "deleted" in h["changes"]:
            prod_name = h["changes"]["deleted"].get("nama_produk", "")
            
        h["product_name"] = prod_name
        results.append(h)
        
    return results


@app.get("/products")
def products():
    data = get_products()
    return {
        "total": len(data),
        "data": data,
    }


@app.get("/products/{product_id}")
def product_detail(product_id: int):
    response = supabase.table("products").select("*").eq("id", product_id).single().execute()

    if not response.data:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan")

    return response.data


@app.post("/recommend")
def recommend(request: RecommendRequest):
    results = recommend_products(
        query=request.query,
        min_score=request.min_score,
    )

    return {
        "query": request.query,
        "total_produk_dibandingkan": len(get_products()),
        "total_hasil": len(results),
        "min_score": request.min_score,
        "show_products": True,
        "results": results,
    }


@app.post("/chat")
def chat(request: ChatRequest):
    message = request.message.strip()
    intent = detect_intent(message)

    if intent == "empty":
        return {
            "type": "fallback",
            "intent": intent,
            "message": "Tulis pertanyaan atau kebutuhan produk dulu ya.",
            "show_products": False,
            "products": [],
        }

    if intent == "greeting":
        return {
            "type": "chat",
            "intent": intent,
            "message": "Halo, aku Deo Assistant. Aku bisa bantu kamu memilih produk Deocare yang cocok sesuai kebutuhanmu.",
            "show_products": False,
            "products": [],
        }

    if intent == "thanks":
        return {
            "type": "chat",
            "intent": intent,
            "message": BOT_ANSWERS["thanks"],
            "show_products": False,
            "products": [],
        }

    if intent == "goodbye":
        return {
            "type": "chat",
            "intent": intent,
            "message": BOT_ANSWERS["goodbye"],
            "show_products": False,
            "products": [],
        }

    if intent == "bot_identity":
        return {
            "type": "info",
            "intent": intent,
            "message": BOT_ANSWERS["bot_identity"],
            "show_products": False,
            "products": [],
        }

    if intent == "bot_capability":
        return {
            "type": "info",
            "intent": intent,
            "message": BOT_ANSWERS["bot_capability"],
            "show_products": False,
            "products": [],
        }

    if intent == "bot_usage":
        return {
            "type": "info",
            "intent": intent,
            "message": BOT_ANSWERS["bot_usage"],
            "show_products": False,
            "products": [],
        }

    if intent == "about_brand":
        return {
            "type": "info",
            "intent": intent,
            "message": (
                "Deocare 명반° adalah deodorant natural berbahan dasar tawas yang membantu mengurangi bau badan dan membuat tubuh tetap segar saat beraktivitas."
            ),
            "show_products": False,
            "products": [],
        }

    if intent == "table_info":
        return {
            "type": "info",
            "intent": intent,
            "message": get_table_info_answer(message),
            "show_products": False,
            "products": [],
        }

    if intent == "faq":
        return {
            "type": "faq",
            "intent": intent,
            "message": get_faq_answer(message),
            "show_products": False,
            "products": [],
        }

    if intent == "recommendation":
        results = recommend_products(
            query=message,
            min_score=request.min_score,
        )

        if not results:
            return {
                "type": "clarification",
                "intent": intent,
                "message": (
                    "Aku belum menemukan produk yang cukup sesuai. Coba tulis lebih spesifik, misalnya deodoran murah, aroma lavender, tanpa aroma, atau untuk bau badan."
                ),
                "show_products": False,
                "products": [],
            }

        return {
            "type": "recommendation",
            "intent": intent,
            "message": f"Aku menemukan {len(results)} produk Deocare yang sesuai dengan kebutuhanmu.",
            "show_products": True,
            "products": results,
        }

    return {
        "type": "fallback",
        "intent": intent,
        "message": (
            "Aku belum menangkap kebutuhanmu. Coba tulis lebih spesifik, misalnya ingin deodorant murah, kulit sensitif, tidak suka wangi, atau ingin spray yang praktis."
        ),
        "show_products": False,
        "products": [],
    }
