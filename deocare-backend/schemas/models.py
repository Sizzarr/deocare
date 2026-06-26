from pydantic import BaseModel
from typing import Optional

class RecommendRequest(BaseModel):
    query: str
    # min_score dicabut dari request frontend agar aman

class ChatRequest(BaseModel):
    message: str
    # min_score dicabut dari request frontend agar aman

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

class ProductResponse(BaseModel):
    id: int
    nama_produk: str
    kategori: Optional[str] = None
    jenis_produk: Optional[str] = None
    aroma: Optional[str] = None
    manfaat: Optional[str] = None
    batasan_harga: Optional[str] = None
    harga: Optional[int] = None
    komposisi: Optional[str] = None
    kondisi_kulit: Optional[str] = None
    keterangan: Optional[str] = None
    gambar_url: Optional[str] = None
    shopee_url: Optional[str] = None
    created_at: Optional[str] = None
