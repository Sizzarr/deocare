TYPO_MAP = {
    # typo produk dan istilah umum
    "deodorant": "deodoran",
    "deodrant": "deodoran",
    "deodorantnya": "deodoran",
    "deodorannya": "deodoran",
    "deo": "deodoran",
    "ketek": "ketiak",
    "ketiaknya": "ketiak",
    "keringet": "keringat",
    "keringetan": "keringat",
    "keringatnya": "keringat",
    "murh": "murah",
    "murmer": "murah",
    "muraaah": "murah",
    "sensitip": "sensitif",
    "sensitive": "sensitif",
    "iritas": "iritasi",
    "gatel": "gatal",
    "gatell": "gatal",
    "lavneder": "lavender",
    "lavendar": "lavender",
    "babypowder": "baby powder",
    "blackopium": "black opium",
    "origina": "original",
    "fragnance": "fragrance",
    "nonfragrance": "non fragrance",

    # normalisasi imbuhan dan bahasa chat
    "produknya": "produk",
    "produkny": "produk",
    "jenisnya": "jenis",
    "jenisny": "jenis",
    "variannya": "varian",
    "varianya": "varian",
    "aromanya": "aroma",
    "wanginya": "wangi",
    "harganya": "harga",
    "manfaatnya": "manfaat",
    "komposisinya": "komposisi",
    "bahannya": "bahan",
    "kandungannya": "kandungan",
    "pakainya": "pakai",
    "pakenya": "pakai",
    "pake": "pakai",
    "gunain": "pakai",
    "menggunakan": "pakai",
    "pemakaian": "pakai",
    "caranya": "cara",
    "gimana": "bagaimana",
    "gmna": "bagaimana",
    "gmn": "bagaimana",
    "belinya": "beli",
    "beliin": "beli",
    "pesennya": "pesan",
    "pesanannya": "pesan",
    "rekomendasiin": "rekomendasi",
    "rekomendasikan": "rekomendasi",
    "saranin": "rekomendasi",
    "sarankan": "rekomendasi",
    "pilihin": "pilih",
    "aja": "saja",
    "yg": "yang",
}

PHRASE_REPLACEMENTS = {
    "bau ketiak": "bau badan",
    "ketiak bau": "bau badan",
    "ketek bau": "bau badan",
    "ketekku bau": "bau badan",
    "bau asem": "bau badan",
    "bau badan berlebih": "bau badan",
    "keringat berlebih": "keringat",
    "banyak keringat": "keringat",
    "anti keringat": "mengurangi keringat",
    "tanpa wangi": "tanpa aroma non fragrance original",
    "ga wangi": "tanpa aroma non fragrance original",
    "gak wangi": "tanpa aroma non fragrance original",
    "nggak wangi": "tanpa aroma non fragrance original",
    "tidak wangi": "tanpa aroma non fragrance original",
    "no fragrance": "tanpa aroma non fragrance original",
    "non fragrance": "tanpa aroma non fragrance original",
    "bebas aroma": "tanpa aroma non fragrance original",
    "wangi": "aroma",
    "harum": "aroma",
    "parfum": "aroma",
    "iritasi": "kulit sensitif",
    "merah": "kulit sensitif",
    "gatal": "kulit sensitif",
    "kulit gampang merah": "kulit sensitif",
    "kulit mudah iritasi": "kulit sensitif",
    "harga terjangkau": "murah hemat terjangkau",
    "hemat": "murah hemat terjangkau",
    "murah": "murah hemat terjangkau",
    "premium": "mahal premium",
    "tahan lama": "perlindungan 24 jam tahan lama",
    "tidak noda": "tidak meninggalkan noda",
    "bekas noda": "tidak meninggalkan noda",
    "noda baju": "tidak meninggalkan noda",
}

STOPWORDS = {
    "aku", "saya", "gw", "gue", "gua", "lu", "lo", "kamu", "min", "admin",
    "mau", "ingin", "pengen", "butuh", "tolong", "dong", "carikan", "cari",
    "produk", "yang", "untuk", "dengan", "dan", "atau", "di", "ke", "dari",
    "nih", "ya", "gitu", "saja", "sih", "banget", "lebih", "paling", "ada", "punya",
}

GREETING_WORDS = {
    "halo", "hai", "hello", "hi", "helo", "pagi", "siang", "sore", "malam", "assalamualaikum"
}

THANKS_WORDS = {
    "makasih",
    "terima kasih",
    "thanks",
    "thank you",
    "sip",
    "oke makasih",
    "ok makasih",
}

