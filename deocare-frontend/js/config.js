// GANTI URL DI BAWAH INI dengan URL dari Hugging Face Spaces Anda
// Contoh: "https://username-deocare.hf.space"
const API_BASE_URL = "http://127.0.0.1:8000"; // Ubah ini saat deploy ke Vercel

// Helper untuk mencegah XSS (Cross-Site Scripting)
function escapeHTML(str) {
  if (str === null || str === undefined) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}