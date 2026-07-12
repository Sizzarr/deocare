"""Endpoint chatbot Deo Asisten.

Alur (sesuai rancangan produksi notebook bab 10.2):
1. Lapisan percakapan tipis (services/conversation.py) menjawab sapaan,
   FAQ, dan info produk memakai template.
2. Semua pesan lain diproses mesin CBF (services/cbf_engine.py) — pipeline
   TF-IDF + Cosine Similarity hasil port notebook penelitian — dengan
   deteksi budget angka ("maks 30rb") dan kata harga ("murah"/"mahal").
"""

from typing import Any, Dict

from fastapi import APIRouter

from schemas.models import ChatRequest, RecommendRequest
from services.cbf_engine import deteksi_harga, deteksi_kata_harga, deteksi_kategori, get_engine
from services.conversation import handle_smalltalk

router = APIRouter()

TOP_N = 3


def _format_product(item: Dict[str, Any]) -> Dict[str, Any]:
    p = item["product"]
    skor_persen = round(min(item["skor"], 1.0) * 100, 2)
    alasan = item["alasan_term"]
    return {
        "id": p.get("id"),
        "sumber": p.get("sumber", "katalog"),
        "nama_produk": p.get("nama_produk"),
        "kategori": p.get("kategori") or "Deodoran",
        "jenis_produk": p.get("jenis_produk"),
        "aroma": p.get("aroma"),
        "manfaat": p.get("manfaat"),
        "batasan_harga": p.get("batasan_harga"),
        "harga": p.get("harga"),
        "komposisi": p.get("komposisi"),
        "kondisi_kulit": p.get("kondisi_kulit"),
        "keterangan": p.get("keterangan"),
        "gambar_url": p.get("gambar_url"),
        "shopee_url": p.get("shopee_url"),
        "deskripsi_display": p.get("keterangan"),
        "score": skor_persen,
        "alasan": (f"Cocok karena fitur produknya paling dekat dengan kebutuhanmu "
                   f"(term yang cocok: {alasan})." if alasan else
                   "Cocok karena atribut produknya paling dekat dengan kebutuhan yang kamu tulis."),
    }


def _rekomendasi(query: str, top_n: int = TOP_N):
    engine = get_engine()
    harga_maks = deteksi_harga(query)
    kata_harga = deteksi_kata_harga(query) if harga_maks is None else None
    kategori = deteksi_kategori(query)
    hasil = engine.recommend(query, top_n=top_n, harga_maks=harga_maks,
                             kata_harga=kata_harga, kategori=kategori)
    return hasil, harga_maks, kategori


@router.post("/recommend")
def recommend(request: RecommendRequest):
    hasil, _, kategori = _rekomendasi(request.query)
    engine = get_engine()
    return {
        "query": request.query,
        "kategori_terdeteksi": kategori,
        "total_produk_dibandingkan": len(engine.products),
        "total_hasil": len(hasil),
        "top_n": TOP_N,
        "show_products": True,
        "results": [_format_product(h) for h in hasil],
    }


@router.post("/chat")
def chat(request: ChatRequest):
    message = request.message.strip()

    smalltalk = handle_smalltalk(message)
    if smalltalk is not None:
        return smalltalk

    hasil, harga_maks, kategori = _rekomendasi(message)

    if not hasil:
        return {
            "type": "clarification",
            "intent": "recommendation",
            "message": ("Maaf, aku belum menemukan produk yang cukup cocok. "
                        "Coba sebutkan jenis produk, kondisi kulit, aroma, atau budget "
                        "yang kamu inginkan, misalnya deodoran tawas untuk kulit sensitif maks 30rb."),
            "show_products": False,
            "products": [],
        }

    produk = [_format_product(h) for h in hasil]
    ket = f" {kategori.lower()}" if kategori else ""
    if harga_maks:
        ket += f" dengan budget maksimal Rp{harga_maks:,.0f}".replace(",", ".")

    return {
        "type": "recommendation",
        "intent": "recommendation",
        "kategori_terdeteksi": kategori,
        "message": f"Ini {len(produk)} produk{ket} yang paling cocok untuk kebutuhanmu.",
        "show_products": True,
        "products": produk,
    }
