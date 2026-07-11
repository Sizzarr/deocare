// GANTI URL PRODUKSI DI BAWAH INI dengan URL dari Vercel Anda
// Contoh: "https://deocare-api.vercel.app"
// Saat dibuka dari localhost (Live Server / uji lokal), otomatis memakai backend lokal.
const API_BASE_URL = ["localhost", "127.0.0.1"].includes(window.location.hostname)
  ? "http://127.0.0.1:8000"
  : "https://deocare-ez9e.vercel.app"; // URL backend Vercel kamu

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