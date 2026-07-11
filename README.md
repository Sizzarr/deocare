# Deocare E-Commerce & Admin Panel

Sistem katalog produk Deocare lengkap dengan Admin Panel, integrasi Supabase, dan Chatbot Rekomendasi **Content-Based Filtering (CBF)** — mesin rekomendasinya adalah port 1:1 dari notebook penelitian skripsi `Skripsi_CBF_Chatbot_Rekomendasi_Produk.ipynb` (TF-IDF ngram 1-2 + sublinear TF + Cosine Similarity, preprocessing Sastrawi, top-3 + alasan term).

## ✨ Fitur Unggulan
- **Deo Asisten (CBF Engine)**: Chatbot rekomendasi memakai pipeline notebook skripsi — pembobotan field 2x (jenis, aroma, kondisi kulit), ekspansi sinonim, deteksi budget angka ("maks 30rb") dan kata harga ("murah"/"mahal"), menghasilkan top-3 produk + alasan kecocokan. Korpus = katalog live Supabase + dataset riset notebook (70 produk deodoran, `data/dataset_riset.json`); model di-cache dan dibangun ulang otomatis saat admin mengubah produk.
- **Stale-While-Revalidate Caching**: Memanfaatkan `localStorage` untuk merender katalog dan detail produk secara instan tanpa loading di kunjungan berikutnya.
- **Skeleton UI**: Tampilan kerangka animasi modern untuk transisi memuat data yang lebih elegan.
- **Admin Panel Pagination**: Mendukung pemuatan riwayat aktivitas (*history log*) secara bertahap menggunakan metode halaman.

## 📂 Struktur Proyek
Proyek ini dibagi menjadi 2 bagian utama:
- `deocare-frontend/` (Berisi antarmuka web HTML, CSS, JS murni tanpa framework besar)
- `deocare-backend/` (Berisi API server menggunakan Python FastAPI)

Berikut adalah struktur lengkap proyek ini:
```text
deocare-main/
├── README.md
├── database_schema.sql
├── .gitignore
├── deocare-backend/
│   ├── .env.example
│   ├── main.py
│   ├── requirements.txt
│   ├── vercel.json
│   ├── core/
│   │   ├── config.py
│   │   └── security.py
│   ├── data/
│   │   ├── nlp_constants.py      (konten template percakapan/FAQ)
│   │   └── dataset_riset.json    (70 produk deodoran dari notebook skripsi)
│   ├── routes/
│   │   ├── admin_routes.py
│   │   ├── product_routes.py
│   │   └── chat_routes.py
│   ├── schemas/
│   │   └── models.py
│   └── services/
│       ├── cbf_engine.py         (mesin CBF — port pipeline notebook)
│       └── conversation.py       (lapisan template sapaan/FAQ/info produk)
└── deocare-frontend/
    ├── admin.html
    ├── detail.html
    ├── index.html
    ├── katalog.html
    ├── rekomendasi.html
    ├── tentang.html
    ├── css/
    │   └── style.css
    └── js/
        ├── admin.js
        ├── config.js
        ├── detail.js
        ├── katalog.js
        └── rekomendasi.js
```

---

## 🚀 Panduan Setup Lengkap

