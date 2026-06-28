# Dokumentasi ERD (Entity Relationship Diagram)

Dokumen ini memuat diagram rancangan *database* relasional untuk sistem Deocare yang dibuat menggunakan Supabase. 

```mermaid
erDiagram
    ADMINS {
        int4 id PK
        text username "UNIQUE"
        text password_hash
        text role "DEFAULT 'admin'"
        timestamptz created_at
    }

    PRODUCTS {
        int8 id PK
        text nama_produk
        text kategori
        text jenis_produk
        text aroma
        text manfaat
        text batasan_harga
        int4 harga
        text komposisi
        text kondisi_kulit
        text keterangan
        text gambar_url
        text shopee_url
        timestamptz created_at
    }

    PRODUCT_HISTORY {
        int4 id PK
        int8 product_id "Bukan FK statis (mencegah Cascade Delete)"
        int4 admin_id FK "Mengacu ke ADMINS(id)"
        text action
        jsonb changes
        timestamptz created_at
    }

    %% Relasi
    ADMINS ||--o{ PRODUCT_HISTORY : "membuat riwayat (admin_id)"
    %% Relasi ke PRODUCTS sengaja tidak digambar (tidak ada garis) karena bukan Foreign Key murni
```

### Penjelasan Tabel:
1. **ADMINS**: Menyimpan data akun admin yang bisa masuk ke halaman *Dashboard*. Kolom `password_hash` berisi *password* yang sudah diacak secara aman menggunakan metode *Bcrypt*.
2. **PRODUCTS**: Merupakan tabel utama (inti) yang menampung seluruh detail produk yang akan dibaca oleh *Frontend Katalog* maupun oleh algoritma NLP *Chatbot* (seperti `manfaat`, `kondisi_kulit`, dan `aroma`).
3. **PRODUCT_HISTORY**: Tabel untuk fitur *Audit Log*. Tabel ini menyimpan setiap tindakan (Tambah/Edit/Hapus) yang dilakukan admin. Khusus pada `product_id`, tabel ini **tidak menggunakan aturan ketat (Cascade Foreign Key)** ke `PRODUCTS` agar data riwayat tidak ikut musnah ketika produk tersebut dihapus.
