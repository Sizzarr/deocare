from fastapi import APIRouter, HTTPException
from typing import List, Dict, Any
from core.config import supabase, logger

router = APIRouter()

def get_products() -> List[Dict[str, Any]]:
    try:
        response = supabase.table("products").select("*").execute()
        products = response.data or []
        
        if not products:
            raise HTTPException(status_code=404, detail="Data produk masih kosong")
            
        return products
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Gagal mengambil produk: {e}")
        raise HTTPException(status_code=500, detail="Kesalahan koneksi database")

@router.get("/")
def products():
    data = get_products()
    return {
        "total": len(data),
        "data": data,
    }

@router.get("/{product_id}")
def product_detail(product_id: int):
    try:
        response = supabase.table("products").select("*").eq("id", product_id).single().execute()
        if not response.data:
            raise HTTPException(status_code=404, detail="Produk tidak ditemukan")
        return response.data
    except Exception as e:
        logger.error(f"Gagal mengambil detail produk: {e}")
        raise HTTPException(status_code=500, detail="Kesalahan koneksi database atau produk tidak ada")