### Tahap 1: Persiapan Database (Supabase)
1. Buat proyek baru di [Supabase](https://supabase.com/).
2. Buka menu **SQL Editor** di dashboard Supabase.
3. Buka file `database_schema.sql` (berada di folder utama proyek ini), copy seluruh isinya, lalu paste ke SQL Editor Supabase dan jalankan (Run).
4. Buka menu **Storage** di Supabase, buat *bucket* baru dengan nama **`deocare-images`**.
5. Pastikan bucket tersebut di-setting sebagai **Public**.

### Tahap 2: Setup Backend (Python)
1. Buka terminal/CMD, lalu masuk ke folder backend:
   ```bash
   cd deocare-backend
   ```
2. Buat *virtual environment* Python:
   ```bash
   python -m venv venv
   ```
3. Aktifkan *virtual environment*:
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`
4. Instal semua dependensi:
   ```bash
   pip install -r requirements.txt
   ```
5. *Copy* file `.env.example` menjadi `.env` lalu sesuaikan isinya:
   - Dapatkan `SUPABASE_URL` dari *Project Settings -> API*.
   - Dapatkan `SUPABASE_KEY` dari *Project Settings -> API* (Gunakan **`service_role`** secret, **bukan** anon/public key!).
6. (Opsional) Membuat Akun Admin Pertama:
   Buat file bernama `buat_admin.py` di dalam folder backend lalu isi dengan:
   ```python
   import bcrypt
   from core.config import supabase
   
   password = "password123".encode('utf-8')
   hashed = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')
   
   supabase.table("admins").insert({
       "username": "admin",
       "password_hash": hashed,
       "role": "superadmin"
   }).execute()
   print("Admin berhasil dibuat!")
   ```
   Lalu jalankan `python buat_admin.py` (Pastikan server backend tidak sedang menyala, atau jalankan di terminal baru).
7. Jalankan server backend:
   ```bash
   uvicorn main:app --reload
   ```
   *(Backend akan berjalan di `http://127.0.0.1:8000`)*

### Tahap 3: Setup Frontend
Frontend ini tidak memerlukan Node.js atau instalasi library rumit. Anda cukup menggunakan **Live Server** (ekstensi VS Code).
1. Buka folder `deocare-frontend` di VS Code.
2. Klik kanan pada file `index.html` dan pilih **Open with Live Server**.
3. Pastikan konfigurasi `API_BASE_URL` di dalam file `js/config.js` sudah mengarah ke backend Anda:
   ```javascript
   const API_BASE_URL = "http://127.0.0.1:8000";
   ```
4. Selesai! Web dapat diakses melalui browser Anda (biasanya di `http://127.0.0.1:5500`).

---

## 🔒 Catatan Keamanan
- File `.env` **dilarang** diunggah ke GitHub atau disebarkan secara publik karena memegang kendali penuh (service role) atas database Anda. 
- File `database_schema.sql` telah dirancang sedemikian rupa agar tidak menggunakan *Cascade Delete* pada riwayat produk guna melindungi jejak audit.
- Batasan upload gambar secara default dibatasi maksimal **5MB** di backend untuk mencegah kehabisan memori RAM.

---

## 🌐 Panduan Deployment (Vercel)

Karena proyek ini menggunakan arsitektur terpisah (Frontend statis & Backend FastAPI) dalam satu repositori (Monorepo), cara termudah untuk meng-*online*-kannya adalah dengan membuat 2 proyek terpisah di **Vercel**.

### Langkah 1: Deploy Backend (FastAPI)
1. Buat proyek baru di Vercel, lalu pilih repositori `deocare`.
2. Pada bagian **Root Directory**, tekan tombol "Edit" dan pilih folder **`deocare-backend`**.
3. Pada bagian **Environment Variables**, tambahkan `SUPABASE_URL`, `SUPABASE_KEY`, `JWT_SECRET`, dan `JWT_REFRESH_SECRET` (samakan nilainya dengan file `.env` lokal Anda).
4. Klik **Deploy**. Vercel otomatis membaca `vercel.json` dan menyalakan API Anda.
5. Catat URL Backend yang diberikan Vercel (misal: `https://deocare-backend-xxx.vercel.app`).

### Langkah 2: Deploy Frontend (HTML/JS)
1. Buat proyek baru lagi di Vercel, pilih repositori `deocare` yang sama.
2. Pada bagian **Root Directory**, kali ini pilih folder **`deocare-frontend`**.
3. Klik **Deploy**.
4. Setelah selesai, pastikan Anda mengubah variabel `API_BASE_URL` di dalam file `deocare-frontend/js/config.js` di GitHub agar mengarah ke URL Backend Vercel Anda yang baru, bukan lagi `http://127.0.0.1:8000`.

Selesai! Aplikasi Deocare Anda sudah bisa diakses secara publik.

---

## 📖 Panduan Pengguna (User Manual / Admin Guide)

Dokumen singkat ini dirancang untuk Admin yang mengelola katalog produk.

**Aturan Penambahan Produk:**
1. **Gambar Produk**: Pastikan ukuran gambar selalu **DI BAWAH 5MB**. Sangat disarankan untuk mengompres gambar (menjadi 100KB-300KB) dengan resolusi persegi (misal 800x800px) sebelum di-*upload*. Gambar yang terlalu besar akan membuat sistem kehabisan memori.
2. **Kondisi Kulit & Aroma**: Isi bagian ini dengan kata kunci yang deskriptif. Deo Asisten (Chatbot) akan membaca teks ini untuk mencocokkannya dengan pertanyaan pelanggan. 
   - *Contoh yang baik*: "Ketiak gelap, kulit sensitif, bau badan menyengat"
3. **Jenis Produk**: Secara otomatis, tabel akan mengelompokkan urutan produk berdasarkan jenisnya: `Spray -> Roll -> Batu Tawas`. Pastikan penulisan "Spray" atau "Batu Tawas" konsisten agar terurut dengan rapi.

**Riwayat (Audit Log):**
- Setiap penambahan, pengubahan (edit), atau penghapusan produk akan dicatat secara otomatis oleh sistem.
- Riwayat tidak akan bisa dihapus (kecuali langsung dari database Supabase) guna menjaga keamanan data dan jejak audit.

---

## 🔌 Dokumentasi API (API Reference)

Aplikasi ini menggunakan FastAPI yang sudah *self-documented*. Anda dapat melihat interaktif API Documentation di URL: 
- `http://127.0.0.1:8000/docs` (Swagger UI) atau
- `http://127.0.0.1:8000/redoc` (ReDoc)

Berikut adalah ringkasan daftar *endpoint* utama:

### Produk Publik
- `GET /products` - Mengambil daftar seluruh produk secara publik.
- `GET /products/{id}` - Mengambil detail satu produk secara spesifik.

### Kredensial & Admin Panel
- `POST /admin/login` - Menukarkan `username` & `password` dengan *Access Token* JWT.
- `POST /admin/refresh` - Memperbarui token JWT.
- `GET /admin/history` - Mengambil log aktivitas (mendukung parameter pagination `skip` & `limit`) (*memerlukan token*).
- `POST /admin/upload` - Mengunggah file gambar ke Supabase Storage (*memerlukan token*).
- `POST /admin/products` - Menambahkan produk baru ke database (*memerlukan token*).
- `PUT /admin/products/{id}` - Memperbarui data produk (*memerlukan token*).
- `DELETE /admin/products/{id}` - Menghapus data produk (*memerlukan token*).

### Deo Asisten (Chatbot)
- `POST /chat` - Menerima teks pesan pengguna (JSON: `{"message": "..."}`). Sapaan/FAQ/info produk dijawab template; pesan lain diproses mesin CBF (TF-IDF sublinear + Cosine Similarity, port notebook skripsi) yang membalas **top-3** produk paling cocok beserta skor (0-100%) dan alasan term yang match. Mendukung filter budget angka ("maks 30rb") dan kata harga ("murah"/"mahal").
- `POST /recommend` - Endpoint rekomendasi langsung (JSON: `{"query": "..."}`), memakai mesin CBF yang sama; berguna untuk pengujian/evaluasi skripsi.

### Catatan Keamanan Tambahan
- Jalankan ulang `database_schema.sql` di SQL Editor Supabase agar RLS aktif pada tabel `admins` dan `product_history` (mencegah pembacaan lewat anon key).
- Di produksi, set env var `FRONTEND_URL` pada project Vercel backend (daftar origin frontend, dipisah koma) agar CORS tidak terbuka untuk semua origin.
