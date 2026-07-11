# Adendum Dokumentasi Teknis Deocare 명반°

> Pembaruan untuk `Dokumentasi_Teknis_Deocare_Updated.docx` — salin bagian di bawah
> ke bab yang sesuai. Mencakup seluruh perubahan Fase 0–5 (Juli 2026).

---

## Bab 2 (Tech Stack) — koreksi & tambahan

- **Rekomendasi**: mesin diganti menjadi port 1:1 pipeline notebook penelitian
  `Skripsi_CBF_Chatbot_Rekomendasi_Produk.ipynb` — TF-IDF `ngram_range=(1,2)`,
  `min_df=1`, `sublinear_tf=True` + Cosine Similarity, output top-3.
- **Koreksi**: tidak ada Dockerfile pada repo; deployment sepenuhnya via Vercel.
- **Koreksi**: token admin disimpan di `sessionStorage` (bukan `localStorage`).

## Bab 4 (Struktur Folder) — file baru/berubah

```
deocare-backend/
├── data/
│   ├── nlp_constants.py     # kini hanya konten template percakapan/FAQ
│   └── dataset_riset.json   # BARU: 70 produk deodoran dari notebook skripsi
├── services/
│   ├── cbf_engine.py        # BARU: mesin CBF (menggantikan nlp_service.py)
│   └── conversation.py      # BARU: lapisan template sapaan/FAQ/info produk
├── tests/                   # BARU: test suite pytest (36+ uji)
└── requirements-dev.txt     # BARU: dependency testing
deocare-frontend/
└── js/utils.js              # BARU: escapeHTML, LOCAL_IMAGES, productImageByKey
                             #        (menghapus duplikasi di 4 file JS)
```

`services/nlp_service.py` **dihapus** — seluruh logika lama (typo map, sinonim
frasa, intent scoring, fit TF-IDF per request, bonus skor +0.2) digantikan.

## Bab 8 (Backend) — perilaku baru

| Komponen | Sebelum | Sesudah |
|---|---|---|
| Fit TF-IDF | Ulang setiap request, query ikut korpus | Sekali per instance pada korpus produk saja; query di-`transform()`; cache di-invalidate saat CRUD produk |
| Korpus | Katalog Supabase saja | Katalog Supabase + dataset riset notebook (duplikat Deocare difilter) |
| Output | Semua produk lolos threshold 2% | Top-3 + alasan berupa term TF-IDF yang match |
| Skor | Bisa >100% (bonus +0.2) | Murni cosine, valid 0–100% |
| Budget | Hanya kata murah/mahal | + parsing angka: "maks 30rb", "budget 200 ribu"; murah/mahal memakai median harga korpus |
| Audit log | BackgroundTasks (rawan hilang di serverless) | Sinkron sebelum response |

## Bab 10 (API) — perubahan endpoint

- `POST /chat` — respons rekomendasi selalu top-3; field `sumber`
  (`katalog`/`riset`) ditambahkan pada tiap produk; jumlah produk pada pesan
  selalu sama dengan jumlah kartu.
- `POST /recommend` — memakai mesin CBF yang sama (berguna untuk evaluasi skripsi).
- `POST /admin/login` — rate limit: maks 5 percobaan gagal/5 menit per
  (IP, username) → HTTP 429.
- `POST /admin/upload` — validasi magic bytes (JPEG/PNG/GIF/WebP) → 400 jika
  bukan gambar asli; ukuran >5MB → 413 (sebelumnya keliru 500).
- `GET /products/{id}` — produk tidak ada → 404 (sebelumnya keliru 500).

## Bab 11 (Alur Chatbot) — alur baru

```
Pesan user
  └─ conversation.py (template): empty/greeting/thanks/goodbye/identitas/
     kapabilitas/cara pakai bot/about_brand/table_info/FAQ
       └─ selain itu → cbf_engine.py:
            ekspansi_query(SINONIM) → deteksi_harga & kata harga →
            bersihkan_teks (Sastrawi, stopword ID+EN) →
            TF-IDF transform → cosine → filter harga/kulit sensitif/berbulu →
            top-3 + alasan term → JSON ke frontend
```

Aturan intent penting: permintaan produk ("mau/cari/rekomendasi…") selalu
menang atas template info, kecuali pesan jelas bertanya informasi
("bedanya", "apa itu", "dimana").

## Bab 12 (Keamanan) — tambahan

- RLS **aktif** pada `admins` dan `product_history` (tanpa policy publik) —
  tabel tidak dapat dibaca via anon key Supabase. ✅ diterapkan di produksi.
- CORS dibatasi via env `FRONTEND_URL` (produksi: `https://deocare.vercel.app`).
  ✅ diterapkan di produksi.
- Rate limit login + validasi magic bytes upload (lihat Bab 10).
- Pesan error 500 tidak lagi menyertakan detail exception internal.

## Bab 14 (Testing) — test suite permanen

`deocare-backend/tests/` (pytest, bisa jalan offline):
`test_cbf_engine.py` (dataset, preprocessing, top-3, filter budget/murah),
`test_conversation.py` (13 intent + 5 regresi), `test_admin_utils.py`
(riwayat NULL-guard, rate limit, magic bytes).
Jalankan: `venv/Scripts/python -m pytest tests/ -v`

## Bab 15 (Resolved Issues) — daftar isu yang diselesaikan

1. 404/413 berubah 500 (exception tertelan) — fixed Fase 3.
2. Intent "bantu saya pilih deodoran" salah dijawab kapabilitas bot — fixed Fase 1.
3. Intent "mau spray aroma lavender" salah dijawab info varian — fixed Fase 2.
4. Skor kecocokan bisa >100% — fixed Fase 1 (murni cosine).
5. Jumlah produk di pesan ≠ jumlah kartu (threshold ganda FE/BE) — fixed Fase 1.
6. Riwayat crash saat `changes` NULL / admin terhapus — fixed Fase 3.
7. Audit log berisiko hilang di serverless — fixed Fase 3 (sinkron).
8. Tabel `admins` terbuka tanpa RLS — fixed Fase 3 (+ eksekusi SQL produksi).
9. CORS terbuka `*` — fixed (env `FRONTEND_URL`).
10. Duplikasi `escapeHTML`/`LOCAL_IMAGES`/branch gambar di 4 file JS — fixed
    Fase 5 (`js/utils.js`); urutan cek batu-tawas vs roll-crystal diseragamkan.
11. Deployment Vercel terblokir (email commit tak dikenal GitHub) — fixed
    (identitas git device → `apaajadigital@users.noreply.github.com`).
