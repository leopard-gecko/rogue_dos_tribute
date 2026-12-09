#!/usr/bin/env python3
"""Generate rogue-dos.rb from the exact source tarball staged for Release.

The template matches the established leopard-gecko/homebrew-game Formula.
A test-mode Formula is only a preview and must not replace a published Formula.
"""
import argparse
import hashlib
from pathlib import Path
import re

REPO = "leopard-gecko/rogue_dos_tribute"
TEMPLATE = Path(__file__).resolve().parent.parent / "homebrew/templates/rogue-dos.rb.in"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Exact release tag, e.g. v093")
    parser.add_argument("--source", required=True, type=Path,
                        help="Source tar.gz downloaded from this Actions run")
    parser.add_argument("--output-dir", required=True, type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r"v[0-9]{3}", args.tag, flags=re.ASCII):
        parser.error("release tag must consist of v and exactly three digits")
    number = args.tag[1:]
    expected = f"rogue_dos_tribute_jec{number}-src.tar.gz"
    if args.source.name != expected:
        parser.error(f"source archive must be {expected}, got {args.source.name}")
    if not args.source.is_file() or not args.source.stat().st_size:
        parser.error("source archive is missing or empty")

    source_sha256 = hashlib.sha256(args.source.read_bytes()).hexdigest()
    values = {
        "@SOURCE_URL@": f"https://github.com/{REPO}/releases/download/{args.tag}/{expected}",
        "@VERSION@": f"dos-1.4.8.jec.{number}",
        "@SHA256@": source_sha256,
    }
    formula = TEMPLATE.read_text(encoding="utf-8")
    for placeholder, value in values.items():
        if formula.count(placeholder) != 1:
            raise ValueError(f"expected exactly one {placeholder} in template")
        formula = formula.replace(placeholder, value)
    if re.search(r"@[A-Z_]+@", formula):
        raise ValueError("unresolved template placeholder")
    args.output_dir.mkdir(parents=True, exist_ok=True)
    dest = args.output_dir / "rogue-dos.rb"
    dest.write_text(formula, encoding="utf-8")
    print(f"Generated {dest}")
    print(f"Source SHA-256: {source_sha256}")
    print("Publish the draft Release before updating homebrew-game.")


if __name__ == "__main__":
    main()
