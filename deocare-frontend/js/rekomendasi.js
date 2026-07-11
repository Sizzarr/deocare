const chatForm = document.getElementById("chatForm");
const chatInput = document.getElementById("chatInput");
const chatMessages = document.getElementById("chatMessages");
const sendBtn = document.getElementById("sendBtn");

const DEFAULT_PRODUCT_IMAGE = `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(`
  <svg xmlns="http://www.w3.org/2000/svg" width="640" height="640" viewBox="0 0 640 640">
    <rect width="640" height="640" fill="#eef7f0"/>
    <circle cx="320" cy="290" r="120" fill="#d8ecdd"/>
    <rect x="270" y="170" width="100" height="220" rx="26" fill="#ffffff" stroke="#2f6b4f" stroke-width="8"/>
    <rect x="292" y="130" width="56" height="50" rx="14" fill="#2f6b4f"/>
    <text x="320" y="320" text-anchor="middle" font-family="Arial" font-size="28" font-weight="700" fill="#2f6b4f">Deocare</text>
    <text x="320" y="450" text-anchor="middle" font-family="Arial" font-size="22" fill="#4f6f5a">Natural Deodorant</text>
  </svg>
`)}`;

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

const SHOPEE_URL = "https://shopee.co.id/-DEOCARE-MYEONGBAN-Deodorant-Tawas-Natural-Spray-100-ml-Organik-Alami-Ketiak-Mengatasi-Bau-Badan-i.118068309.4971998857?xptdk=0be55d09-9994-4c6a-b2ca-a632b6962521";

// Bot icon SVG template
const BOT_ICON_SVG = `
<svg width="28" height="28" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg">
  <rect x="4" y="10" width="32" height="24" rx="6" fill="#709676"/>
  <rect x="10" y="4" width="20" height="12" rx="4" fill="#8fb69a"/>
  <circle cx="15" cy="22" r="3" fill="#ffffff"/>
  <circle cx="25" cy="22" r="3" fill="#ffffff"/>
  <rect x="14" y="28" width="12" height="3" rx="1.5" fill="#ffffff"/>
  <rect x="18" y="1" width="4" height="6" rx="2" fill="#709676"/>
</svg>`;

// Helper: get current time string
function getCurrentTime() {
  const now = new Date();
  let hours = now.getHours();
  const minutes = String(now.getMinutes()).padStart(2, "0");
  const ampm = hours >= 12 ? "PM" : "AM";
  hours = hours % 12 || 12;
  return `${hours}:${minutes} ${ampm}`;
}

// Render initial welcome message
function renderWelcomeMessage() {
  const welcomeText = "Halo! Saya asisten Deocare 🌿\n\nSaya di sini untuk membantu Anda menemukan produk deodoran alami yang paling pas dengan kebutuhan kulit dan gaya hidup Anda. Ada yang bisa saya bantu hari ini?";
  appendBotMessage(welcomeText);
}

// Initialize
renderWelcomeMessage();

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  await sendMessage(chatInput.value.trim());
});

chatInput.addEventListener("keydown", async (event) => {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    await sendMessage(chatInput.value.trim());
  }
});

let isBotTyping = false;

async function sendMessage(message) {
  if (!message || isBotTyping) {
    return;
  }

  isBotTyping = true;
  appendUserMessage(message);
  chatInput.value = "";
  setLoading(true);

  const typingId = appendTypingMessage();

  try {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        message: message
      })
    });

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || "Gagal memproses pesan.");
    }

    removeElementById(typingId);
    appendBotMessage(data.message || "Aku sudah memproses pesanmu.", data.type);

    if (data.show_products && data.products && data.products.length > 0) {
      // Backend (mesin CBF top-3) kini otoritatif — tidak ada filter ulang di frontend
      appendProductCards(data.products);
    }
  } catch (error) {
    removeElementById(typingId);
    appendBotMessage(error.message, "error");
  } finally {
    setLoading(false);
    isBotTyping = false;
    chatInput.focus();
  }
}

function appendUserMessage(message) {
  const row = document.createElement("div");
  row.className = "deo-msg-row user";
  row.innerHTML = `
    <div class="deo-bubble-wrap">
      <div class="deo-bubble user">${escapeHTML(message)}</div>
      <div class="deo-msg-time">${getCurrentTime()}</div>
    </div>
  `;
  chatMessages.appendChild(row);
  scrollToBottom();
}

function appendBotMessage(message, type = "chat") {
  const row = document.createElement("div");
  row.className = "deo-msg-row bot";

  let labelHtml = "";
  if (type === "error") {
    labelHtml = `<div class="deo-bubble-label error">Error</div>`;
  } else if (type === "info" || type === "faq") {
    labelHtml = `<div class="deo-bubble-label">Info</div>`;
  } else if (type === "recommendation") {
    labelHtml = `<div class="deo-bubble-label">Rekomendasi</div>`;
  }

  // Convert newlines to <br>
  const formattedMessage = escapeHTML(message).replace(/\n/g, "<br>");

  row.innerHTML = `
    <div class="deo-bot-icon">${BOT_ICON_SVG}</div>
    <div class="deo-bubble-wrap">
      <div class="deo-bubble bot">
        ${labelHtml}
        <div>${formattedMessage}</div>
      </div>
      <div class="deo-msg-time">${getCurrentTime()}</div>
    </div>
  `;

  chatMessages.appendChild(row);
  scrollToBottom();
}

