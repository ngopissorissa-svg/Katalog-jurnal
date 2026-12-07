"""Normalisasi teks untuk kolom pencarian (*_norm). Teks asli tidak pernah diubah.

Catatan: setelah Fase 3 dimulai, aturan ini harus identik dengan normalisasi kueri di aplikasi
(diambil dari Turats Thalabah). Bila berbeda, pencarian akan gagal diam-diam.
"""

from __future__ import annotations

import re
import unicodedata

# Harakat, tanwin, sukun, syaddah, dagger alif, dan tanda Qurani
# (U+0610-061A, U+064B-065F, U+0670, U+06D6-06ED).
_AR_DIACRITICS = re.compile("[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_TATWIL = "\u0640"
_AR_MAP = str.maketrans(
    {
        "\u0623": "\u0627",  # أ -> ا
        "\u0625": "\u0627",  # إ -> ا
        "\u0622": "\u0627",  # آ -> ا
        "\u0671": "\u0627",  # ٱ -> ا
        "\u0629": "\u0647",  # ة -> ه
        "\u0649": "\u064a",  # ى -> ي
    }
)
_WS = re.compile(r"\s+")


def normalize_ar(text: str) -> str:
    """Hapus harakat dan tatwil, samakan bentuk alif/ta marbuthah/alif maqshurah."""
    text = unicodedata.normalize("NFC", text)
    text = _AR_DIACRITICS.sub("", text).replace(_TATWIL, "")
    return text.translate(_AR_MAP)


def normalize_latin(text: str) -> str:
    """Huruf kecil dan hapus diakritik Latin (\u00e9 -> e). Huruf Arab tidak tersentuh."""
    decomposed = unicodedata.normalize("NFD", text)
    stripped = "".join(
        ch for ch in decomposed if not (unicodedata.combining(ch) and ord(ch) < 0x0600)
    )
    return unicodedata.normalize("NFC", stripped).lower()


def normalize(text: str | None) -> str:
    """Normalisasi gabungan untuk teks campuran Indonesia/Inggris/Arab."""
    if not text:
        return ""
    return _WS.sub(" ", normalize_latin(normalize_ar(text))).strip()
