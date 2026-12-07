# Katalog-jurnal

Proyek ini membangun aplikasi Android berisi katalog jurnal open access yang bisa dicari
full-text secara offline, seperti Shamela untuk kitab.

**Konsep:** artikel = kitab, jurnal/bidang = kategori, bagian artikel (Abstrak, Metode, Hasil,
Referensi) = bab. Pengguna mengunduh paket `.sqlite` per bidang, lalu mencari tanpa internet.

## Struktur repo

| Folder | Isi |
| --- | --- |
| `docs/SPEC.md` | Spesifikasi: arsitektur, skema paket SQLite/FTS5, aturan lisensi, tahapan kerja |
| `pipeline/` | Pipeline data Python 3.11+: panen OAI-PMH, perkaya metadata, cek lisensi, ekstrak teks, build paket |
| `pipeline/sources.yaml` | Daftar paket dan jurnal sumber |
| `app/` | Aplikasi Android (Fase 3) |
| `packs/` | Hasil build `.sqlite` (tidak di-commit) |

## Mulai cepat (pipeline)

```bash
cd pipeline
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest
python -m pipeline sources            # tampilkan paket dan jurnal di sources.yaml
python -m pipeline init-pack --out ../packs/contoh.sqlite   # buat paket kosong sesuai skema
```

Email kontak untuk "polite pool" OpenAlex/Crossref/Unpaywall diisi lewat variabel lingkungan
`KJ_CONTACT_EMAIL` (jangan di-commit).
