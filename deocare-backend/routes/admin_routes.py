import datetime
import bcrypt
import re
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, BackgroundTasks
import jwt
from core.config import supabase, JWT_SECRET, JWT_REFRESH_SECRET, JWT_ALGORITHM, logger
from core.security import verify_token
from schemas.models import LoginRequest, RefreshRequest, ProductCreate, ProductUpdate
from services import cbf_engine

router = APIRouter()

@router.post("/login")
def login(request: LoginRequest):
    try:
        response = supabase.table("admins").select("*").eq("username", request.username).execute()
        admins = response.data
    except Exception as e:
        logger.error(f"DB Error login: {e}")
        raise HTTPException(status_code=500, detail="Kesalahan koneksi database")

    if not admins:
        raise HTTPException(status_code=401, detail="Username atau password salah")
    
    admin = admins[0]
    if not bcrypt.checkpw(request.password.encode('utf-8'), admin["password_hash"].encode('utf-8')):
        raise HTTPException(status_code=401, detail="Username atau password salah")
        
    access_exp = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=1)
    access_payload = {
        "sub": str(admin["id"]),
        "username": admin["username"],
        "exp": access_exp
    }
    access_token = jwt.encode(access_payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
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

@router.post("/refresh")
def refresh_token_endpoint(request: RefreshRequest):
    import warnings as _warnings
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

@router.post("/upload")
async def upload_image(file: UploadFile = File(...), admin: dict = Depends(verify_token)):
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File yang diunggah harus berupa gambar")
        
    # Validasi ukuran file (Max 5MB)
    MAX_FILE_SIZE = 5 * 1024 * 1024 # 5MB
    
    try:
        file_bytes = await file.read()
        if len(file_bytes) > MAX_FILE_SIZE:
            raise HTTPException(status_code=413, detail="Ukuran gambar maksimal 5MB. Silakan kompres gambar Anda.")
            
        timestamp = int(datetime.datetime.now(datetime.timezone.utc).timestamp())
        safe_filename = re.sub(r'[^a-zA-Z0-9_.-]', '_', file.filename)
        unique_filename = f"{timestamp}_{safe_filename}"
        
        supabase.storage.from_("deocare-images").upload(
            file=file_bytes,
            path=unique_filename,
            file_options={"content-type": file.content_type}
        )
        
        public_url = supabase.storage.from_("deocare-images").get_public_url(unique_filename)
        return {"url": public_url}
    except Exception as e:
        logger.error(f"Gagal upload: {e}")
        raise HTTPException(status_code=500, detail=f"Gagal mengunggah gambar: {str(e)}")

def log_history(product_id: int, admin_id: int, action: str, changes: dict):
    try:
        supabase.table("product_history").insert({
            "product_id": product_id,
            "admin_id": admin_id,
            "action": action,
            "changes": changes
        }).execute()
    except Exception as e:
        logger.error(f"Gagal log history: {e}")

@router.post("/products")
def create_product(product: ProductCreate, background_tasks: BackgroundTasks, admin: dict = Depends(verify_token)):
    product_dict = dict(product)
    try:
        response = supabase.table("products").insert(product_dict).execute()
        new_product = response.data[0]
        cbf_engine.invalidate()
        background_tasks.add_task(log_history, new_product["id"], int(admin["sub"]), "create", {"new": new_product})
        return new_product
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal menambah produk: {str(e)}")

@router.put("/products/{product_id}")
def update_product(product_id: int, product: ProductUpdate, background_tasks: BackgroundTasks, admin: dict = Depends(verify_token)):
    try:
        old_res = supabase.table("products").select("*").eq("id", product_id).execute()
        if not old_res.data:
            raise HTTPException(status_code=404, detail="Produk tidak ditemukan")
        old_product = old_res.data[0]
        
        product_dict = dict(product)
        response = supabase.table("products").update(product_dict).eq("id", product_id).execute()
        updated_product = response.data[0]
        cbf_engine.invalidate()

        changes = {"before": old_product, "after": updated_product}
        background_tasks.add_task(log_history, product_id, int(admin["sub"]), "update", changes)
        return updated_product
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal update produk: {str(e)}")

@router.delete("/products/{product_id}")
def delete_product(product_id: int, background_tasks: BackgroundTasks, admin: dict = Depends(verify_token)):
    try:
        old_res = supabase.table("products").select("*").eq("id", product_id).execute()
        if not old_res.data:
            raise HTTPException(status_code=404, detail="Produk tidak ditemukan")
        old_product = old_res.data[0]
        
        supabase.table("products").delete().eq("id", product_id).execute()
        cbf_engine.invalidate()
        background_tasks.add_task(log_history, product_id, int(admin["sub"]), "delete", {"deleted": old_product})
        return {"message": "Produk dihapus"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal menghapus produk: {str(e)}")

ADMIN_CACHE = {}

@router.get("/history")
def get_history(skip: int = 0, limit: int = 50, admin: dict = Depends(verify_token)):
    global ADMIN_CACHE
    try:
        hist_res = supabase.table("product_history").select("*", count="exact").order("created_at", desc=True).range(skip, skip + limit - 1).execute()
        total = hist_res.count if hist_res.count is not None else 0
        
        if not ADMIN_CACHE:
            admins_res = supabase.table("admins").select("id, username").execute()
            ADMIN_CACHE = {a["id"]: a["username"] for a in admins_res.data}
            
        results = []
        for h in hist_res.data:
            h["admin_name"] = ADMIN_CACHE.get(h["admin_id"], f"Admin #{h['admin_id']}")
            
            prod_name = "Unknown"
            if h["action"] == "create" and "new" in h["changes"]:
                prod_name = h["changes"]["new"].get("nama_produk", "")
            elif h["action"] == "update" and "after" in h["changes"]:
                prod_name = h["changes"]["after"].get("nama_produk", "")
            elif h["action"] == "delete" and "deleted" in h["changes"]:
                prod_name = h["changes"]["deleted"].get("nama_produk", "")
                
            h["product_name"] = prod_name
            results.append(h)
            
        return {
            "total": total,
            "data": results,
            "skip": skip,
            "limit": limit
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Gagal mengambil riwayat: {str(e)}")
