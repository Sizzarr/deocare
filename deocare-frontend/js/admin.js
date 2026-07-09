// State Management
// v2: clear old tokens that had integer 'sub' (incompatible with PyJWT 2.13+)
if (sessionStorage.getItem("deocare_token_version") !== "2") {
  sessionStorage.removeItem("deocare_admin_token");
  sessionStorage.setItem("deocare_token_version", "2");
}
let token = sessionStorage.getItem("deocare_admin_token");
let refreshToken = sessionStorage.getItem("deocare_admin_refresh_token");
let products = [];

// DOM Elements
const loginSection = document.getElementById("loginSection");
const dashboardSection = document.getElementById("dashboardSection");
const loginForm = document.getElementById("loginForm");
const loginError = document.getElementById("loginError");
const logoutBtn = document.getElementById("logoutBtn");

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

function getProductImage(product) {
  const image = product.gambar_url || "";
  if (image && image !== "placeholder-canva.jpg" && !image.includes("lavender-main")) {
    return image;
  }

  const key = `${product.nama_produk || ""} ${product.jenis_produk || ""} ${product.aroma || ""}`.toLowerCase();
  if (key.includes("black") || key.includes("opium")) return LOCAL_IMAGES.blackOpium;
  if (key.includes("lavender")) return LOCAL_IMAGES.lavender;
  if (key.includes("swifty")) return LOCAL_IMAGES.swifty;
  if (key.includes("vanilla")) return LOCAL_IMAGES.vanilla;
  if (key.includes("baby") || key.includes("powder")) return LOCAL_IMAGES.babyPowder;
  
  // Periksa batu tawas lebih dulu, karena bisa saja namanya "Batu Tawas Crystal"
  if (key.includes("batu") || key.includes("tawas")) {
    if (key.includes("bunga")) return LOCAL_IMAGES.batuTawasBunga;
    if (key.includes("segar")) return LOCAL_IMAGES.batuTawasSegar;
    return LOCAL_IMAGES.batuTawas;
  }
  if (key.includes("roll") || key.includes("crystal")) return LOCAL_IMAGES.rollCrystal;
  
  if (key.includes("original") || key.includes("non-fragrance")) return LOCAL_IMAGES.original;
  
  return LOCAL_IMAGES.default;
}

const tabBtns = document.querySelectorAll(".admin-tab");
const tabContents = document.querySelectorAll(".admin-tab-content");

const productTbody = document.getElementById("productTbody");
const historyTbody = document.getElementById("historyTbody");

const productModal = document.getElementById("productModal");
const productForm = document.getElementById("productForm");
const modalTitle = document.getElementById("modalTitle");
const modalClose = document.getElementById("modalClose");
const btnCancel = document.getElementById("btnCancel");
const toastNotif = document.getElementById("toastNotif");

// Form Elements
const formId = document.getElementById("formId");
const formNama = document.getElementById("formNama");
const formKategori = document.getElementById("formKategori");
const formJenis = document.getElementById("formJenis");
const formAroma = document.getElementById("formAroma");
const formManfaat = document.getElementById("formManfaat");
const formBatasan = document.getElementById("formBatasan");
const formHarga = document.getElementById("formHarga");
const formKomposisi = document.getElementById("formKomposisi");
const formKondisi = document.getElementById("formKondisi");
const formKeterangan = document.getElementById("formKeterangan");
const formGambar = document.getElementById("formGambar");
const formShopee = document.getElementById("formShopee");

// Initialization
document.addEventListener("DOMContentLoaded", () => {
  if (token) {
    showDashboard();
  } else {
    showLogin();
  }
});

// Toast Utility
function showToast(message, isError = false) {
  toastNotif.textContent = message;
  toastNotif.className = "admin-toast"; // reset class
  if (isError) toastNotif.classList.add("admin-toast-error");
  toastNotif.classList.remove("d-none");
  
  // trigger animation
  setTimeout(() => toastNotif.classList.add("show"), 10);
  
  setTimeout(() => {
    toastNotif.classList.remove("show");
    setTimeout(() => toastNotif.classList.add("d-none"), 300);
  }, 3000);
}

