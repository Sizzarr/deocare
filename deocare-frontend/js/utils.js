// ============================================================
// Utilitas bersama Deocare — dimuat SETELAH config.js dan
// SEBELUM script halaman (katalog/detail/rekomendasi/admin).
// Sumber tunggal untuk escapeHTML, peta gambar lokal, dan
// resolusi gambar produk berdasarkan kata kunci nama/jenis/aroma.
// ============================================================

// Helper untuk mencegah XSS (Cross-Site Scripting)
function escapeHTML(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

const LOCAL_IMAGES = {
  skincare: "assets/img/product-skincare.svg",
  parfum: "assets/img/product-parfum.svg",
  lavender: "assets/img/product-lavender.png",
  blackOpium: "assets/img/product-black-opium.png",
  swifty: "assets/img/product-swifty.png",
  original: "assets/img/product-original.png",
  batuTawas: "assets/img/product-batu-tawas.png",
  batuTawasBunga: "assets/img/product-batu-tawas-bunga.png",
  batuTawasSegar: "assets/img/product-batu-tawas-segar.png",
  rollCrystal: "assets/img/product-roll-crystal.png",
  vanilla: "assets/img/product-vanilla.png",
  babyPowder: "assets/img/product-baby-powder.png",
  default: "assets/img/lavender-main.png"
};

// Pilih gambar lokal berdasarkan kata kunci gabungan (nama+jenis+aroma, lowercase).
// Produk kategori Skincare/Parfum (dataset riset) memakai placeholder statis.
// Catatan: cek "batu/tawas" SEBELUM "roll/crystal" karena ada produk bernama
// "Batu Tawas Natural Crystal" yang harus memakai gambar batu tawas.
function productImageByKey(key, kategori) {
  if (kategori === "Skincare") return LOCAL_IMAGES.skincare;
  if (kategori === "Parfum") return LOCAL_IMAGES.parfum;
  if (key.includes("black") || key.includes("opium")) return LOCAL_IMAGES.blackOpium;
  if (key.includes("lavender")) return LOCAL_IMAGES.lavender;
  if (key.includes("swifty")) return LOCAL_IMAGES.swifty;
  if (key.includes("vanilla")) return LOCAL_IMAGES.vanilla;
  if (key.includes("baby") || key.includes("powder")) return LOCAL_IMAGES.babyPowder;
  if (key.includes("batu") || key.includes("tawas")) {
    if (key.includes("bunga")) return LOCAL_IMAGES.batuTawasBunga;
    if (key.includes("segar")) return LOCAL_IMAGES.batuTawasSegar;
    return LOCAL_IMAGES.batuTawas;
  }
  if (key.includes("roll") || key.includes("crystal")) return LOCAL_IMAGES.rollCrystal;
  if (key.includes("original") || key.includes("non-fragrance")) return LOCAL_IMAGES.original;
  return LOCAL_IMAGES.default;
}