GOODBYE_WORDS = {
    "bye",
    "dadah",
    "sampai jumpa",
    "makasih bye",
}

INTENT_WORDS = {
    "cari", "carikan", "rekomendasi", "pilih", "cocok", "butuh",
    "mau", "ingin", "pengen", "saran", "sarankan",
    "bagus", "enak", "terbaik", "wangi", "laris", "seller"
}

PRODUCT_WORDS = {
    "deodoran", "deodorant", "deo", "tawas", "spray", "roll", "crystal", "kristal",
    "bau", "badan", "ketiak", "keringat", "murah", "hemat", "terjangkau", "sedang",
    "mahal", "premium", "lavender", "swifty", "baby", "powder", "vanilla", "black",
    "opium", "original", "tanpa", "aroma", "fragrance", "sensitif", "iritasi",
    "gatal", "noda", "harian", "natural", "alami", "parfum", "bulu", "berbulu",
    "bagus", "enak", "terbaik", "wangi", "laris", "seller"
}

RECOMMENDATION_PHRASES = [
    "produk untuk",
    "produk yang cocok",
    "yang cocok",
    "cocok untuk",
    "buat kulit",
    "untuk kulit",
    "untuk bau badan",
    "untuk keringat",
    "yang murah",
    "yang hemat",
    "yang aroma",
    "yang wangi",
    "yang tanpa aroma",
    "yang natural",
    "yang alami",
    "mau yang",
    "ingin yang",
    "butuh yang",
    "cari yang",
]

PRODUCT_LIST_PATTERNS = [
    "produk apa",
    "produk apa saja",
    "ada produk apa",
    "jenis produk",
    "jenis apa saja",
    "jenisnya apa",
    "macam produk",
    "varian produk",
    "pilihan produk",
    "deocare punya apa",
    "deocare jual apa",
    "jual apa",
    "barang apa",
    "tipe produk",
    "ada apa aja",
    "ada apa saja",
    "disini ada apa aja",
]

ABOUT_KEYWORDS = [
    "deocare itu apa",
    "apa itu deocare",
    "tentang deocare",
    "brand deocare",
    "deocare myeongban",
    "myeongban itu apa",
]

BOT_IDENTITY_KEYWORDS = [
    "kamu siapa",
    "kamu itu apa",
    "ini bot apa",
    "ini chatbot apa",
    "deo assistant itu apa",
    "assistant itu apa",
    "asisten apa",
    "bot apa",
]

BOT_CAPABILITY_KEYWORDS = [
    "kamu bisa apa",
    "bisa apa saja",
    "fitur kamu apa",
    "fitur bot",
    "apa saja yang bisa kamu lakukan",
    "apa yang bisa kamu bantu",
    "kamu bisa bantu apa",
    "bisa bantu saya",
    "bantu saya",
    "help",
    "tolong bantu",
    "ngapain aja",
    "ngapain saja",
    "bisa ngapain",
]

BOT_USAGE_KEYWORDS = [
    "cara pakai bot",
    "cara menggunakan bot",
    "cara pakai chatbot",
    "cara menggunakan chatbot",
    "cara tanya",
    "contoh pertanyaan",
    "contoh chat",
    "cara minta rekomendasi",
]

FAQ_KEYWORDS = {
    "cara pakai": "cara_pakai",
    "cara menggunakan": "cara_pakai",
    "dipakai": "cara_pakai",
    "pakainya": "cara_pakai",
    "pakai bagaimana": "cara_pakai",
    "berapa kali": "cara_pakai",
    "kulit sensitif aman": "keamanan",
    "aman": "keamanan",
    "efek samping": "keamanan",
    "beli dimana": "pembelian",
    "link beli": "pembelian",
    "cara beli": "pembelian",
    "shopee": "pembelian",
    "harga": "harga",
    "berapa harganya": "harga",
    "komposisi": "komposisi",
    "bahan": "komposisi",
    "kandungan": "komposisi",
    "parfum": "aroma",
}

