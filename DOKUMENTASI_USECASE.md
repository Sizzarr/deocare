# Dokumentasi Use Case

Dokumen ini memuat Use Case Diagram dari aplikasi Deocare untuk memperlihatkan batasan sistem dan interaksi aktor (Pengguna Umum & Admin) terhadap fitur yang tersedia.

```mermaid
flowchart LR
    %% Definisi Aktor
    User([🛒 Pengguna / Pelanggan])
    Admin([🛡️ Administrator])

    %% Batas Sistem (System Boundary)
    subgraph Deocare Web System
        direction TB
        
        %% Use Case Pengguna
        UC1(Melihat Katalog & Filter Produk)
        UC2(Berkonsultasi via Deo Asisten / Chatbot)
        UC3(Melihat Detail Spesifik Produk)
        UC4(Dialihkan ke Transaksi via Shopee)
        
        %% Use Case Admin
        UC5(Melakukan Login Kredensial)
        UC6(Manajemen Produk: Tambah, Edit, Hapus)
        UC7(Melihat Tabel Riwayat Log Aktivitas)
    end

    %% Relasi Pengguna (Pelanggan)
    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4

    %% Relasi Admin
    Admin --> UC5
    UC5 -.-> |Include / Setelah Login| UC6
    UC5 -.-> |Include / Setelah Login| UC7
    Admin --> UC1
```

### Penjelasan Aktor dan Use Case:

#### 1. Pengguna / Pelanggan
Adalah tamu yang mengunjungi situs web tanpa harus melakukan login. Mereka berhak mengakses fitur publik:
- **Melihat Katalog**: Menelusuri seluruh daftar produk deodoran dan memfilternya berdasarkan kategori atau rentang harga.
- **Konsultasi Deo Asisten**: Menggunakan fitur *Chatbot* bertenaga NLP untuk bertanya atau meminta rekomendasi sesuai dengan kondisi kulit (misalnya "ketiak gelap").
- **Transaksi Shopee**: Aplikasi ini tidak mengelola pembayaran secara internal; saat pengguna menekan tombol "Beli", mereka akan diarahkan langsung ke halaman *Checkout* di Shopee.

#### 2. Administrator
Adalah pihak manajemen Deocare yang mengontrol data produk.
- **Login**: Autentikasi awal menggunakan *Username* dan *Password* untuk mendapatkan *JWT Access Token*.
- **Manajemen Produk**: Mengendalikan database utama (CRUD: Create, Read, Update, Delete) yang informasinya akan langsung dibaca secara *realtime* oleh Chatbot maupun Katalog.
- **Tabel Riwayat**: Memantau siapa dan kapan terjadi pengubahan data (Audit Log) untuk keperluan keamanan operasional.
