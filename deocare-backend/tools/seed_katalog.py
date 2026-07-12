# -*- coding: utf-8 -*-
"""Seeding katalog Skincare & Parfum dari snapshot notebook skripsi.

Port 1:1 dari sel Data Integration notebook `Skripsi_CBF_Chatbot_Rekomendasi_Produk.ipynb`
(KAMUS_BAHAN/JENIS/AROMA/KONSENTRASI, cocokkan_kamus, angka_harga,
siapkan_skincare, siapkan_parfum) — dipetakan ke skema tabel `products`.

Pemakaian (dari folder deocare-backend):
    venv/Scripts/python tools/seed_katalog.py --dry-run          # pratinjau, tanpa insert
    venv/Scripts/python tools/seed_katalog.py                    # seed semua snapshot
    venv/Scripts/python tools/seed_katalog.py --limit 10         # batasi per kategori
Idempotent: baris yang (nama_produk, kategori)-nya sudah ada akan dilewati.
Rollback : DELETE FROM products WHERE kategori IN ('Skincare','Parfum');
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

DATA = Path(__file__).resolve().parent.parent / "data"

# ---------------------------------------------------------------------------
# Kamus pemetaan (port verbatim sel 13 notebook)
# ---------------------------------------------------------------------------
KAMUS_BAHAN = {
    "hyaluronic": ("melembapkan menghidrasi kulit kering", "kulit kering dehidrasi"),
    "sodium hyaluronate": ("melembapkan menghidrasi", "kulit kering dehidrasi"),
    "glycerin": ("melembapkan", "kulit kering"),
    "ceramide": ("memperkuat skin barrier melembapkan", "kulit kering sensitif"),
    "squalane": ("melembapkan menutrisi", "kulit kering"),
    "shea butter|butyrospermum": ("melembapkan menutrisi kulit sangat kering", "kulit kering kasar"),
    "urea": ("melembapkan menghaluskan kulit kasar", "kulit kering kasar"),
    "salicylic": ("mengatasi jerawat komedo membersihkan pori mengurangi minyak eksfoliasi", "kulit berminyak berjerawat"),
    "tea tree|melaleuca": ("mengatasi jerawat antibakteri", "kulit berjerawat berminyak"),
    "niacinamide": ("mencerahkan meratakan warna kulit mengontrol minyak", "kulit kusam berminyak"),
    "zinc": ("mengontrol minyak menenangkan", "kulit berminyak"),
    "charcoal|kaolin|bentonite|clay": ("membersihkan pori menyerap minyak detoks", "kulit berminyak"),
    "retinol": ("anti aging mengurangi kerutan garis halus regenerasi kulit", "kulit penuaan kerutan"),
    "peptide|collagen": ("anti aging mengencangkan", "kulit penuaan"),
    "ascorb|vitamin c": ("mencerahkan antioksidan menyamarkan noda", "kulit kusam"),
    "glycolic|lactic acid": ("eksfoliasi mengangkat sel kulit mati menghaluskan kulit kasar mencerahkan", "kulit kusam kasar"),
    "aloe": ("menenangkan melembapkan", "kulit sensitif iritasi"),
    "centella|cica": ("menenangkan meredakan kemerahan", "kulit sensitif iritasi"),
    "oatmeal|avena|colloidal": ("menenangkan meredakan gatal", "kulit sensitif"),
    "panthenol": ("menenangkan melembapkan memperbaiki kulit", "kulit sensitif kering"),
    "caffeine": ("mengurangi mata panda sembab", "area mata"),
    "snail": ("melembapkan memperbaiki tekstur kulit", "kulit kering kusam"),
    "spf|sunscreen|methoxyphenyl|salicylate": ("melindungi dari sinar uv matahari", "semua jenis kulit"),
    "tawas|alum": ("anti bakteri alami menghilangkan bau badan tanpa aluminium klorida sintetis", "kulit sensitif"),
}

KAMUS_JENIS = {
    "Moisturiser": "pelembap moisturizer krim wajah",
    "Serum": "serum essence",
    "Cleanser": "pembersih muka facial wash sabun cuci muka micellar",
    "Toner": "toner penyegar",
    "Mask": "masker wajah",
    "Exfoliator": "eksfoliator scrub pengangkat sel kulit mati",
    "Peel": "peeling eksfoliasi",
    "Eye Care": "perawatan mata eye cream krim mata",
    "Eye cream": "perawatan mata eye cream krim mata",
    "Oil": "face oil minyak wajah",
    "Mist": "face mist penyegar semprot",
    "Balm": "balm pelembap",
    "Treatment": "treatment perawatan khusus serum",
    "Sunscreen": "sunscreen tabir surya spf",
    "Body Wash": "sabun mandi pembersih badan",
    "Bath Salts": "garam mandi relaksasi",
    "Bath Oil": "minyak mandi relaksasi",
}

KAMUS_AROMA = {
    "vanilla|tonka|caramel|praline|honey|milk|pastry|almond|chocolate|cotton candy|butter":
        "manis gourmand vanila lembut",
    "citrus|bergamot|lemon|orange|grapefruit|lime": "segar citrus fresh",
    "marine|sea|aquatic|ocean|water": "segar aquatic cool fresh",
    "mint|eucalyptus|cold": "segar dingin cool mint",
    "rose|jasmine|peony|lily|floral|frangipani|ylang|tuberose|dahlia|violet|iris|freesia|orange blossom|tiare":
        "floral bunga feminin wangi lembut",
    "lavender": "lavender menenangkan soft",
    "musk": "musk lembut soft bersih",
    "powder": "powdery lembut soft bedak",
    "oud|cedar|sandalwood|vetiver|woody|leather|tobacco|patchouli|amberwood|driftwood":
        "woody kayu maskulin strong tahan lama",
    "amber|spice|spicy|cinnamon|cardamom|saffron|ginger": "hangat spicy amber strong",
    "apple|peach|berry|fruit|mango|passion|pear|blackcurrant|coconut|fig|grape":
        "fruity buah manis segar",
    "green|tea|grass|leaf|leaves": "green teh segar natural soft",
    "soap|clean|cotton|aloe": "bersih clean fresh soft",
    "champagne|rum": "mewah hangat",
}

KAMUS_KONSENTRASI = {
    "EDP": "eau de parfum tahan lama",
    "XDP": "extrait de parfum sangat pekat sangat tahan lama strong",
    "EDT": "eau de toilette ringan segar",
    "EDC": "eau de cologne ringan",
}

KURS_GBP_IDR = 20000  # asumsi kurs (sel 13 notebook)


def cocokkan_kamus(teks, kamus):
    """Kembalikan gabungan nilai kamus yang pola kuncinya muncul pada teks."""
    teks = str(teks).lower()
    hasil = []
    for pola, nilai in kamus.items():
        if re.search(pola, teks):
            hasil.append(nilai if isinstance(nilai, str) else " ".join(nilai))
    return hasil


def angka_harga(x):
    """Parse harga dari berbagai format ('£5.20', '159,000.00', 45000)."""
    s = re.sub(r"[^0-9.,]", "", str(x))
    if s.count(",") and s.count("."):
        s = s.replace(",", "")
    elif s.count(","):
        s = s.replace(",", "")
    try:
        return float(s)
    except ValueError:
        return None


def _unik(teks: str) -> str:
    return " ".join(dict.fromkeys(teks.split()))


def _potong(teks: str, maks: int) -> str:
    """Potong pada batas kata agar muat kolom VARCHAR."""
    teks = (teks or "").strip()
    if len(teks) <= maks:
        return teks
    return teks[:maks].rsplit(" ", 1)[0]


# ---------------------------------------------------------------------------
# Mapping ke skema tabel products (adaptasi siapkan_skincare/siapkan_parfum)
# ---------------------------------------------------------------------------
def map_skincare(r: dict) -> dict:
    bahan = str(r.get("clean_ingreds", ""))
    manfaat = _unik(" ".join(cocokkan_kamus(bahan, {k: v[0] for k, v in KAMUS_BAHAN.items()})))
    cocok = _unik(" ".join(cocokkan_kamus(bahan, {k: v[1] for k, v in KAMUS_BAHAN.items()})))
    tipe = str(r.get("product_type", "")).strip()
    harga = angka_harga(r.get("price"))
    return {
        "nama_produk": _potong(str(r.get("product_name", "")).strip(), 255),
        "kategori": "Skincare",
        "jenis_produk": _potong((KAMUS_JENIS.get(tipe, tipe.lower()) + " " + tipe).strip(), 100),
        "aroma": "",
        "manfaat": manfaat or "merawat kulit wajah",
        "komposisi": re.sub(r"[\[\]'\"]", "", bahan)[:400],
        "kondisi_kulit": _potong(cocok or "semua jenis kulit", 150),
        "keterangan": f"Produk {tipe or 'skincare'} dari dataset riset skincare (Kaggle) pada penelitian ini.",
        "harga": int(round(harga * KURS_GBP_IDR)) if harga else None,
        "gambar_url": "",
        "shopee_url": "",
    }


def map_parfum(r: dict) -> dict:
    notes = str(r.get("notes", ""))
    aroma_id = _unik(" ".join(cocokkan_kamus(notes, KAMUS_AROMA)))
    kons = str(r.get("concentration", "")).strip().upper()
    harga = angka_harga(r.get("price"))
    nama = f"{str(r.get('brand', '')).strip()} {str(r.get('variant', '')).strip()}".strip()
    return {
        "nama_produk": _potong(nama, 255),
        "kategori": "Parfum",
        "jenis_produk": _potong(("parfum " + KAMUS_KONSENTRASI.get(kons, kons.lower())).strip(), 100),
        "aroma": _potong((aroma_id + " " + re.sub(r"[,;]", " ", notes.lower())).strip(), 100),
        "manfaat": "mewangikan tubuh aroma wangi tahan lama meningkatkan percaya diri",
        "komposisi": notes.strip()[:400],
        "kondisi_kulit": "pria wanita unisex",
        "keterangan": (f"Parfum {kons} {r.get('size', '')} ml dari dataset riset parfum (Kaggle) "
                       f"pada penelitian ini. Karakter aroma: {aroma_id or 'khas'}."),
        "harga": int(round(harga)) if harga else None,
        "gambar_url": "",
        "shopee_url": "",
    }


def kategori_harga(rows: list) -> None:
    """batasan_harga per tertile harga di dalam kategorinya (murah/sedang/mahal)."""
    harga = sorted(r["harga"] for r in rows if r["harga"])
    if not harga:
        return
    t1 = harga[len(harga) // 3]
    t2 = harga[(2 * len(harga)) // 3]
    for r in rows:
        h = r["harga"] or 0
        r["batasan_harga"] = "murah" if h <= t1 else ("sedang" if h <= t2 else "mahal")


def build_rows(limit=None):
    skincare = json.loads((DATA / "snapshot_skincare.json").read_text(encoding="utf-8"))
    parfum = json.loads((DATA / "snapshot_parfum.json").read_text(encoding="utf-8"))
    if limit:
        skincare, parfum = skincare[:limit], parfum[:limit]
    rows_s = [map_skincare(r) for r in skincare]
    rows_p = [map_parfum(r) for r in parfum]
    kategori_harga(rows_s)
    kategori_harga(rows_p)
    return rows_s + rows_p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="pratinjau tanpa insert")
    ap.add_argument("--limit", type=int, default=None, help="batasi jumlah per kategori")
    args = ap.parse_args()

    rows = build_rows(args.limit)
    print(f"Total baris hasil mapping: {len(rows)} "
          f"(Skincare: {sum(1 for r in rows if r['kategori'] == 'Skincare')}, "
          f"Parfum: {sum(1 for r in rows if r['kategori'] == 'Parfum')})")

    if args.dry_run:
        for r in rows[:3] + rows[-3:]:
            print("-" * 70)
            for k, v in r.items():
                print(f"  {k:15}: {str(v)[:95]}")
        tanpa_harga = [r["nama_produk"] for r in rows if not r["harga"]]
        print("-" * 70)
        print(f"Baris tanpa harga: {len(tanpa_harga)} {tanpa_harga[:5]}")
        return

    from core.config import supabase
    existing = supabase.table("products").select("nama_produk, kategori") \
        .in_("kategori", ["Skincare", "Parfum"]).execute().data
    sudah = {(e["nama_produk"], e["kategori"]) for e in existing}
    baru = [r for r in rows if (r["nama_produk"], r["kategori"]) not in sudah]
    print(f"Sudah ada: {len(rows) - len(baru)} | Akan di-insert: {len(baru)}")
    if not baru:
        print("Tidak ada baris baru. Selesai.")
        return

    supabase.table("products").insert(baru).execute()
    supabase.table("product_history").insert({
        "product_id": None, "admin_id": None, "action": "create",
        "changes": {"new": {"nama_produk": f"[SEED RISET] {len(baru)} produk Skincare+Parfum dari snapshot notebook"}},
    }).execute()
    print(f"Berhasil insert {len(baru)} produk. Chatbot akan memuat ulang korpus otomatis.")


if __name__ == "__main__":
    main()