// Authentication
function showLogin() {
  loginSection.classList.remove("d-none");
  dashboardSection.classList.add("d-none");
}

function showDashboard() {
  loginSection.classList.add("d-none");
  dashboardSection.classList.remove("d-none");
  loadProducts();
}

loginForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  const username = document.getElementById("username").value;
  const password = document.getElementById("password").value;
  
  try {
    const res = await fetch(`${API_BASE_URL}/admin/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password })
    });
    
    if (!res.ok) throw new Error("Username atau password salah");
    
    const data = await res.json();
    token = data.token;
    refreshToken = data.refresh_token;
    sessionStorage.setItem("deocare_admin_token", token);
    if (refreshToken) {
      sessionStorage.setItem("deocare_admin_refresh_token", refreshToken);
    }
    
    loginError.classList.add("d-none");
    showDashboard();
  } catch (err) {
    loginError.textContent = err.message;
    loginError.classList.remove("d-none");
  }
});

logoutBtn.addEventListener("click", () => {
  token = null;
  refreshToken = null;
  sessionStorage.removeItem("deocare_admin_token");
  sessionStorage.removeItem("deocare_admin_refresh_token");
  showLogin();
});

// Fetch with Auth Wrapper
async function fetchWithAuth(url, options = {}) {
  const headers = { ...options.headers, "Authorization": `Bearer ${token}` };
  let res = await fetch(`${API_BASE_URL}${url}`, { ...options, headers });
  
  if (res.status === 401 && !url.includes("/admin/login")) {
    // Attempt to refresh the token
    if (refreshToken) {
      try {
        const refreshRes = await fetch(`${API_BASE_URL}/admin/refresh`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh_token: refreshToken })
        });
        
        if (refreshRes.ok) {
          const refreshData = await refreshRes.json();
          token = refreshData.token;
          sessionStorage.setItem("deocare_admin_token", token);
          
          // Retry original request
          const newHeaders = { ...options.headers, "Authorization": `Bearer ${token}` };
          res = await fetch(`${API_BASE_URL}${url}`, { ...options, headers: newHeaders });
        }
      } catch (e) {
        console.error("Failed to refresh token", e);
      }
    }
    
    // If still 401
    if (res.status === 401) {
      logoutBtn.click();
      throw new Error("Sesi berakhir, silakan login kembali.");
    }
  }
  
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error(data.detail || "Terjadi kesalahan pada server");
  }
  
  return res.json();
}

// Tabs Logic
tabBtns.forEach(btn => {
  btn.addEventListener("click", () => {
    tabBtns.forEach(b => b.classList.remove("active"));
    tabContents.forEach(c => c.classList.add("d-none"));
    
    btn.classList.add("active");
    const target = document.getElementById(btn.dataset.target);
    target.classList.remove("d-none");
    target.classList.add("active");

    // Update Page Title
    const pageTitle = document.getElementById("pageTitle");
    if (pageTitle) {
      pageTitle.textContent = btn.textContent.trim();
    }
    
    if (btn.dataset.target === "tabProducts") loadProducts();
    if (btn.dataset.target === "tabHistory") loadHistory();
  });
});

// API Calls - Products
async function loadProducts() {
  try {
    const data = await fetchWithAuth("/products");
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
      const orderA = getJenisOrder(a.jenis_produk);
      const orderB = getJenisOrder(b.jenis_produk);
      if (orderA !== orderB) return orderA - orderB;
      const nameA = (a.nama_produk || "").toLowerCase();
      const nameB = (b.nama_produk || "").toLowerCase();
      return nameA.localeCompare(nameB);
    });

    products = fetchedProducts;
    renderProducts();
  } catch (err) {
    showToast(err.message, true);
  }
}

function renderProducts() {
  productTbody.innerHTML = "";
  if (products.length === 0) {
    productTbody.innerHTML = '<tr><td colspan="6" class="text-center py-4">Tidak ada produk</td></tr>';
    return;
  }
  
  products.forEach((p, index) => {
    const tr = document.createElement("tr");
    
    const imgUrl = getProductImage(p);
    
    tr.innerHTML = `
      <td>${index + 1}</td>
      <td style="text-align: center;"><img src="${escapeHTML(imgUrl)}" alt="${escapeHTML(p.nama_produk)}" style="width: 50px; height: 50px; object-fit: cover; border-radius: 8px; margin: 0 auto;"></td>
      <td style="font-weight: 600;">${escapeHTML(p.nama_produk)}</td>
      <td>${escapeHTML(p.jenis_produk || "-")}<br><small style="color: #6e7782;">${escapeHTML(p.aroma || "-")}</small></td>
      <td>Rp ${Number(p.harga).toLocaleString("id-ID")}</td>
      <td style="white-space: nowrap;" class="admin-action-cell">
        <button class="btn btn-outline btn-sm btn-edit" data-id="${escapeHTML(p.id)}">Edit</button>
        <button class="btn btn-primary btn-sm btn-delete" data-id="${escapeHTML(p.id)}" style="background: #e55353; border-color: #e55353;">Hapus</button>
      </td>
    `;
    productTbody.appendChild(tr);
  });
  
  // Attach events
  document.querySelectorAll(".btn-edit").forEach(btn => {
    btn.addEventListener("click", (e) => openModal(e.target.dataset.id));
  });
  document.querySelectorAll(".btn-delete").forEach(btn => {
    btn.addEventListener("click", (e) => deleteProduct(e.target.dataset.id));
  });
}

// Modal Logic
function openModal(id = null) {
  productForm.reset();
  formId.value = "";
  
  if (id) {
    modalTitle.textContent = "Edit Produk";
    const p = products.find(x => x.id == id);
    if (p) {
      formId.value = p.id;
      formNama.value = p.nama_produk || "";
      formKategori.value = p.kategori || "";
      formJenis.value = p.jenis_produk || "";
      formAroma.value = p.aroma || "";
      formManfaat.value = p.manfaat || "";
      formBatasan.value = p.batasan_harga || "sedang";
      formHarga.value = p.harga || 0;
      formKomposisi.value = p.komposisi || "";
      formKondisi.value = p.kondisi_kulit || "";
      formKeterangan.value = p.keterangan || "";
      document.getElementById("formGambarFile").value = "";
      document.getElementById("formGambarUrl").value = p.gambar_url || "";
      formShopee.value = p.shopee_url || "";
    }
  } else {
    modalTitle.textContent = "Tambah Produk Baru";
  }
  
  productModal.classList.remove("d-none");
}

function closeModal() {
  productModal.classList.add("d-none");
}

document.getElementById("btnAddProduct").addEventListener("click", () => openModal());
modalClose.addEventListener("click", closeModal);
btnCancel.addEventListener("click", closeModal);

// Save Product
productForm.addEventListener("submit", async (e) => {
  e.preventDefault();
  
  let finalGambarUrl = document.getElementById("formGambarUrl").value;
  const fileInput = document.getElementById("formGambarFile");
  
  if (fileInput.files.length > 0) {
    const formData = new FormData();
    formData.append("file", fileInput.files[0]);
        try {
        const uploadData = await fetchWithAuth("/admin/upload", {
          method: "POST",
          body: formData
        });
        finalGambarUrl = uploadData.url;
    } catch (err) {
      showToast(err.message, true);
      return;
    }
  }
  
  const payload = {
    nama_produk: formNama.value,
    kategori: formKategori.value,
    jenis_produk: formJenis.value,
    aroma: formAroma.value,
    manfaat: formManfaat.value,
    batasan_harga: formBatasan.value,
    harga: Number(formHarga.value),
    komposisi: formKomposisi.value,
    kondisi_kulit: formKondisi.value,
    keterangan: formKeterangan.value,
    gambar_url: finalGambarUrl,
    shopee_url: formShopee.value,
  };
  
  try {
    const isEdit = formId.value !== "";
    const url = isEdit ? `/admin/products/${formId.value}` : `/admin/products`;
    const method = isEdit ? "PUT" : "POST";
    
    await fetchWithAuth(url, {
      method: method,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    
    showToast(`Produk berhasil di${isEdit ? 'perbarui' : 'tambahkan'}!`);
    localStorage.removeItem("deocare_products_cache");
    if (isEdit) localStorage.removeItem(`deocare_product_${formId.value}_cache`);
    closeModal();
    loadProducts();
  } catch (err) {
    showToast(err.message, true);
  }
});

// Delete Product
async function deleteProduct(id) {
  if (!confirm("Yakin ingin menghapus produk ini? Aksi ini tidak dapat dibatalkan!")) return;
  
  try {
    await fetchWithAuth(`/admin/products/${id}`, { method: "DELETE" });
    showToast("Produk berhasil dihapus!");
    localStorage.removeItem("deocare_products_cache");
    localStorage.removeItem(`deocare_product_${id}_cache`);
    loadProducts();
  } catch (err) {
    showToast(err.message, true);
  }
}

// API Calls - History
let historyPage = 1;
const historyLimit = 15;

async function loadHistory(page = 1) {
  try {
    const skip = (page - 1) * historyLimit;
    const response = await fetchWithAuth(`/admin/history?skip=${skip}&limit=${historyLimit}`);
    renderHistory(response.data);
    
    // Update pagination UI
    historyPage = page;
    const totalPages = Math.ceil(response.total / historyLimit) || 1;
    
    document.getElementById("historyPageInfo").textContent = `Halaman ${historyPage} dari ${totalPages}`;
    document.getElementById("btnPrevHistory").disabled = historyPage <= 1;
    document.getElementById("btnNextHistory").disabled = historyPage >= totalPages;
  } catch (err) {
    showToast(err.message, true);
  }
}

// Attach event listeners for history pagination
document.getElementById("btnPrevHistory")?.addEventListener("click", () => {
  if (historyPage > 1) loadHistory(historyPage - 1);
});
document.getElementById("btnNextHistory")?.addEventListener("click", () => {
  loadHistory(historyPage + 1);
});

function renderHistory(history) {
  historyTbody.innerHTML = "";
  if (!history || history.length === 0) {
    historyTbody.innerHTML = '<tr><td colspan="5" class="text-center py-4">Belum ada riwayat aktivitas</td></tr>';
    return;
  }
  
  history.forEach(h => {
    const tr = document.createElement("tr");
    
    const date = new Date(h.created_at);
    const dateStr = date.toLocaleString("id-ID", { 
      day: 'numeric', month: 'short', year: 'numeric', 
      hour: '2-digit', minute:'2-digit' 
    });
    
    let actionBadge = "";
    if (h.action === "create") actionBadge = '<span class="badge" style="background:#d4edda;color:#155724;">Tambah</span>';
    else if (h.action === "update") actionBadge = '<span class="badge" style="background:#fff3cd;color:#856404;">Edit</span>';
    else if (h.action === "delete") actionBadge = '<span class="badge" style="background:#f8d7da;color:#721c24;">Hapus</span>';
    
    // Simplistic formatting for changes JSON
    let changesStr = "";
    if (h.action === "update") {
      // Find what changed
      const before = h.changes.before || {};
      const after = h.changes.after || {};
      let diff = [];
      for (const key in after) {
        if (after[key] !== before[key] && key !== "id" && key !== "created_at") {
          diff.push(`<b>${escapeHTML(key)}</b>: ${escapeHTML(before[key])} &rarr; ${escapeHTML(after[key])}`);
        }
      }
      changesStr = diff.length > 0 ? diff.join("<br>") : "Tidak ada perubahan spesifik";
    } else {
      changesStr = "Lihat detail data pada sistem.";
    }
    
    tr.innerHTML = `
      <td style="white-space: nowrap;">${escapeHTML(dateStr)}</td>
      <td><strong>${escapeHTML(h.admin_name)}</strong></td>
      <td>${actionBadge}</td>
      <td>${escapeHTML(h.product_name)} <br><small style="color: #6e7782;">ID: ${escapeHTML(h.product_id)}</small></td>
      <td style="font-size: 13px; color: #444;">${changesStr}</td>
    `;
    historyTbody.appendChild(tr);
  });
}
