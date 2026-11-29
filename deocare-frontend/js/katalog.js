// Halaman kategori (Fase 6): deodoran (default) | skincare | parfum via ?kategori=
const PAGE_KATEGORI = (new URLSearchParams(window.location.search).get("kategori") || "deodoran").toLowerCase();

const productList = document.getElementById("productList");
const loading = document.getElementById("loading");
const productCount = document.getElementById("productCount");
const productNotice = document.getElementById("productNotice");
const sortSelect = document.getElementById("sortSelect");
const priceMin = document.getElementById("priceMin");
const priceMax = document.getElementById("priceMax");
const clearFilters = document.getElementById("clearFilters");
const aromaAll = document.getElementById("aromaAll");
const categoryLinks = document.querySelectorAll(".category-link");
const aromaChecks = document.querySelectorAll('input[name="aroma"]');
const skinChecks = document.querySelectorAll('input[name="skin"]');

const SHOPEE_URL = "https://shopee.co.id/-DEOCARE-MYEONGBAN-Deodorant-Tawas-Natural-Spray-100-ml-Organik-Alami-Ketiak-Mengatasi-Bau-Badan-i.118068309.4971998857?xptdk=0be55d09-9994-4c6a-b2ca-a632b6962521";

// LOCAL_IMAGES & escapeHTML: lihat js/utils.js

const FALLBACK_PRODUCTS = [
  {
    id: 4,
    nama_produk: "Spray Lavender",
    jenis_produk: "Spray",
    aroma: "Lavender",
    harga: 11500,
    batasan_harga: "sedang",
    kondisi_kulit: "sensitif, keringat berlebih",
    keterangan: "Aroma floral lembut untuk rasa segar dan tenang sepanjang hari.",
    shopee_url: SHOPEE_URL
  },
  {
    id: 5,
    nama_produk: "Spray Black Opium",
    jenis_produk: "Spray",
    aroma: "Black Opium",
    harga: 11500,
    batasan_harga: "sedang",
    kondisi_kulit: "keringat berlebih",
    keterangan: "Aroma elegan dengan karakter bold untuk aktivitas yang lebih percaya diri.",
    shopee_url: SHOPEE_URL
  },
  {
    id: 1,
    nama_produk: "Spray Swifty",
    jenis_produk: "Spray",
    aroma: "Swifty",
    harga: 11500,
    batasan_harga: "sedang",
    kondisi_kulit: "keringat berlebih",
    keterangan: "Aroma segar dan ringan, cocok untuk penggunaan harian.",
    shopee_url: SHOPEE_URL
  },
  {
    id: 6,
    nama_produk: "Spray Original",
    jenis_produk: "Spray",
    aroma: "Original",
    harga: 11500,
    batasan_harga: "sedang",
    kondisi_kulit: "sensitif",
    keterangan: "Pilihan non-fragrance untuk kamu yang suka aroma lebih natural.",
    shopee_url: SHOPEE_URL
  },
  {
    id: 7,
    nama_produk: "Batu Tawas Alam",
    jenis_produk: "Batu Tawas",
    aroma: "Original",
    harga: 7000,
    batasan_harga: "murah",
    kondisi_kulit: "sensitif, ketiak gelap, keringat berlebih",
    keterangan: "Tawas natural sederhana untuk membantu mengontrol bau badan.",
    shopee_url: SHOPEE_URL
  },
  {
    id: 9,
    nama_produk: "Roll Crystal Original",
    jenis_produk: "Roll Crystal",
    aroma: "Original",
    harga: 20000,
    batasan_harga: "mahal",
    kondisi_kulit: "sensitif, ketiak gelap",
    keterangan: "Crystal deodorant praktis dengan desain ringkas dan mudah dibawa.",
    shopee_url: SHOPEE_URL
  }
];

let allProducts = [];
let activeCategory = "";
let originalOrder = new Map();

