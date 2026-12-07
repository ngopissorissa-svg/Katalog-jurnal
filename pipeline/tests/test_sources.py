import pytest

from pipeline.sources import SourcesError, load_sources


def test_sources_yaml_bawaan_valid():
    packs = load_sources()
    assert packs and packs[0].pack_id == "studi-islam-id"
    assert len(packs[0].jurnal) >= 2


JURNAL = "packs:\n- pack_id: a\n  jurnal:\n  - {{nama: X, oai_url: 'https://x/oai', {}}}\n"


def _tulis(tmp_path, isi):
    p = tmp_path / "s.yaml"
    p.write_text(isi, encoding="utf-8")
    return p


def test_issn_salah_ditolak(tmp_path):
    p = _tulis(tmp_path, JURNAL.format("issn: '123'"))
    with pytest.raises(SourcesError, match="ISSN"):
        load_sources(p)


def test_lisensi_tak_dikenal_ditolak(tmp_path):
    p = _tulis(tmp_path, JURNAL.format("lisensi_default: bebas"))
    with pytest.raises(SourcesError, match="lisensi"):
        load_sources(p)
