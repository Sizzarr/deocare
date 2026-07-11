"""Uji utilitas admin: format riwayat, rate limit login, magic bytes upload."""

from routes.admin_routes import (
    MAX_LOGIN_ATTEMPTS, clear_login_attempts, format_history_row,
    is_login_blocked, is_real_image, record_failed_login,
)


# ---------------- format_history_row ----------------
def test_history_changes_null_tidak_crash():
    r = format_history_row({"admin_id": None, "action": "delete", "changes": None}, {})
    assert r["product_name"] == "Unknown"
    assert r["admin_name"] == "Admin (sudah dihapus)"


def test_history_baris_normal():
    r = format_history_row(
        {"admin_id": 1, "action": "update", "changes": {"after": {"nama_produk": "Spray X"}}},
        {1: "admin"},
    )
    assert r["product_name"] == "Spray X"
    assert r["admin_name"] == "admin"


# ---------------- rate limit login ----------------
def test_rate_limit_blokir_setelah_batas():
    key = "unit-test|attacker"
    clear_login_attempts(key)
    for _ in range(MAX_LOGIN_ATTEMPTS):
        assert not is_login_blocked(key)
        record_failed_login(key)
    assert is_login_blocked(key)
    clear_login_attempts(key)
    assert not is_login_blocked(key)


# ---------------- magic bytes ----------------
def test_magic_bytes_gambar_valid():
    assert is_real_image(b"\xff\xd8\xff\xe0" + b"\x00" * 20)          # JPEG
    assert is_real_image(b"\x89PNG\r\n\x1a\n" + b"\x00" * 20)         # PNG
    assert is_real_image(b"GIF89a" + b"\x00" * 20)                     # GIF
    assert is_real_image(b"RIFF\x00\x00\x00\x00WEBP" + b"\x00" * 8)   # WebP


def test_magic_bytes_menolak_non_gambar():
    assert not is_real_image(b"<?php echo 'shell'; ?>")
    assert not is_real_image(b"MZ\x90\x00")   # executable
    assert not is_real_image(b"")