function getName(product) {
  const fullName = product.nama_produk || product.nama || product.name || "Produk Deocare";
  // Produk Skincare/Parfum (dataset riset) tampil dengan nama aslinya
  if (product.kategori === "Skincare" || product.kategori === "Parfum") {
    return fullName;
  }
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

function getJenis(product) {
  return product.jenis_produk || product.jenis || product.kategori || "Produk";
}

function getAroma(product) {
  return product.aroma || product.varian || "";
}

function getSkin(product) {
  return product.kondisi_kulit || product.jenis_kulit || product.kebutuhan_kulit || "";
}

function getDescription(product) {
  return product.keterangan || product.deskripsi_display || product.deskripsi || product.manfaat || "Produk Deocare berbahan dasar tawas.";
}

function getPrice(product) {
  const value = Number(product.harga || product.price || 0);
  return Number.isFinite(value) ? value : 0;
}

function getProductId(product) {
  return product.id || product.product_id || "";
}

function getBuyUrl(product) {
  const url = product.shopee_url || product.link_shopee || product.link_produk || "";
  if (url) return url;
  // Fallback link toko hanya untuk produk deodoran; produk dataset riset
  // (Skincare/Parfum) tidak dijual, tombol Beli disembunyikan.
  if (product.kategori === "Skincare" || product.kategori === "Parfum") return "";
  return SHOPEE_URL;
}

function getProductImage(product) {
  const image = product.gambar_url || product.image_url || product.gambar || "";
  if (image && image !== "placeholder-canva.jpg") {
    if (image.startsWith("http") || image.startsWith("assets/") || image.startsWith("./") || image.startsWith("../")) {
      return image;
    }
  }

  const key = `${getName(product)} ${getJenis(product)} ${getAroma(product)}`.toLowerCase();
  return productImageByKey(key, product.kategori);
}

function formatPrice(value) {
  const numberValue = Number(value || 0);
  return `Rp ${numberValue.toLocaleString("id-ID")}`;
}

async function fetchProducts() {
  const cacheKey = "deocare_products_cache";
  const cachedDataStr = localStorage.getItem(cacheKey);
  let hasRenderedCache = false;

  // 1. Tampilkan dari Cache jika ada
  if (cachedDataStr) {
    try {
      allProducts = JSON.parse(cachedDataStr);
      originalOrder = new Map(allProducts.map((product, index) => [product, index]));
      applyFilters(); // Render langsung
      hasRenderedCache = true;
      loading.classList.add("d-none");
    } catch (e) {
      console.warn("Cache rusak, memuat ulang...");
    }
  }

  // 2. Render kerangka UI (Skeleton) selama proses pemuatan awal
  if (!hasRenderedCache) {
    const skeletons = Array(6).fill(0).map(() => `
      <article class="catalog-product-card">
        <div class="catalog-img-link skeleton-box" style="height: 230px;"></div>
        <div class="catalog-product-body">
          <h2 class="skeleton-box" style="height: 28px; width: 75%; margin-bottom: 12px; border-radius: 4px;"></h2>
          <p class="skeleton-box" style="height: 48px; width: 100%; margin-bottom: 22px; border-radius: 4px;"></p>
          <div class="catalog-product-bottom mt-auto">
            <strong class="skeleton-box" style="height: 24px; width: 50%; border-radius: 4px;"></strong>
            <div class="skeleton-box" style="height: 43px; width: 90px; border-radius: 999px;"></div>
          </div>
        </div>
      </article>
    `).join("");
    productList.innerHTML = skeletons;
    loading.classList.add("d-none");
  }

  // 3. Fetch data terbaru di background
  try {
    const response = await fetch(`${API_BASE_URL}/products`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Gagal memuat produk.");
    }

    let fetchedProducts = data.data || [];
    
    // Kelompokkan berdasarkan jenis (Spray -> Roll -> Batu Tawas)
    const getJenisOrder = (j) => {
      j = (j || "").toLowerCase();
      if (j.includes("spray")) return 1;
      if (j.includes("roll")) return 2;
      if (j.includes("batu") || j.includes("tawas")) return 3;
      return 4;
    };
    
    fetchedProducts.sort((a, b) => {
      const orderA = getJenisOrder(getJenis(a));
      const orderB = getJenisOrder(getJenis(b));
      if (orderA !== orderB) return orderA - orderB;
      const nameA = getName(a).toLowerCase();
      const nameB = getName(b).toLowerCase();
      return nameA.localeCompare(nameB);
    });

    const newCacheStr = JSON.stringify(fetchedProducts);
    
    // Jika data dari API berbeda dengan Cache, perbarui tampilan
    if (newCacheStr !== cachedDataStr) {
      localStorage.setItem(cacheKey, newCacheStr);
      allProducts = fetchedProducts;
      originalOrder = new Map(allProducts.map((product, index) => [product, index]));
      applyFilters();
    }
    
    productNotice.classList.add("d-none");
  } catch (error) {
    if (!hasRenderedCache) {
      allProducts = FALLBACK_PRODUCTS;
      productNotice.textContent = "Backend belum terbaca, jadi katalog menampilkan data contoh agar tampilan tetap bisa dicek.";
      productNotice.classList.remove("d-none");
      originalOrder = new Map(allProducts.map((product, index) => [product, index]));
      applyFilters();
    }
  }
}

function renderProducts(products) {
  productCount.textContent = `Menampilkan ${products.length} produk`;

  if (!products || products.length === 0) {
    productList.innerHTML = `
      <div class="catalog-empty">
        Produk tidak ditemukan. Coba hapus beberapa filter.
      </div>
    `;
    return;
  }

  productList.innerHTML = products.map(product => {
    const productId = getProductId(product);
    const detailUrl = productId ? `detail.html?id=${encodeURIComponent(productId)}` : "detail.html";
    const imageUrl = getProductImage(product);
    const productName = getName(product);
    const description = getDescription(product);
    const buyUrl = getBuyUrl(product);

    const buyBtn = buyUrl
      ? `<a href="${escapeHTML(buyUrl)}" target="_blank" rel="noopener" class="catalog-buy-btn" aria-label="Beli ${escapeHTML(productName)}">
              <span class="cart-symbol" aria-hidden="true">🛒</span>Beli
            </a>`
      : `<span style="font-size:12px; color:#6e7782;">Produk riset</span>`;

    return `
      <article class="catalog-product-card">
        <a href="${detailUrl}" class="catalog-img-link skeleton-box" aria-label="Lihat detail ${escapeHTML(productName)}">
          <img src="${escapeHTML(imageUrl)}" class="catalog-product-img" alt="${escapeHTML(productName)}" onload="this.parentElement.classList.remove('skeleton-box')" onerror="this.onerror=null;this.src='${LOCAL_IMAGES.default}';this.parentElement.classList.remove('skeleton-box')" loading="lazy" decoding="async">
        </a>

        <div class="catalog-product-body">
          <h2><a href="${detailUrl}">${escapeHTML(productName)}</a></h2>
          <div class="catalog-product-bottom">
            <strong>${formatPrice(getPrice(product))}</strong>
            ${buyBtn}
          </div>
        </div>
      </article>
    `;
  }).join("");
}

function applyFilters() {
  const selectedAromas = Array.from(aromaChecks)
    .filter(input => input.checked)
    .map(input => input.value.toLowerCase());
  const selectedSkins = Array.from(skinChecks)
    .filter(input => input.checked)
    .map(input => input.value.toLowerCase());
  const minPrice = Number(priceMin.value || 0);
  const maxPrice = Number(priceMax.value || 0);

  let filteredProducts = allProducts.filter(product => {
    // Filter halaman kategori (Fase 6)
    const k = product.kategori || "";
    const matchPage = PAGE_KATEGORI === "skincare" ? k === "Skincare"
      : PAGE_KATEGORI === "parfum" ? k === "Parfum"
      : (k !== "Skincare" && k !== "Parfum");
    if (!matchPage) return false;

    const text = `${getName(product)} ${getJenis(product)} ${getAroma(product)} ${getDescription(product)} ${getSkin(product)} ${product.batasan_harga || ""}`.toLowerCase();
    const price = getPrice(product);

    const matchCategory = !activeCategory || matchCategoryValue(text, activeCategory);
    const matchAroma = selectedAromas.length === 0 || selectedAromas.some(aroma => text.includes(aroma));
    const matchSkin = selectedSkins.length === 0 || selectedSkins.some(skin => {
      const skinDesc = getSkin(product).toLowerCase();
      const desc = getDescription(product).toLowerCase();
      
      if (skin === "sensitif") {
        if (skinDesc.includes("tidak") && skinDesc.includes("sensitif")) return false;
        return true;
      }
      if (skin === "berbulu") {
        if (skinDesc.includes("tidak") && skinDesc.includes("berbulu")) return false;
        return true;
      }
      if (skin === "gelap") {
        return desc.includes("ketiak gelap") || desc.includes("memutihkan") || skinDesc.includes("ketiak gelap") || skinDesc.includes("semua");
      }
      if (skin === "keringat") {
        return desc.includes("keringat") || skinDesc.includes("keringat") || skinDesc.includes("semua");
      }
      
      return text.includes(skin);
    });
    const matchMin = minPrice ? price >= minPrice : true;
    const matchMax = maxPrice ? price <= maxPrice : true;

    return matchCategory && matchAroma && matchSkin && matchMin && matchMax;
  });

  filteredProducts = sortProducts(filteredProducts);
  renderProducts(filteredProducts);
}

function matchCategoryValue(text, category) {
  if (category === "spray") return text.includes("spray");
  if (category === "batu") return text.includes("batu") || text.includes("tawas");
  if (category === "roll") return text.includes("roll") || text.includes("crystal");
  return true;
}

function sortProducts(products) {
  const sortValue = sortSelect.value;
  const copy = [...products];

  if (sortValue === "nama") {
    return copy.sort((a, b) => getName(a).localeCompare(getName(b), "id"));
  }
  if (sortValue === "harga_terendah") {
    return copy.sort((a, b) => getPrice(a) - getPrice(b));
  }
  if (sortValue === "harga_tertinggi") {
    return copy.sort((a, b) => getPrice(b) - getPrice(a));
  }

  return copy.sort((a, b) => (originalOrder.get(a) || 0) - (originalOrder.get(b) || 0));
}

function resetFilters() {
  activeCategory = "";
  categoryLinks.forEach(button => button.classList.toggle("active", button.dataset.category === ""));
  aromaAll.checked = true;
  aromaChecks.forEach(input => input.checked = false);
  skinChecks.forEach(input => input.checked = false);
  priceMin.value = "";
  priceMax.value = "";
  sortSelect.value = "terbaru";
  applyFilters();
}

categoryLinks.forEach(button => {
  button.addEventListener("click", () => {
    activeCategory = button.dataset.category || "";
    categoryLinks.forEach(item => item.classList.remove("active"));
    button.classList.add("active");
    applyFilters();
  });
});

aromaAll.addEventListener("change", () => {
  if (aromaAll.checked) {
    aromaChecks.forEach(input => input.checked = false);
  }
  applyFilters();
});

aromaChecks.forEach(input => {
  input.addEventListener("change", () => {
    if (input.checked) aromaAll.checked = false;
    if (Array.from(aromaChecks).every(item => !item.checked)) aromaAll.checked = true;
    applyFilters();
  });
});

skinChecks.forEach(input => input.addEventListener("change", applyFilters));
priceMin.addEventListener("input", applyFilters);
priceMax.addEventListener("input", applyFilters);
sortSelect.addEventListener("change", applyFilters);
clearFilters.addEventListener("click", resetFilters);

// Mobile Filter Toggle
const mobileFilterToggle = document.getElementById("mobileFilterToggle");
const catalogFilterPanel = document.querySelector(".catalog-filter-panel");

function toggleFilterPanel() {
  const isShowing = catalogFilterPanel.classList.toggle("show-filter");
  if (isShowing) {
    mobileFilterToggle.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-right:8px;"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg> Tutup Filter';
  } else {
    mobileFilterToggle.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="margin-right:8px;"><polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"></polygon></svg> Filter Kategori & Harga';
  }
}

if (mobileFilterToggle && catalogFilterPanel) {
  mobileFilterToggle.addEventListener("click", toggleFilterPanel);
}

// Custom Sort Select Logic
const customSortSelect = document.getElementById("customSortSelect");
if (customSortSelect) {
  const trigger = customSortSelect.querySelector(".custom-select-trigger");
  const options = customSortSelect.querySelectorAll(".custom-option");
  const textElement = customSortSelect.querySelector(".custom-select-text");
  
  trigger.addEventListener("click", function(e) {
    e.stopPropagation();
    customSortSelect.classList.toggle("open");
  });

  options.forEach(option => {
    option.addEventListener("click", function() {
      textElement.textContent = this.textContent;
      options.forEach(opt => opt.classList.remove("selected"));
      this.classList.add("selected");
      customSortSelect.classList.remove("open");
      
      const value = this.getAttribute("data-value");
      sortSelect.value = value;
      sortSelect.dispatchEvent(new Event("change"));
    });
  });

  document.addEventListener("click", function(e) {
    if (!customSortSelect.contains(e.target)) {
      customSortSelect.classList.remove("open");
    }
  });
}

// ---- Inisialisasi halaman kategori (Fase 6) ----
(function initKategoriPage() {
  const judul = { deodoran: "Katalog Deodoran", skincare: "Katalog Skincare", parfum: "Katalog Parfum" };
  const titleEl = document.getElementById("catalogTitle");
  if (titleEl) titleEl.textContent = judul[PAGE_KATEGORI] || "Katalog";
  document.title = (judul[PAGE_KATEGORI] || "Katalog") + " | Deocare Myeongban";

  document.querySelectorAll(".kategori-tab").forEach(tab => {
    const aktif = tab.dataset.page === PAGE_KATEGORI;
    tab.classList.toggle("active", aktif);
    if (aktif) { tab.style.background = "#2f6b4f"; tab.style.color = "#ffffff"; }
  });

  // Filter khusus deodoran tidak relevan untuk skincare/parfum
  if (PAGE_KATEGORI !== "deodoran") {
    ["filterKategoriDeodoran", "filterAroma", "filterKulit"].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.style.display = "none";
    });
  }
})();

fetchProducts();