FAQ_ANSWERS = {
    "cara_pakai": (
        "Gunakan Deocare pada ketiak yang bersih, sebaiknya setelah mandi atau sebelum beraktivitas. "
        "Untuk Spray, semprotkan secukupnya lalu tunggu sampai kering. "
        "Untuk Batu Tawas, basahi sedikit lalu gosok perlahan. "
        "Untuk Roll Crystal, oleskan langsung dan tunggu sampai kering."
    ),
    "keamanan": (
        "Untuk kulit sensitif, pilihan yang lebih aman adalah Deocare Spray karena cocok untuk semua jenis kulit. "
        "Batu Tawas Natural Crystal dan Roll Crystal tidak disarankan untuk kulit sensitif."
    ),
    "pembelian": (
        "Kamu bisa klik tombol Beli pada produk yang dipilih untuk menuju halaman pembelian di Shopee."
    ),
    "harga": (
        "Untuk kategori harga, Batu Tawas termasuk murah, Spray termasuk sedang, dan Roll Crystal termasuk mahal. "
        "Kalau cari yang paling hemat, Batu Tawas lebih cocok."
    ),
    "komposisi": (
        "Komposisi utama produk Deocare adalah bahan berbasis tawas seperti Crystal Alum atau Batu Tawas. "
        "Beberapa varian Spray juga memakai Natural Essential Oil sebagai sumber aroma."
    ),
    "aroma": (
        "Deocare memiliki varian Swifty, Baby Powder, Vanilla, Lavender, Black Opium, dan Original/Non Fragrance. "
        "Kalau ingin aroma lembut, pilih Baby Powder atau Lavender. Kalau ingin netral, pilih Original/Non Fragrance."
    ),
}

BOT_ANSWERS = {
    "bot_identity": (
        "Aku Deo Assistant, chatbot rekomendasi produk Deocare yang membantu mencocokkan kebutuhanmu dengan produk yang paling sesuai."
    ),
    "bot_capability": (
        "Aku bisa membantu memilih produk Deocare, menjelaskan perbedaan spray, batu tawas, dan roll crystal, "
        "memberi info cara pakai, serta membantu memilih berdasarkan aroma, jenis kulit, dan budget."
    ),
    "bot_usage": (
        "Tulis kebutuhanmu dengan kalimat biasa, misalnya cari deodoran murah, ingin aroma lavender, "
        "butuh produk tanpa aroma, atau rekomendasi untuk kulit sensitif."
    ),
    "thanks": (
        "Sama-sama. Kalau masih bingung pilih produk, tulis saja kebutuhanmu seperti aroma, budget, atau masalah yang ingin diatasi."
    ),
    "goodbye": (
        "Oke, sampai jumpa. Semoga kamu menemukan produk Deocare yang paling cocok."
    ),
}

TABLE_INFO = {
    "spray": {
        "nama_produk": "Deocare Myeongban Natural Deodorant Spray",
        "kategori": "Perawatan Tubuh, Deodoran",
        "jenis_produk": "Spray",
        "aroma": "Swifty, Baby Powder, Vanilla, Lavender, Black Opium, Original/Non Fragrance",
        "manfaat": (
            "Menghilangkan bau badan, memberikan perlindungan alami hingga 24 jam, "
            "tidak meninggalkan noda, dan membantu mencegah ketiak gelap."
        ),
        "komposisi": "Crystal Alum, Natural Essential Oil.",
        "jenis_kulit": "Semua jenis kulit.",
        "keterangan": "Membantu mengurangi keringat dan bau badan berlebih.",
    },
    "batu_tawas": {
        "nama_produk": "Deocare Myeongban Deodorant Batu Tawas Natural Crystal",
        "kategori": "Perawatan Tubuh, Deodoran",
        "jenis_produk": "Batu Tawas/Kristal",
        "aroma": "Alam, Bunga, Segar",
        "manfaat": (
            "Anti-bakteri, anti-jamur, anti-bau, anti-keringat, melembabkan, "
            "membantu mencegah bau badan dan bau ketiak."
        ),
        "komposisi": "Alum.",
        "jenis_kulit": "Tidak cocok untuk kulit sensitif.",
        "keterangan": "Deodoran batu tawas alami siap pakai, travel size, dan cocok digunakan sehari-hari.",
    },
    "roll_crystal": {
        "nama_produk": "Deocare Myeongban Natural Deodorant Roll Crystal",
        "kategori": "Perawatan Tubuh, Deodoran",
        "jenis_produk": "Roll/Kristal Tawas",
        "aroma": "Tanpa aroma / Original",
        "manfaat": (
            "Anti-bakteri, anti-jamur, anti-bau, anti-keringat, membantu memutihkan, "
            "anti alergi, tidak lengket, tidak meninggalkan noda, dan proteksi 24 jam."
        ),
        "komposisi": "Batu tawas.",
        "jenis_kulit": "Tidak cocok untuk jenis kulit sensitif dan berbulu lebat.",
        "keterangan": (
            "Deodoran tawas alami berbentuk kristal yang aman digunakan setiap hari, hemat, "
            "dan dapat membantu menghilangkan penyebab bau badan."
        ),
    },
}
