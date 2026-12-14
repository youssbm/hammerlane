"""Make the README pipeline and the tutorial timeline as images, in the banner style.

The project uses images because the GitHub diagram tool can cut labels. Pillow is necessary:

    python scripts/make_diagrams.py
"""

from pathlib import Path

from make_banner import AMBER, BG, DARK, INK, MUTED, TEAL, VIOLET, text, width
from PIL import Image, ImageDraw

ASSETS = Path(__file__).resolve().parents[1] / "docs" / "assets"
EDGE = (64, 74, 116)


def box(d, x, y, w, h, title, lines, accent):
    d.rectangle([x, y, x + w - 1, y + h - 1], fill=DARK, outline=EDGE)
    d.rectangle([x, y, x + w - 1, y + 2], fill=accent)
    top = y + 3 + (h - 3 - (7 + len(lines) * 11)) // 2
    text(d, x + (w - width(title)) // 2, top, title, INK)
    for k, line in enumerate(lines):
        text(d, x + (w - width(line)) // 2, top + 12 + k * 11, line, MUTED)


def arrow(d, x0, y0, x1, y1):
    mid = (x0 + x1) // 2
    d.line([x0, y0, mid, y0, mid, y1, x1, y1], fill=TEAL)
    d.polygon([(x1, y1), (x1 - 4, y1 - 3), (x1 - 4, y1 + 3)], fill=TEAL)


def save(image, name):
    ASSETS.mkdir(parents=True, exist_ok=True)
    big = image.resize((image.width * 2, image.height * 2), Image.Resampling.NEAREST)
    big.save(ASSETS / name, optimize=True)
    print(f"wrote {ASSETS / name}")


def pipeline():
    image = Image.new("RGB", (480, 128), BG)
    d = ImageDraw.Draw(image)
    sources = [
        (8, "CENSUS", "CARRIER, SIZE"),
        (46, "INSPECTIONS", "24 MONTHS"),
        (84, "CRASH FILE", "CRASH RECORDS"),
    ]
    for y, title, line in sources:
        box(d, 10, y, 92, 34, title, [line], TEAL)
        arrow(d, 102, y + 17, 126, 63)
    box(d, 126, 32, 88, 62, "68 FEATURES", ["DATA ON", "25 SEP 2020"], VIOLET)
    arrow(d, 214, 63, 240, 63)
    box(d, 240, 30, 88, 66, "MODELS", ["LIMIX-2", "XGBOOST", "LIGHTGBM", "LOGISTIC"], VIOLET)
    arrow(d, 328, 63, 354, 63)
    box(d, 354, 32, 116, 62, "CRASH RISK", ["OCT 2020 TO", "SEP 2021"], AMBER)
    save(image, "pipeline.png")


def timeline():
    image = Image.new("RGB", (480, 100), BG)
    d = ImageDraw.Draw(image)
    box(
        d,
        8,
        12,
        158,
        76,
        "FEATURES",
        ["BEFORE 25 SEP 2020:", "CENSUS, INSPECTIONS,", "CRASHES ON FILE"],
        TEAL,
    )
    arrow(d, 166, 50, 186, 50)
    box(d, 186, 24, 100, 52, "25 SEP 2020", ["SNAPSHOT DATE"], VIOLET)
    arrow(d, 286, 50, 306, 50)
    box(
        d,
        306,
        12,
        166,
        76,
        "LABEL",
        ["1 OCT 2020 TO", "30 SEP 2021:", "ANY RECORDABLE CRASH?"],
        AMBER,
    )
    save(image, "timeline.png")


if __name__ == "__main__":
    pipeline()
    timeline()
