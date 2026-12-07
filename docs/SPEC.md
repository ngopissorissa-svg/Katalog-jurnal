# SPEC — Katalog Jurnal ala Shamela

Versi spesifikasi: 0.1 (Fase 0). Dokumen ini adalah acuan bersama untuk semua fase.
Tempel isinya ke agen AI coding bersama prompt fase supaya konteks konsisten.

## 1. Konsep

Aplikasi Android berisi katalog jurnal open access yang bisa dicari full-text **secara offline**,
seperti Shamela untuk kitab.

| Shamela | Aplikasi ini |
| --- | --- |
| Kitab | Artikel |
| Kategori | Jurnal / bidang |
| Bab | Bagian artikel (Abstrak, Pendahuluan, Metode, Hasil, Kesimpulan, Daftar Pustaka) |
| Unduh kitab | Unduh **paket** `.sqlite` per bidang |

Pasar awal: mahasiswa, dosen, dan perpustakaan kampus di Indonesia, dengan ceruk jurnal studi
Islam berbahasa Indonesia dan Arab.

## 2. Arsitektur

```
 sources.yaml ──► [1 harvest OAI-PMH] ──► [2 enrich OpenAlex/Crossref] ──► [3 cek lisensi]
                                                                              │
                     hanya lisensi CC/CC0 ◄───────────────────────────────────┘
                              │
                              ▼
                  [4 unduh PDF] ──► [5 ekstrak per halaman + segmentasi bagian] ──► [6 bersihkan]
                                                                                       │
   pipeline/data/<pack_id>/*.jsonl ◄───────────────────────────────────────────────────┘
                              │
                              ▼
         [build_pack] ──► packs/<pack_id>-v<N>.sqlite ──► zip/zstd + manifest.json
                                                                │
                                        GitHub Releases / Drive / object storage
                                                                │
                                                                ▼
                    Aplikasi Android: Pustaka · Jelajah · Cari · Baca · Detail artikel
                                     (+ user.sqlite terpisah untuk catatan & koleksi)
```

| Lapisan | Pilihan | Catatan |
| --- | --- | --- |
| Pipeline data | Python 3.11+, httpx, PyMuPDF | Jalan di laptop atau VPS, bukan di HP |
| Paket konten | SQLite + FTS5 | Satu file per paket bidang, read-only di aplikasi |
| Aplikasi | Sama dengan Turats Thalabah | Modul pencarian, pembaca, dan normalisasi Arab disalin (bukan dibagi) |
| Distribusi paket | GitHub Releases dulu (gratis, ≤2 GB per file) | Pindah ke object storage bila trafik besar |
| Pembayaran | Google Play Billing | Fase 5 |

## 3. Sumber data

