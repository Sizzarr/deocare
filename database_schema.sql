-- Supabase SQL Template for Deocare 
-- Copy dan Paste seluruh kode ini ke dalam menu SQL Editor di Supabase Anda, lalu klik "Run"

-- 1. Tabel Admins
CREATE TABLE IF NOT EXISTS public.admins (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(50) DEFAULT 'admin' NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 2. Tabel Products
CREATE TABLE IF NOT EXISTS public.products (
    id SERIAL PRIMARY KEY,
    nama_produk VARCHAR(255) NOT NULL,
    kategori VARCHAR(100),
    jenis_produk VARCHAR(100),
    aroma VARCHAR(100),
    manfaat TEXT,
    batasan_harga VARCHAR(50),
    harga INTEGER,
    komposisi TEXT,
    kondisi_kulit VARCHAR(150),
    keterangan TEXT,
    gambar_url TEXT,
    shopee_url TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 3. Tabel Product History (Audit Log)
-- Catatan Keamanan: product_id sengaja TIDAK menggunakan Foreign Key constraint 
-- agar jika suatu produk dihapus, riwayat aktivitasnya di tabel ini tidak ikut terhapus otomatis (Cascade).
CREATE TABLE IF NOT EXISTS public.product_history (
    id SERIAL PRIMARY KEY,
    product_id INTEGER, 
    admin_id INTEGER REFERENCES public.admins(id) ON DELETE SET NULL,
    action VARCHAR(50) NOT NULL,
    changes JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT timezone('utc'::text, now()) NOT NULL
);

-- 4. Pengaturan Row Level Security (RLS)
-- Mengizinkan akses publik untuk BACA (SELECT) pada tabel products
ALTER TABLE public.products ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "Public can view products" ON public.products;
CREATE POLICY "Public can view products"
ON public.products FOR SELECT USING (true);

-- KEAMANAN PENTING: aktifkan RLS pada tabel admins dan product_history
-- TANPA policy publik apa pun. Tanpa ini, tabel bisa dibaca siapa saja lewat
-- REST API bawaan Supabase memakai anon key (termasuk password_hash admin!).
-- Backend tidak terpengaruh karena memakai service_role key (bypass RLS).
ALTER TABLE public.admins ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.product_history ENABLE ROW LEVEL SECURITY;

-- Catatan: Karena backend FastAPI Anda menggunakan `service_role` key,
-- backend akan otomatis membypass RLS untuk aksi INSERT, UPDATE, dan DELETE.
