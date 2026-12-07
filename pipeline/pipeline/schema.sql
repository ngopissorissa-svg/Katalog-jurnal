-- Skema paket konten katalog-jurnal, versi skema 1.
-- Satu file .sqlite per paket bidang. Teks asli disimpan apa adanya;
-- kolom *_norm berisi teks ternormalisasi khusus untuk pencarian FTS5.

PRAGMA user_version = 1;

CREATE TABLE IF NOT EXISTS meta (
    key   TEXT PRIMARY KEY,   -- pack_id, nama, versi, tanggal_build, jumlah_artikel,
    value TEXT NOT NULL       -- lisensi_ringkas, schema_version
);

CREATE TABLE IF NOT EXISTS journals (
    id         INTEGER PRIMARY KEY,
    nama       TEXT NOT NULL,
    issn       TEXT,
    eissn      TEXT,
    penerbit   TEXT,
    url        TEXT,
    bahasa     TEXT,             -- kode ISO 639-1, dipisah koma: "id,en,ar"
    sinta_rank INTEGER           -- 1..6, NULL bila tidak terakreditasi
);

CREATE TABLE IF NOT EXISTS articles (
    id            INTEGER PRIMARY KEY,
    journal_id    INTEGER NOT NULL REFERENCES journals(id),
    doi           TEXT,
    judul         TEXT NOT NULL,
    penulis_json  TEXT NOT NULL DEFAULT '[]',  -- [{"nama": "...", "orcid": "...", "afiliasi": "..."}]
    abstrak       TEXT,
    kata_kunci    TEXT,
    tahun         INTEGER,
    volume        TEXT,
    nomor         TEXT,
    halaman       TEXT,
    bahasa        TEXT,
    lisensi       TEXT,          -- cc-by, cc-by-sa, cc-by-nc, cc-by-nc-sa, cc-by-nd, cc0, unknown
    tier          TEXT NOT NULL DEFAULT 'free',  -- free | premium (artikel NC selalu free)
    url_sumber    TEXT,
    has_fulltext  INTEGER NOT NULL DEFAULT 0,
    -- kolom pencarian (ternormalisasi)
    judul_norm    TEXT,
    penulis_norm  TEXT,
    abstrak_norm  TEXT
);
CREATE INDEX IF NOT EXISTS idx_articles_journal_tahun ON articles(journal_id, tahun, volume, nomor);
CREATE UNIQUE INDEX IF NOT EXISTS idx_articles_doi ON articles(doi) WHERE doi IS NOT NULL;

CREATE TABLE IF NOT EXISTS sections (
    id             INTEGER PRIMARY KEY,
    article_id     INTEGER NOT NULL REFERENCES articles(id),
    urutan         INTEGER NOT NULL,
    judul_bagian   TEXT NOT NULL,     -- judul asli, mis. "Metode Penelitian"
    jenis_bagian   TEXT,              -- abstrak|pendahuluan|metode|hasil|pembahasan|kesimpulan|referensi|lain
    halaman_awal   INTEGER,
    halaman_akhir  INTEGER,
    teks           TEXT NOT NULL,     -- teks asli; penanda halaman ditulis "\f<nomor>\n"
    judul_norm     TEXT,
    teks_norm      TEXT
);
CREATE INDEX IF NOT EXISTS idx_sections_article ON sections(article_id, urutan);

CREATE TABLE IF NOT EXISTS refs (
    article_id      INTEGER NOT NULL REFERENCES articles(id),
    urutan          INTEGER NOT NULL,
    teks_referensi  TEXT NOT NULL,
    doi_tujuan      TEXT,
    PRIMARY KEY (article_id, urutan)
);
CREATE INDEX IF NOT EXISTS idx_refs_doi ON refs(doi_tujuan) WHERE doi_tujuan IS NOT NULL;

-- Pencarian full-text di isi artikel (external content: teks tidak disimpan dua kali).
CREATE VIRTUAL TABLE IF NOT EXISTS fts_sections USING fts5(
    judul_norm, teks_norm,
    content='sections', content_rowid='id',
    tokenize='unicode61 remove_diacritics 2'
);

-- Pencarian metadata (tersedia di tingkat gratis untuk semua paket).
CREATE VIRTUAL TABLE IF NOT EXISTS fts_articles USING fts5(
    judul_norm, penulis_norm, abstrak_norm,
    content='articles', content_rowid='id',
    tokenize='unicode61 remove_diacritics 2'
);
