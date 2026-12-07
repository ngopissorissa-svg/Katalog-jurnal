import json

from pipeline.normalize import normalize
from pipeline.packdb import create_pack


def _isi(conn):
    conn.execute("INSERT INTO journals(id, nama) VALUES (1, 'Jurnal Uji')")
    judul = "Konsep al-maṣlaḥah dalam fikih"
    conn.execute(
        "INSERT INTO articles(id, journal_id, judul, penulis_json, judul_norm, penulis_norm)"
        " VALUES (1, 1, ?, ?, ?, ?)",
        (judul, json.dumps([{"nama": "Ahmad"}]), normalize(judul), "ahmad"),
    )
    teks = "قَالَ الْإِمَامُ: الْمَصْلَحَةُ مُعْتَبَرَةٌ"
    conn.execute(
        "INSERT INTO sections(id, article_id, urutan, judul_bagian, teks, judul_norm, teks_norm)"
        " VALUES (1, 1, 1, 'Pembahasan', ?, 'pembahasan', ?)",
        (teks, normalize(teks)),
    )
    conn.execute("INSERT INTO fts_sections(fts_sections) VALUES ('rebuild')")
    conn.execute("INSERT INTO fts_articles(fts_articles) VALUES ('rebuild')")


def test_paket_kosong_punya_semua_tabel(tmp_path):
    conn = create_pack(tmp_path / "p.sqlite", {"pack_id": "uji"})
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master")}
    for t in ("meta", "journals", "articles", "sections", "refs", "fts_sections", "fts_articles"):
        assert t in names
    assert conn.execute("SELECT value FROM meta WHERE key='pack_id'").fetchone()[0] == "uji"


def test_cari_arab_tanpa_harakat_menemukan_teks_berharakat(tmp_path):
    conn = create_pack(tmp_path / "p.sqlite")
    _isi(conn)
    q = normalize("المصلحة")
    rows = conn.execute(
        "SELECT rowid FROM fts_sections WHERE fts_sections MATCH ?", (f'"{q}"',)
    ).fetchall()
    assert rows == [(1,)]


def test_cari_latin_tanpa_diakritik(tmp_path):
    conn = create_pack(tmp_path / "p.sqlite")
    _isi(conn)
    rows = conn.execute(
        "SELECT rowid FROM fts_articles WHERE fts_articles MATCH 'maslahah'"
    ).fetchall()
    assert rows == [(1,)]
