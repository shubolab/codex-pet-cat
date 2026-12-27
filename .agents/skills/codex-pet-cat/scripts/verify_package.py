"""Check a bundled or installed Codex cat against the bundled SHA-256 manifest."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "assets"
NAMES = {"codex-cat-yiyi": "一一", "codex-cat-xiaomi": "小米", "codex-cat-yaoling": "幺零"}
CATS = {pet_id.removeprefix("codex-cat-"): pet_id for pet_id in NAMES}
FILES = ("pet.json", "spritesheet.webp")
SIZE = (1536, 2288)


def webp_size(data: bytes) -> tuple[int, int]:
    """Read the canvas header only. The checksum covers the entire encoded image."""
    if (
        len(data) < 30
        or data[:4] != b"RIFF"
        or data[8:12] != b"WEBP"
        or int.from_bytes(data[4:8], "little") != len(data) - 8
    ):
        raise ValueError("Invalid or truncated WebP")
    if data[12:16] == b"VP8L" and data[20] == 0x2F:
        bits = int.from_bytes(data[21:25], "little")
        if bits >> 28 == 1:  # Alpha present, lossless format version zero.
            return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if data[12:16] == b"VP8X" and data[20] & 0x12 == 0x10:  # Alpha, no animation.
        return int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1
    raise ValueError("Expected a single transparent WebP")


def verify(directory: Path) -> None:
    pet_id = directory.name
    if pet_id not in NAMES or directory.is_symlink() or not directory.is_dir():
        raise ValueError(f"Expected a cat package directory: {directory}")

    # Never trust a manifest supplied by an installed directory.
    manifest = ASSETS / pet_id / "checksums.sha256"
    lines = manifest.read_text(encoding="ascii").splitlines()
    if len(lines) != len(FILES):
        raise ValueError(f"Invalid checksum manifest: {manifest}")
    for name in FILES:
        path = directory / name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 20 * 1024**2:
            raise ValueError(f"Missing, linked or oversized file: {path}")
        data = path.read_bytes()
        if f"{sha256(data).hexdigest()}  {name}" not in lines:
            raise ValueError(f"SHA-256 mismatch: {path}")
        if name == "pet.json":
            pet = json.loads(data)
            expected = {
                "id": pet_id,
                "displayName": NAMES[pet_id],
                "spriteVersionNumber": 2,
                "spritesheetPath": "spritesheet.webp",
            }
            if not isinstance(pet, dict) or any(pet.get(k) != v for k, v in expected.items()):
                raise ValueError(f"Invalid Codex v2 pet metadata: {path}")
        elif webp_size(data) != SIZE:
            raise ValueError(f"Expected a 1536x2288 atlas: {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    choice = parser.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all", action="store_true", help="Check all bundled cats")
    choice.add_argument("directory", nargs="?", type=Path)
    args = parser.parse_args()
    paths = [ASSETS / cat for cat in CATS.values()] if args.all else [args.directory.expanduser()]
    results = []
    for directory in paths:
        try:
            verify(directory)
        except (OSError, ValueError) as exc:
            results.append({"package": str(directory), "ok": False, "error": str(exc)})
        else:
            results.append(
                {
                    "package": str(directory),
                    "ok": True,
                    "spriteVersionNumber": 2,
                    "width": SIZE[0],
                    "height": SIZE[1],
                }
            )
    ok = all(row["ok"] for row in results)
    print(json.dumps({"ok": ok, "packages": results}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
