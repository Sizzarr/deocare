# Dokumentasi Flowchart Deocare

Dokumen ini memuat diagram alir (flowchart) dari dua sisi utama aplikasi Deocare: **Alur Navigasi Pengguna (User Journey)** dan **Logika Internal Chatbot Deo Asisten**.

---

## 1. Flowchart Alur Pengguna (User Journey)

Flowchart di bawah ini menjelaskan bagaimana seorang pengguna biasa (dan admin) bernavigasi di dalam website Deocare.

```mermaid
graph TD
    A[Mulai] --> B(Halaman Beranda / index.html)
    
    B --> C{Pilih Menu}
    
    C -->|Katalog Produk| D(Halaman Katalog)
    C -->|Deo Asisten| E(Halaman Rekomendasi / Chatbot)
    C -->|Tentang Kami| F(Halaman Tentang)
    C -->|Login Admin| G(Halaman Login)
    
    %% Alur Katalog
    D --> D1[Filter / Urutkan Produk]
    D1 --> D2[Lihat Daftar Produk]
    D2 --> D3{Aksi pada Produk}
    D3 -->|Klik Detail| H(Halaman Detail Produk)
    D3 -->|Klik Beli| I[Buka Tautan Shopee]
    
    %% Alur Chatbot
    E --> E1[Ketik Pesan / Pilih Prompt]
    E1 --> E2[Terima Balasan Bot]
    E2 --> E3{Ada Rekomendasi Produk?}
    E3 -->|Ya| E4[Tampilkan Produk di Chat]
    E3 -->|Tidak| E1
    E4 --> D3
    
    %% Alur Admin
    G --> G1{Validasi Kredensial?}
    G1 -->|Gagal| G(Halaman Login)
    G1 -->|Berhasil| J(Admin Panel)
    
    J --> J1[Kelola Produk: Tambah/Edit/Hapus]
    J --> J2[Lihat Riwayat Aktivitas]
    J --> J3[Keluar / Logout]
    J3 --> G
```

---

## 2. Flowchart Cara Kerja Deo Asisten (Chatbot NLP)

Flowchart ini menjelaskan apa yang terjadi di belakang layar *(backend)* saat pengguna mengirim pesan ke Deo Asisten. Sistem ini menggunakan **Natural Language Processing (NLP)** klasik dengan algoritma **TF-IDF & Cosine Similarity**.

```mermaid
graph TD
    User([Pengguna]) -->|Mengirim Pesan| API(API Endpoint: POST /chat)
    
    API --> NLP1[Preprocessing Teks]
    NLP1 --> |"Hapus tanda baca, huruf kecil, hapus stop words"| NLP2[Deteksi Intent / Maksud]
    
    NLP2 --> NLP3{Apakah pesan berupa <br>pertanyaan umum/sapaan?}
    
    %% Alur Non-Rekomendasi
    NLP3 -->|Ya| Ans1[Ambil Jawaban Statis dari nlp_constants.py]
    Ans1 --> Response1[Kirim Balasan Teks saja]
    
    %% Alur Rekomendasi
    NLP3 -->|"Tidak (Mencari Produk)"| ML1[Muat Data Produk dari Database]
    ML1 --> ML2[Ekstraksi Fitur Teks Produk]
    ML2 --> |"Gabungkan jenis, aroma, manfaat, dll"| ML3[Proses TF-IDF Vectorization]
    
    ML3 --> ML4[Hitung Cosine Similarity]
    ML4 --> |"Bandingkan Teks Produk vs Teks Pesan Pengguna"| ML5[Urutkan Skor Kemiripan dari Tertinggi]
    
    ML5 --> ML6{Apakah ada produk <br>dengan skor > 0?}
    
    ML6 -->|Tidak| Ans2[Balas: Maaf, tidak ada produk yang cocok]
    Ans2 --> Response1
    
    ML6 -->|Ya| Ans3[Ambil 3 Produk Teratas]
    Ans3 --> Response2[Kirim Balasan Teks + Data 3 Produk]
    
    Response1 --> Out([Tampilkan ke Pengguna])
    Response2 --> Out
```

### Penjelasan Singkat Logika Chatbot:
1. **Preprocessing**: Pesan pengguna dibersihkan agar komputer lebih mudah membacanya.
2. **Intent Matching**: Bot menebak apakah pengguna hanya menyapa ("Halo", "Siapa kamu?") atau mencari produk ("Aku butuh deodoran untuk ketiak sensitif").
3. **TF-IDF (Term Frequency-Inverse Document Frequency)**: Sebuah rumus matematika untuk menilai seberapa penting sebuah kata di dalam pesan pengguna dibandingkan dengan deskripsi produk yang ada di *database*.
4. **Cosine Similarity**: Rumus untuk mencari tingkat kecocokan (sudut kemiripan). Produk yang mendapat skor paling mendekati angka 1 adalah produk yang paling cocok dengan apa yang diketik oleh pengguna.
