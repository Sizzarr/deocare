# pyrefly: ignore [missing-import]
# pyrefly: ignore [import-error]
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Initialize Config & Logging early
from core.config import origins

# Import routers
from routes.admin_routes import router as admin_router
from routes.product_routes import router as product_router
from routes.chat_routes import router as chat_router

app = FastAPI(title="Deocare Chatbot Recommendation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(admin_router, prefix="/admin", tags=["admin"])
app.include_router(product_router, prefix="/products", tags=["products"])
app.include_router(chat_router, tags=["chat"])

@app.get("/")
def root():
    return {
        "message": "Deocare Chatbot Recommendation API berjalan",
        "endpoints": ["/products", "/products/{product_id}", "/recommend", "/chat", "/admin/*"],
        "method": "CBF notebook skripsi: TF-IDF (ngram 1-2, sublinear) + Cosine Similarity, top-3",
        "fitur_konten": ["kategori", "jenis_produk x2", "aroma x2", "manfaat", "komposisi", "kondisi_kulit x2", "nama_produk"],
        "korpus": "katalog live Supabase + dataset riset notebook (70 produk deodoran)",
        "rule": "Sapaan/FAQ dijawab template; pesan lain diproses mesin CBF dengan deteksi budget (maks 30rb) dan kata harga (murah/mahal).",
    }
