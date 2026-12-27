"""Fit Blender frames to the Codex v2 grid, then check the lossless WebP."""

from __future__ import annotations

import argparse
from hashlib import sha256
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / ".agents/skills/codex-pet-cat/assets"
CATS = ("yiyi", "xiaomi", "yaoling")
W, H = 192, 208
STATES = (
    "idle",
    "running-right",
    "running-left",
    "waving",
    "jumping",
    "failed",
    "waiting",
    "running",
    "review",
    "look-1",
    "look-2",
)
COUNTS = (6, 8, 8, 4, 5, 8, 6, 6, 6, 8, 8)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def cells(sheet, row):
    for col in range(8):
        yield sheet.crop((col * W, row * H, (col + 1) * W, (row + 1) * H))


def validate(path):
    """Decode the actual package file. Check all 88 slots including the neutral."""
    check(0 < path.stat().st_size <= 20 * 1024**2, f"invalid size: {path}")
    with Image.open(path) as image:
        check(
            image.format == "WEBP"
            and image.n_frames == 1
            and image.mode == "RGBA"
            and image.size == (8 * W, 11 * H),
            f"wrong format: {path}",
        )
        sheet = image.copy()
    baseline = []
    directions = set()
    for row, count in enumerate(COUNTS):
        seen = directions if row >= 9 else set()
        frames = list(cells(sheet, row))
        if row == 0:
            check(frames[6].tobytes() == frames[0].tobytes(), "incorrect neutral frame")
        for col, frame in enumerate(frames):
            pos = f"{STATES[row]}[{col}]"
            alpha = frame.getchannel("A")
            box = alpha.getbbox()
            if col >= count:
                if (row, col) != (0, 6):
                    check(not box, f"unexpected content at {pos}")
                continue
            check(box and min(box[0], box[1], W - box[2], H - box[3]) >= 2, f"edge at {pos}: {box}")
            check(sum(alpha.histogram()[17:]) >= 400, f"empty pose at {pos}")
            check(frame.tobytes() not in seen, f"repeated pose at {pos}")
            seen.add(frame.tobytes())
            bottom = alpha.point(lambda a: 255 if a > 16 else 0).getbbox()[3]
            if (row, col) == (0, 0):
                ground = bottom
            if row == 4:
                baseline.append(bottom)
            if row >= 9:
                check(abs(ground - bottom) <= 1, f"foot drift at {pos}")
    check(ground - min(baseline) >= 8 and abs(ground - baseline[-1]) <= 5, "check jump and landing")
    return sheet


def fit(source, dest):
    """Use one transform per camera. Keep the vertical lift and tail arcs intact."""
    dest.mkdir(parents=True, exist_ok=True)
    frames = {}
    for row, count in enumerate(COUNTS):
        for col in range(count):
            path = source / f"{row:02}-{col:02}.png"
            with Image.open(path) as im:
                check(im.mode == "RGBA" and im.width == im.height, f"expected square RGBA: {path}")
                check(im.getbbox(), f"empty source: {path}")
                left, top, right, bottom = im.getbbox()
                check(
                    min(left, top, im.width - right, im.height - bottom) > 1,
                    f"source clipped at {path}",
                )
                frames[row, col] = im.copy()
    check(len({im.size for im in frames.values()}) == 1, "inconsistent render sizes")
    canvas = frames[0, 0].width
    for view in (0, 1, 2):
        group = {
            key: im for key, im in frames.items() if (key[0] if key[0] in (1, 2) else 0) == view
        }
        x0, y0, x1, y1 = zip(*(im.getbbox() for im in group.values()))
        left, top, right, bottom = min(x0), min(y0), max(x1), max(y1)
        size = round(canvas * min((W - 14) / (right - left), (H - 15) / (bottom - top)))
        scale = size / canvas
        x = round((left + right) * scale / 2 - W / 2)
        y = round(bottom * scale - (H - 8))
        print(source.name, "camera", view, "scaled canvas", size, "crop", x, y)
        for (row, col), im in group.items():
            frame = im.resize((size, size), Image.Resampling.LANCZOS).crop((x, y, x + W, y + H))
            folder = dest / STATES[row]
            folder.mkdir(exist_ok=True)
            frame.save(folder / f"{col:02}.png")


def pack(frames, package):
    sheet = Image.new("RGBA", (8 * W, 11 * H))
    for row, count in enumerate(COUNTS):
        for col in range(count):
            with Image.open(frames / STATES[row] / f"{col:02}.png") as image:
                sheet.alpha_composite(image, (col * W, row * H))
    sheet.paste(sheet.crop((0, 0, W, H)), (6 * W, 0))
    stage = frames.parent / "spritesheet.webp"
    sheet.save(stage, lossless=True, quality=100, method=6, exact=True)
    check(validate(stage).tobytes() == sheet.tobytes(), "WebP round trip changed pixels")
    (package / stage.name).write_bytes(stage.read_bytes())
    manifest = "".join(
        f"{sha256((package / name).read_bytes()).hexdigest()}  {name}\n"
        for name in ("pet.json", "spritesheet.webp")
    )
    (package / "checksums.sha256").write_bytes(manifest.encode("ascii"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("renders", type=Path, help="parent directory of the per-cat render folders")
    parser.add_argument("--work", type=Path, default=ROOT / "build")
    parser.add_argument("--cat", choices=CATS)
    args = parser.parse_args()
    for cat in [args.cat] if args.cat else CATS:
        output = args.work / cat / "frames"
        fit(args.renders / cat, output)
        pack(output, ASSETS / f"codex-cat-{cat}")