| Sumber | Dipakai untuk | Akses |
| --- | --- | --- |
| OAI-PMH OJS tiap jurnal | Metadata utama, field `rights`, tautan PDF | Bebas. `ListRecords`, `metadataPrefix=oai_dc`, ikuti `resumptionToken` |
| [OpenAlex](https://openalex.org) | Penulis, topik, referensi, sitasi (data CC0) | Perlu **API key gratis** untuk skala nyata (anggaran harian gratis; tanpa key sangat terbatas dan cursor paging tidak bisa). Simpan di env `KJ_OPENALEX_KEY` |
| [Crossref REST API](https://api.crossref.org) | Cadangan metadata per DOI, referensi | Bebas; isi `mailto` di User-Agent untuk polite pool |
| [Unpaywall](https://unpaywall.org/products/api) | `best_oa_location.license` per DOI | Bebas; wajib parameter `email` |
| [DOAJ](https://doaj.org) | Lisensi tingkat jurnal, validasi jurnal OA | Bebas |
| [Garuda](https://garuda.kemdiktisaintek.go.id) / SINTA | Menemukan jurnal Indonesia dan peringkat SINTA | Manual, untuk mengisi `sources.yaml` |

Aturan sopan: jeda ≥1 detik per host, User-Agent `katalog-jurnal-bot/0.1 (mailto:<KJ_CONTACT_EMAIL>)`,
cache semua respons di `pipeline/cache/`, hormati `Retry-After`.

### 3.1 Format `pipeline/sources.yaml`

```yaml
packs:
  - pack_id: studi-islam-id        # huruf kecil, angka, tanda hubung
    nama: Studi Islam Indonesia
    jurnal:
      - nama: Studia Islamika
        issn: "0215-0492"
        url: https://...
        oai_url: https://.../oai    # cek dengan ?verb=Identify
        bahasa: [en, id, ar]
        lisensi_default: null       # null = belum dicek manual
        sinta_rank: 1
```

### 3.2 Format JSONL antara (`pipeline/data/<pack_id>/*.jsonl`)

Satu baris per artikel:

```json
{"oai_id": "...", "journal_issn": "0215-0492", "doi": "10.xxxx/...", "judul": "...",
 "penulis": [{"nama": "...", "orcid": null, "afiliasi": null}], "abstrak": "...",
 "kata_kunci": ["..."], "tahun": 2024, "volume": "31", "nomor": "2", "halaman": "201-230",
 "bahasa": "en", "lisensi": "cc-by-sa", "lisensi_sumber": "oai_rights|unpaywall|journal_default",
 "allowed_fulltext": true, "alasan_lisensi": "...", "url_sumber": "https://...",
 "pdf_url": "https://...",
 "sections": [{"urutan": 1, "judul_bagian": "Abstract", "jenis_bagian": "abstrak",
               "halaman_awal": 201, "halaman_akhir": 201, "teks": "..."}],
 "refs": [{"urutan": 1, "teks_referensi": "...", "doi_tujuan": null}]}
```

## 4. Skema paket `.sqlite`

Sumber kebenaran: [`pipeline/pipeline/schema.sql`](../pipeline/pipeline/schema.sql)
(`PRAGMA user_version = 1`).

| Tabel | Kolom utama | Fungsi |
| --- | --- | --- |
| `meta` | key/value: pack_id, nama, versi, tanggal_build, jumlah_artikel, lisensi_ringkas, schema_version | Info paket |
| `journals` | id, nama, issn, eissn, penerbit, url, bahasa, sinta_rank | Rak / kategori |
| `articles` | id, journal_id, doi, judul, penulis_json, abstrak, tahun, volume, nomor, bahasa, lisensi, tier, url_sumber, has_fulltext, *_norm | Satu baris per artikel |
| `sections` | id, article_id, urutan, judul_bagian, jenis_bagian, halaman_awal, halaman_akhir, teks, teks_norm | Seperti bab kitab |
| `refs` | article_id, urutan, teks_referensi, doi_tujuan | Referensi yang bisa diklik |
| `fts_sections` | FTS5 (external content) atas judul_norm + teks_norm | Pencarian isi |
| `fts_articles` | FTS5 (external content) atas judul_norm + penulis_norm + abstrak_norm | Pencarian metadata (gratis) |

Keputusan desain:

- **Teks asli dan teks pencarian dipisah.** Kolom `*_norm` hanya untuk FTS. Tampilan selalu dari
  kolom asli. Karena FTS5 external content, `snippet()` menghasilkan cuplikan dari teks
  ternormalisasi (tanpa harakat). Untuk cuplikan berharakat, aplikasi mencari posisi kata di teks
  asli (cara yang sama dengan Shamela/Turats Thalabah).
- **Penanda halaman** di `sections.teks` ditulis `\f<nomor>\n` agar pembaca bisa menaruh nomor
  halaman PDF asli di margin.
- **Kolom `tier`**: `free` atau `premium`. Artikel CC BY-NC/NC-SA selalu `free` (lihat bagian 6).
- Setelah build: `INSERT INTO fts_*(fts_*) VALUES('rebuild')`, `optimize`, `ANALYZE`, `VACUUM`.

### 4.1 Normalisasi pencarian

Implementasi: [`pipeline/pipeline/normalize.py`](../pipeline/pipeline/normalize.py). Aplikasi
**wajib** memakai aturan yang sama untuk kueri.

- Arab: NFC, hapus harakat (U+0610–061A, U+064B–065F, U+0670, U+06D6–06ED) dan tatwil;
  أ إ آ ٱ → ا, ة → ه, ى → ي.
- Latin: huruf kecil, hapus diakritik (ṣ → s), plus tokenizer `unicode61 remove_diacritics 2`.

### 4.2 `manifest.json`

```json
{"schema": 1, "generated": "2026-12-08T00:00:00Z",
 "packs": [{"pack_id": "studi-islam-id", "nama": "Studi Islam Indonesia", "versi": 1,
            "jumlah_artikel": 812, "ukuran": 104857600, "ukuran_terpasang": 314572800,
            "sha256": "...", "kompresi": "zip", "url": "https://github.com/.../releases/download/..."}]}
```

Update: versi naik, aplikasi mengunduh ulang paket utuh. Delta update ditunda sampai setelah MVP.

## 5. Aplikasi (ringkas, detail di Fase 3)

Layar: Pustaka, Jelajah (Paket → Jurnal → Tahun/Volume → Artikel), Cari (lintas paket, filter
jurnal/tahun/bahasa, cuplikan disorot), Baca (daftar isi per bagian, nomor halaman, RTL, mode
gelap), Detail artikel (metadata, lisensi, DOI, referensi yang bisa diklik).

Data pengguna (sorotan, catatan, koleksi, entitlement) ada di `user.sqlite` terpisah, tidak
pernah di dalam paket.

## 6. Aturan lisensi konten

| Lisensi artikel | Teks lengkap di paket | Tingkat | AI ringkasan |
| --- | --- | --- | --- |
| CC0, CC BY, CC BY-SA | Ya | Premium | Ya |
| CC BY-NC, CC BY-NC-SA | Ya, sampai ada pendapat ahli hukum | **Gratis saja** | Ya |
| CC BY-ND, CC BY-NC-ND | Ya, utuh tanpa diubah | ND: premium, NC-ND: gratis | **Tidak** |
| Tidak jelas / berlangganan | **Tidak**: metadata + abstrak (bila terbuka) + DOI | Gratis | Tidak |

Urutan penentuan lisensi per artikel: field `rights` OAI → Unpaywall `best_oa_location.license`
→ `lisensi_default` jurnal (hanya bila sudah diverifikasi manual). Bila semua kosong: tidak
mengunduh PDF.

Wajib: atribusi (penulis, judul, jurnal, lisensi, tautan sumber) di setiap artikel; halaman
"Ajukan penghapusan" dengan email kontak, diproses ≤7 hari.

## 7. Tahapan kerja

| Fase | Isi | Kriteria selesai |
| --- | --- | --- |
| 0 Persiapan | Repo, SPEC ini, `sources.yaml` 3 paket pilot (10–30 jurnal masing-masing) | Kerangka di-merge, OAI tiap jurnal pilot lolos `?verb=Identify` |
| 1 Pipeline panen | harvest_oai, enrich, license, extract, laporan | ≥500 artikel di 1 paket; ≥80% artikel CC terekstrak bersih (cek 20 sampel) |
| 2 Format paket | build_pack, manifest, benchmark | ≤150 MB terkompresi; FTS 3 kata <200 ms; Arab tanpa harakat menemukan teks berharakat |
| 3 Aplikasi MVP | 5 layar, pengunduh paket, lintas paket | Cari 1 paket <1 dtk, buka artikel <500 ms, jalan dalam mode pesawat |
| 4 Fitur peneliti | Sorotan, koleksi, ekspor APA/IEEE/BibTeX/RIS, sync Drive | 5 penguji ekspor BibTeX ke Zotero/Mendeley tanpa error |
| 5 Monetisasi | Play Billing, paywall, kode institusi | Pembelian uji end-to-end berhasil |
| 6 Rilis | Survei harga, closed testing, produksi, pilot institusi | Live di Play Store + ≥1 pelanggan/institusi |

## 8. Keputusan terbuka

- Nama aplikasi dan package id.
- Stack aplikasi persis (mengikuti Turats Thalabah).
- Daftar 3 paket pilot dan jurnalnya.
- Tempat distribusi paket (default: GitHub Releases).
