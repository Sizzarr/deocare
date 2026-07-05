const detailContainer = document.getElementById("detailContainer");
const loading = document.getElementById("loading");

const LOCAL_IMAGES = {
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

const params = new URLSearchParams(window.location.search);
const productId = params.get("id");

function getProductImage(product) {
  const image = product.gambar_url || product.image_url || product.gambar || "";
  if (image && image !== "placeholder-canva.jpg") {
    if (image.startsWith("http") || image.startsWith("assets/") || image.startsWith("./") || image.startsWith("../")) {
      return image;
    }
  }

  const key = `${getShortName(product)} ${product.jenis_produk || ""} ${product.aroma || ""}`.toLowerCase();
  if (key.includes("black") || key.includes("opium")) return LOCAL_IMAGES.blackOpium;
  if (key.includes("lavender")) return LOCAL_IMAGES.lavender;
  if (key.includes("swifty")) return LOCAL_IMAGES.swifty;
  if (key.includes("vanilla")) return LOCAL_IMAGES.vanilla;
  if (key.includes("baby") || key.includes("powder")) return LOCAL_IMAGES.babyPowder;
  if (key.includes("roll") || key.includes("crystal")) return LOCAL_IMAGES.rollCrystal;
  if (key.includes("batu") || key.includes("tawas")) {
    if (key.includes("bunga")) return LOCAL_IMAGES.batuTawasBunga;
    if (key.includes("segar")) return LOCAL_IMAGES.batuTawasSegar;
    return LOCAL_IMAGES.batuTawas;
  }
  if (key.includes("original")) return LOCAL_IMAGES.original;
  return LOCAL_IMAGES.default;
}

function formatPrice(value) {
  const numberValue = Number(value || 0);
  return `Rp${numberValue.toLocaleString("id-ID")}`;
}

async function fetchProductDetail() {
  if (!productId) {
    showError("ID produk tidak ditemukan.");
    return;
  }

  const cacheKey = `deocare_product_${productId}_cache`;
  const cachedDataStr = localStorage.getItem(cacheKey);
  let hasRenderedCache = false;

  // 1. Tampilkan dari Cache jika ada
  if (cachedDataStr) {
    try {
      const productCache = JSON.parse(cachedDataStr);
      renderProductDetail(productCache);
      hasRenderedCache = true;
      loading.classList.add("d-none");
    } catch (e) {
      console.warn("Cache rusak, memuat ulang...");
    }
  }

  // 2. Tampilkan Skeleton jika tidak ada Cache
  if (!hasRenderedCache) {
    loading.classList.remove("d-none");
    document.getElementById("detailContainer").classList.add("d-none");
  }

  // 3. Fetch data terbaru di background
  try {
    const response = await fetch(`${API_BASE_URL}/products/${productId}`);
    const product = await response.json();

    if (!response.ok) {
      throw new Error(product.detail || "Gagal memuat detail produk.");
    }

    const newCacheStr = JSON.stringify(product);
    
    // Perbarui tampilan hanya jika data berbeda atau belum dirender
    if (newCacheStr !== cachedDataStr || !hasRenderedCache) {
      localStorage.setItem(cacheKey, newCacheStr);
      renderProductDetail(product);
    }
  } catch (error) {
    if (!hasRenderedCache) {
      showError(error.message);
    }
  } finally {
    loading.classList.add("d-none");
  }
}

function getShortName(product) {
  const fullName = product.nama_produk || "Produk Deocare";
  const jenis = (product.jenis_produk || "").toLowerCase();
  const aroma = (product.aroma || "");
  
  if (jenis.includes("spray")) {
    if (aroma.toLowerCase().includes("original") || aroma.toLowerCase().includes("non")) return "Spray Original";
    return `Spray ${aroma}`;
  }
  if (jenis.includes("batu") || fullName.toLowerCase().includes("batu tawas")) {
    return `Batu Tawas ${aroma}`;
  }
  if (jenis.includes("roll") || fullName.toLowerCase().includes("roll")) {
    return "Roll Crystal Original";
  }
  
  return fullName;
}

function renderProductDetail(product) {
  const imageUrl = getProductImage(product);
  const mainDescription = product.keterangan || product.manfaat || "Produk Deocare berbahan dasar tawas.";
  const shortName = getShortName(product);

  detailContainer.classList.remove("d-none");

  detailContainer.innerHTML = `
    <div class="detail-layout">
      <div class="detail-img-col">
        <img src="${imageUrl}" style="width: 100%; height: auto; display: block;" alt="${escapeHTML(shortName)}">
      </div>

      <div class="detail-info-col">
        <div style="margin-bottom: 16px;">
          <span class="badge">${escapeHTML(product.jenis_produk || "Produk")}</span>
          <span class="badge" style="background:var(--secondary-color); color:var(--text-main); margin-left: 8px; text-transform: capitalize;">${escapeHTML(product.batasan_harga || "-")}</span>
        </div>

        <h1 class="section-title" style="margin-bottom: 16px;">${escapeHTML(shortName)}</h1>

        <p class="card-desc" style="font-size: 18px; margin-bottom: 24px;">
          ${escapeHTML(mainDescription)}
        </p>

        <h3 style="font-size: 28px; color: var(--primary-dark); margin-bottom: 32px;">
          ${formatPrice(product.harga)}
        </h3>

        <div class="card mb-4" style="padding: 24px;">
          <h4 style="margin-bottom: 16px; font-size: 18px;">Informasi Produk</h4>
          <div class="grid-2" style="gap: 16px;">
            <div>
              <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 4px;">Kategori</p>
              <p style="font-weight: 500;">${escapeHTML(product.kategori || "Deodoran")}</p>
            </div>
            <div>
              <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 4px;">Jenis Produk</p>
              <p style="font-weight: 500;">${escapeHTML(product.jenis_produk || "-")}</p>
            </div>
            <div>
              <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 4px;">Aroma</p>
              <p style="font-weight: 500;">${escapeHTML(product.aroma || "-")}</p>
            </div>
            <div>
              <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 4px;">Batasan Harga</p>
              <p style="font-weight: 500; text-transform: capitalize;">${escapeHTML(product.batasan_harga || "-")}</p>
            </div>
            <div>
              <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 4px;">Kondisi Kulit</p>
              <p style="font-weight: 500;">${escapeHTML(product.kondisi_kulit || "-")}</p>
            </div>
          </div>
        </div>

        <div class="card mb-4" style="padding: 24px;">
          <h4 style="margin-bottom: 16px; font-size: 18px;">Manfaat</h4>
          <p class="card-desc mb-0">${escapeHTML(product.manfaat || "-")}</p>
        </div>

        <div class="card mb-4" style="padding: 24px;">
          <h4 style="margin-bottom: 16px; font-size: 18px;">Komposisi</h4>
          <p class="card-desc mb-0">${escapeHTML(product.komposisi || "-")}</p>
        </div>

        <div class="card mb-5" style="padding: 24px;">
          <h4 style="margin-bottom: 16px; font-size: 18px;">Keterangan</h4>
          <p class="card-desc mb-0">${escapeHTML(product.keterangan || "-")}</p>
        </div>

        <div class="d-flex gap-3 flex-wrap">
          <a href="katalog.html" class="btn btn-outline" style="min-width: 180px;">Kembali</a>
          <a href="${product.shopee_url || '#'}" target="_blank" class="btn btn-primary" style="flex: 1;">Beli di Shopee</a>
        </div>
      </div>
    </div>
  `;
}

function showError(message) {
  loading.classList.add("d-none");

  detailContainer.classList.remove("d-none");
  detailContainer.innerHTML = `
    <div style="background: #fff1f0; border: 1px solid #ffccc7; border-radius: 12px; color: #cf1322; padding: 24px; margin-bottom: 24px; text-align: center;">
      ${escapeHTML(message)}
    </div>

    <div class="text-center">
      <a href="katalog.html" class="btn btn-primary">Kembali ke Katalog</a>
    </div>
  `;
}

function escapeHTML(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

fetchProductDetail();
