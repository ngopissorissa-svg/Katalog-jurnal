"""CLI: python -m pipeline <perintah>."""

from __future__ import annotations

import argparse
import sys

from .packdb import create_pack
from .sources import DEFAULT_PATH, load_sources


def cmd_sources(args: argparse.Namespace) -> int:
    for pack in load_sources(args.file):
        print(f"{pack.pack_id}: {pack.nama} ({len(pack.jurnal)} jurnal)")
        for j in pack.jurnal:
            lis = j.lisensi_default or "BELUM DIVERIFIKASI"
            print(f"  - {j.nama} [{j.issn or '-'}] {lis}\n    {j.oai_url}")
    return 0


def cmd_init_pack(args: argparse.Namespace) -> int:
    create_pack(args.out, {"pack_id": args.pack_id, "versi": "0"}).close()
    print(f"Paket kosong dibuat: {args.out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sources", help="tampilkan dan validasi sources.yaml")
    s.add_argument("--file", default=DEFAULT_PATH)
    s.set_defaults(func=cmd_sources)

    i = sub.add_parser("init-pack", help="buat paket .sqlite kosong sesuai skema")
    i.add_argument("--out", required=True)
    i.add_argument("--pack-id", default="contoh")
    i.set_defaults(func=cmd_init_pack)

    # Fase 1: harvest, enrich, extract. Fase 2: build.
    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
