"""Konfigurasi pytest.

Menyuntik env var dummy bila .env tidak tersedia (mis. CI) sehingga seluruh
test bisa berjalan offline — build_corpus otomatis fallback ke dataset riset
notebook jika Supabase tidak terjangkau.

Jalankan dari folder deocare-backend:
    venv/Scripts/python -m pytest tests/ -v
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("SUPABASE_URL", "https://dummy-project.supabase.co")
os.environ.setdefault("SUPABASE_KEY", "dummy-service-role-key")
os.environ.setdefault("JWT_SECRET", "test-jwt-secret")
os.environ.setdefault("JWT_REFRESH_SECRET", "test-refresh-secret")
