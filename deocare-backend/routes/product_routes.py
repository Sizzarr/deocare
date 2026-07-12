from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any, Optional
from core.config import supabase, logger

router = APIRouter()

def get_products() -> List[Dict[str, Any]]:
    try:
        response = supabase.table("products").select("*").execute()
        products = response.data or []
        return products
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Gagal mengambil produk: {e}")
        raise HTTPException(status_code=500, detail="Kesalahan koneksi database")

@router.get("/")
def products(kategori: Optional[str] = None):
    data = get_products()
    if kategori:
        if kategori.lower() in ("skincare", "parfum"):
            data = [p for p in data if str(p.get("kategori") or "") == kategori.capitalize()]
        else:  # "deodoran" = semua selain Skincare/Parfum (nilai kategori lama bervariasi)
            data = [p for p in data if str(p.get("kategori") or "") not in ("Skincare", "Parfum")]
    return {
        "total": len(data),
        "data": data,
    }

@router.get("/{product_id}")
def product_detail(product_id: int):
    try:
        response = supabase.table("products").select("*").eq("id", product_id).execute()
    except Exception as e:
        logger.error(f"Gagal mengambil detail produk: {e}")
        raise HTTPException(status_code=500, detail="Kesalahan koneksi database")
    if not response.data:
        raise HTTPException(status_code=404, detail="Produk tidak ditemukan")
    return response.data[0]