function appendTypingMessage() {
  const id = `typing-${Date.now()}`;
  const row = document.createElement("div");
  row.className = "deo-msg-row bot";
  row.id = id;
  row.innerHTML = `
    <div class="deo-bot-icon">${BOT_ICON_SVG}</div>
    <div class="deo-bubble-wrap">
      <div class="deo-bubble bot deo-typing-dots">
        <span></span>
        <span></span>
        <span></span>
      </div>
    </div>
  `;
  chatMessages.appendChild(row);
  scrollToBottom();
  return id;
}

function appendProductCards(products) {
  const row = document.createElement("div");
  row.className = "deo-products-row";

  const cardsHtml = products.map((product) => {
    const imageUrl = getProductImage(product);
    const rawNama = product.nama_produk || "Produk Deocare";
    const shortNama = escapeHTML(rawNama.replace(/Deocare Myeongban Natural Deodorant /gi, "").replace(/Deocare Myeongban /gi, ""));
    const nama = escapeHTML(rawNama);
    const aroma = escapeHTML(product.aroma || "");
    const desc = escapeHTML(product.alasan || product.keterangan_produk || "Deodoran alami untuk kebutuhan sehari-hari");
    const harga = formatPrice(product.harga);
    const shopeeUrl = product.shopee_url || product.link_shopee || product.link_produk || SHOPEE_URL;
    // Produk dari dataset riset notebook (id null) tidak punya halaman detail
    const hasDetail = product.id !== null && product.id !== undefined && product.id !== "";
    const detailUrl = hasDetail ? `detail.html?id=${product.id}` : null;
    const scoreVal = Number(product.score || 0).toFixed(1);
    const scoreColor = scoreVal >= 80 ? "#2f6b4f" : "#709676";

    const imgTag = `<img src="${escapeHTML(imageUrl)}" class="catalog-product-img" alt="${escapeHTML(nama)}" onload="this.parentElement.classList.remove('skeleton-box')" onerror="this.onerror=null;this.src='${LOCAL_IMAGES.default}';this.parentElement.classList.remove('skeleton-box')" loading="lazy" decoding="async">`;

    return `
      <article class="catalog-product-card" style="scroll-snap-align: start; flex: 0 0 250px; width: 250px; max-width: 85vw; display: flex; flex-direction: column;">
        ${hasDetail
          ? `<a href="${detailUrl}" class="catalog-img-link skeleton-box" aria-label="Lihat detail ${escapeHTML(nama)}">${imgTag}</a>`
          : `<div class="catalog-img-link skeleton-box">${imgTag}</div>`}

        <div class="catalog-product-body" style="flex: 1; display: flex; flex-direction: column; padding: 12px;">
          <h2 style="margin-bottom: 6px;">${hasDetail
            ? `<a href="${detailUrl}" style="font-size: 18px; line-height: 1.2;">${shortNama}</a>`
            : `<span style="font-size: 18px; line-height: 1.2;">${shortNama}</span>`}</h2>
          <div class="deo-product-score" style="color: ${scoreColor}; font-size: 11px; margin-bottom: 8px; font-weight: bold; background: #eef7f0; padding: 4px 6px; border-radius: 4px; display: inline-block; align-self: flex-start;">Kecocokan TF-IDF: ${scoreVal}%</div>
          <p style="font-size: 13px; color: #394657; margin-bottom: 12px; line-height: 1.35; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;" title="${desc}">${desc}</p>
          <div class="catalog-product-bottom" style="margin-top: auto;">
            <strong style="font-size: 16px;">${harga}</strong>
            <a href="${escapeHTML(shopeeUrl)}" target="_blank" rel="noopener" class="catalog-buy-btn" aria-label="Beli ${escapeHTML(nama)}" style="padding: 0 12px; height: 36px; font-size: 14px;">
              <span class="cart-symbol" aria-hidden="true">🛒</span> Beli
            </a>
          </div>
        </div>
      </article>
    `;
  }).join("");

  row.innerHTML = `
    <div class="deo-products-grid">
      ${cardsHtml}
    </div>
  `;

  chatMessages.appendChild(row);
  scrollToBottom();
}

function getProductImage(product) {
  const image = product.gambar_url || product.image_url || product.gambar || "";
  if (image && image !== "placeholder-canva.jpg") {
    if (image.startsWith("http") || image.startsWith("assets/") || image.startsWith("./") || image.startsWith("../")) {
      return image;
    }
  }

  const key = `${product.nama_produk || ""} ${product.jenis_produk || ""} ${product.aroma || ""}`.toLowerCase();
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
  return `Rp ${numberValue.toLocaleString("id-ID")}`;
}

function setLoading(isLoading) {
  sendBtn.disabled = isLoading;
  // Jangan disable input agar user bisa tetap mengetik
  // chatInput.disabled = isLoading;
  if (isLoading) {
    // Optional: bisa menambahkan efek visual lain jika perlu
  }
}

function scrollToBottom() {
  window.scrollTo({
    top: document.body.scrollHeight,
    behavior: "smooth"
  });
}

function removeElementById(id) {
  const element = document.getElementById(id);
  if (element) {
    element.remove();
  }
}

function escapeHTML(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}
