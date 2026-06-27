# Dokumentasi ERD (Entity Relationship Diagram)

Dokumen ini memuat diagram rancangan *database* relasional untuk sistem Deocare yang dibuat menggunakan Supabase. 

```mermaid
erDiagram
    ADMINS {
        integer id PK
        varchar username "UNIQUE"
        varchar password_hash
        varchar role "DEFAULT 'admin'"
        timestamp created_at
    }

    PRODUCTS {
        integer id PK
        varchar nama_produk
        varchar kategori
        varchar jenis_produk
        varchar aroma
        text manfaat
        varchar batasan_harga
        integer harga
        text komposisi
        varchar kondisi_kulit
        text keterangan
        text gambar_url
        text shopee_url
        timestamp created_at
    }

    PRODUCT_HISTORY {
        integer id PK
        integer product_id "Bukan FK statis (mencegah Cascade Delete)"
        integer admin_id FK "Mengacu ke ADMINS(id)"
        varchar action
        jsonb changes
        timestamp created_at
    }

    %% Relasi
    ADMINS ||--o{ PRODUCT_HISTORY : "membuat riwayat (admin_id)"
    PRODUCTS ||--o{ PRODUCT_HISTORY : "memiliki riwayat (product_id)"
```

### Penjelasan Tabel:
1. **ADMINS**: Menyimpan data akun admin yang bisa masuk ke halaman *Dashboard*. Kolom `password_hash` berisi *password* yang sudah diacak secara aman menggunakan metode *Bcrypt*.
2. **PRODUCTS**: Merupakan tabel utama (inti) yang menampung seluruh detail produk yang akan dibaca oleh *Frontend Katalog* maupun oleh algoritma NLP *Chatbot* (seperti `manfaat`, `kondisi_kulit`, dan `aroma`).
3. **PRODUCT_HISTORY**: Tabel untuk fitur *Audit Log*. Tabel ini menyimpan setiap tindakan (Tambah/Edit/Hapus) yang dilakukan admin. Khusus pada `product_id`, tabel ini **tidak menggunakan aturan ketat (Cascade Foreign Key)** ke `PRODUCTS` agar data riwayat tidak ikut musnah ketika produk tersebut dihapus.
