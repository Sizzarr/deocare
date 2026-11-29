const detailContainer = document.getElementById("detailContainer");
const loading = document.getElementById("loading");

// LOCAL_IMAGES & escapeHTML: lihat js/utils.js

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
  return productImageByKey(key, product.kategori);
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

  // Dynamic SEO & Metadata
  document.title = `${shortName} | Deocare Myeongban`;
  const metaDesc = document.querySelector('meta[name="description"]');
  if (metaDesc) metaDesc.setAttribute('content', `${shortName}: ${mainDescription.slice(0, 150)}`);

  let canonicalEl = document.querySelector('link[rel="canonical"]');
  if (!canonicalEl) {
    canonicalEl = document.createElement('link');
    canonicalEl.rel = 'canonical';
    document.head.appendChild(canonicalEl);
  }
  canonicalEl.href = `https://deocare.vercel.app/detail.html?id=${productId}`;

  const ogTitle = document.querySelector('meta[property="og:title"]');
  if (ogTitle) ogTitle.content = `${shortName} | Deocare Myeongban`;
  const ogDesc = document.querySelector('meta[property="og:description"]');
  if (ogDesc) ogDesc.content = mainDescription.slice(0, 150);
  const fullImgUrl = imageUrl.startsWith("http") ? imageUrl : `https://deocare.vercel.app/${imageUrl.replace(/^\.?\/?/, "")}`;
  const ogImg = document.querySelector('meta[property="og:image"]');
  if (ogImg) ogImg.content = fullImgUrl;
  const ogUrl = document.querySelector('meta[property="og:url"]');
  if (ogUrl) ogUrl.content = canonicalEl.href;

  let productSchemaScript = document.getElementById("productSchema");
  if (!productSchemaScript) {
    productSchemaScript = document.createElement("script");
    productSchemaScript.id = "productSchema";
    productSchemaScript.type = "application/ld+json";
    document.head.appendChild(productSchemaScript);
  }
  try {
    productSchemaScript.textContent = JSON.stringify({
      "@context": "https://schema.org/",
      "@type": "Product",
      "name": shortName,
      "image": [fullImgUrl],
      "description": mainDescription,
      "brand": {
        "@type": "Brand",
        "name": "Deocare Myeongban"
      },
      "offers": {
        "@type": "Offer",
        "url": canonicalEl.href,
        "priceCurrency": "IDR",
        "price": Number(product.harga || 0),
        "availability": "https://schema.org/InStock"
      }
    });
  } catch (err) {
    console.warn("Gagal membuat schema product:", err);
  }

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
          ${product.shopee_url
            ? `<a href="${escapeHTML(product.shopee_url)}" target="_blank" rel="noopener" class="btn btn-primary" style="flex: 1;">Beli di Shopee</a>`
            : `<span class="btn btn-outline" style="flex: 1; cursor: default; opacity: .7;">Produk dataset riset — tidak dijual</span>`}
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

fetchProductDetail();
