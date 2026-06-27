import os
import logging
from dotenv import load_dotenv
from supabase import create_client, Client

# Konfigurasi standard logging untuk backend
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("deocare")

load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("SUPABASE_URL dan SUPABASE_KEY wajib diisi di file .env")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

FRONTEND_URL = os.getenv("FRONTEND_URL", "*")
origins = [url.strip() for url in FRONTEND_URL.split(",")] if FRONTEND_URL != "*" else ["*"]

JWT_SECRET = os.getenv("JWT_SECRET")
JWT_REFRESH_SECRET = os.getenv("JWT_REFRESH_SECRET")

if not JWT_SECRET or not JWT_REFRESH_SECRET:
    raise RuntimeError("JWT_SECRET dan JWT_REFRESH_SECRET wajib diisi di file .env")

JWT_ALGORITHM = "HS256"
