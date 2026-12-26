"""Export loops directly from the two packaged WebP files. No source models needed."""

from PIL import Image, ImageDraw, ImageFont

from pack import ASSETS, CATS, COUNTS, H, ROOT, STATES, W, cells, validate

OUT = ROOT / "qa"
DELAYS = [
    [660, 200, 80, 100, 90, 330],
    [90] * 8,
    [90] * 8,
    [150, 100, 170, 110],
    [150, 90, 170, 90, 120],
    [200, 110, 90, 110, 240, 120, 110, 190],
    [150] * 5 + [260],
    [120] * 6,
    [150] * 5 + [280],
    [110] * 16,
]
NAMES = (*STATES[:9], "look")


def sequence(cat):
    sheet = validate(ASSETS / f"codex-cat-{cat}" / "spritesheet.webp")
    rows = [list(cells(sheet, r))[:count] for r, count in enumerate(COUNTS)]
    return rows[:9] + [rows[9] + rows[10]]


def matte(cell):
    bg = Image.new("RGB", cell.size, "#dbe4e9")
    bg.paste(cell, mask=cell.getchannel("A"))
    return bg


def gif(path, frames, delays):
    # A shared palette keeps fur colours and the preview backdrop stable.
    w, h = frames[0].size
    samples = frames[:: max(1, len(frames) // 12)]
    strip = Image.new("RGB", (w, h * len(samples)))
    for i, sample in enumerate(samples):
        strip.paste(sample, (0, h * i))
    palette = strip.quantize(colors=256)
    first = frames[0]
    frames = [image.quantize(palette=palette, dither=Image.Dither.NONE) for image in frames]
    # Keep solid backdrop colours exact when encoding the shared GIF palette.
    table = frames[0].getpalette()
    for point in ((0, 0), (0, h - 1)):
        k = frames[0].getpixel(point) * 3
        table[k : k + 3] = first.getpixel(point)
    for frame in frames:
        frame.putpalette(table)
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=delays,
        loop=0,
        optimize=False,
        disposal=1,
    )
    with Image.open(path) as animation:
        if animation.n_frames != len(delays):
            raise ValueError(f"Unexpected duplicate poses in {path}")


def contact(folder, rows):
    sheet = Image.new("RGB", (8 * W, 11 * (H + 28)), "#eff3f5")
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default(size=14)
    for index, frames in enumerate(rows):
        for i, cell in enumerate(frames):
            x, y = (i % 8) * W, (index + i // 8) * (H + 28)
            label = f"{NAMES[index]}  {i + 1}" if index < 9 else f"{22.5 * i:g}°"
            sheet.paste(matte(cell), (x, y))
            draw.text((x + W // 2, y + H + 14), label, font=font, anchor="mm", fill="#304355")
    sheet.paste(matte(rows[0][0]), (6 * W, 0))
    draw.text((6.5 * W, H + 14), "neutral", font=font, anchor="mm", fill="#304355")
    sheet.save(folder / "contact.png")


def individual(cat, rows):
    folder = OUT / cat
    folder.mkdir(parents=True, exist_ok=True)
    contact(folder, rows)
    for name, frames, delays in zip(NAMES, rows, DELAYS, strict=True):
        gif(folder / (name + ".gif"), list(map(matte, frames)), delays)
    for name, order in [("all", range(10)), ("idle-jump-idle", [0, 4, 0])]:
        gif(
            folder / (name + ".gif"),
            [matte(frame) for j in order for frame in rows[j]],
            [delay for j in order for delay in DELAYS[j]],
        )


def pair(first, second):
    # The backdrop and caption belong only to the preview, never to the sprites.
    base = Image.new("RGB", (480, 260), "#dfc6ac")
    draw = ImageDraw.Draw(base)
    draw.rectangle((0, 171, 480, 260), fill="#f1dfcb")
    font = ImageFont.load_default(size=16)
    for x, label, color in [(120, "YIYI", "#ac531e"), (360, "XIAOMI", "#475c73")]:
        draw.text((x, 232), label, font=font, anchor="mm", fill=color)
    frames, times = [], []
    for row in (0, 3, 4, 9, 1, 2, 5, 6, 7, 8):
        for a, b, delay in zip(first[row], second[row], DELAYS[row], strict=True):
            shot = base.copy()
            for i, cell in enumerate([a, b]):
                shot.paste(cell, (24 + 240 * i, 10), mask=cell.getchannel("A"))
            frames.append(shot)
            times.append(delay)
    gif(OUT / "cats.gif", frames, times)


if __name__ == "__main__":
    cats = [sequence(cat) for cat in CATS]
    for name, rows in zip(CATS, cats):
        individual(name, rows)
    pair(*cats)
