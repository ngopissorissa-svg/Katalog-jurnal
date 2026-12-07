"""Membaca dan memvalidasi pipeline/sources.yaml."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "sources.yaml"

ALLOWED_LICENSES = {
    "cc-by",
    "cc-by-sa",
    "cc-by-nc",
    "cc-by-nc-sa",
    "cc-by-nd",
    "cc-by-nc-nd",
    "cc0",
}
_ISSN = re.compile(r"^\d{4}-\d{3}[\dX]$")
_PACK_ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")


class SourcesError(ValueError):
    pass


@dataclass(frozen=True)
class Journal:
    nama: str
    issn: str | None
    oai_url: str
    bahasa: tuple[str, ...]
    lisensi_default: str | None  # None = belum diverifikasi; teks lengkap tidak boleh diambil
    url: str | None = None
    sinta_rank: int | None = None


@dataclass(frozen=True)
class Pack:
    pack_id: str
    nama: str
    jurnal: tuple[Journal, ...] = field(default_factory=tuple)


def _journal(raw: dict, where: str) -> Journal:
    for key in ("nama", "oai_url"):
        if not raw.get(key):
            raise SourcesError(f"{where}: kolom '{key}' wajib diisi")
    issn = raw.get("issn")
    if issn is not None and not _ISSN.match(str(issn)):
        raise SourcesError(f"{where}: ISSN '{issn}' tidak valid (format 1234-567X)")
    oai = str(raw["oai_url"])
    if not oai.startswith("https://") and not oai.startswith("http://"):
        raise SourcesError(f"{where}: oai_url harus URL http(s)")
    lis = raw.get("lisensi_default")
    if lis is not None and lis not in ALLOWED_LICENSES:
        raise SourcesError(f"{where}: lisensi_default '{lis}' tidak dikenal")
    bahasa = raw.get("bahasa") or []
    if isinstance(bahasa, str):
        bahasa = [b.strip() for b in bahasa.split(",")]
    rank = raw.get("sinta_rank")
    if rank is not None and rank not in range(1, 7):
        raise SourcesError(f"{where}: sinta_rank harus 1-6")
    return Journal(
        nama=str(raw["nama"]),
        issn=issn,
        oai_url=oai,
        bahasa=tuple(bahasa),
        lisensi_default=lis,
        url=raw.get("url"),
        sinta_rank=rank,
    )


def load_sources(path: Path | str = DEFAULT_PATH) -> list[Pack]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    packs: list[Pack] = []
    seen: set[str] = set()
    for i, raw in enumerate(data.get("packs") or []):
        pid = raw.get("pack_id", "")
        if not _PACK_ID.match(pid):
            raise SourcesError(f"packs[{i}]: pack_id '{pid}' harus huruf kecil/angka/tanda hubung")
        if pid in seen:
            raise SourcesError(f"pack_id '{pid}' ganda")
        seen.add(pid)
        jurnal = tuple(
            _journal(j, f"{pid}.jurnal[{k}]") for k, j in enumerate(raw.get("jurnal") or [])
        )
        packs.append(Pack(pack_id=pid, nama=str(raw.get("nama", pid)), jurnal=jurnal))
    return packs
