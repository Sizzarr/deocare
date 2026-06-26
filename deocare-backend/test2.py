from main import recommend_products
results = recommend_products("gw mau cari yang murah apa ya")
for r in results:
    print(r["nama_produk"], r["score"], r["batasan_harga"])
