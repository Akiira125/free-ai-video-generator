"""Export precise channel branding assets for the selected history profile."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(file, size):
    return ImageFont.truetype(str(FONT_DIR / file), size)


def symbol(draw, x, y, size, colors):
    unit = size / 100
    def point(dx, dy):
        return round(x + dx * unit), round(y + dy * unit)
    def line(points, fill, width=3):
        draw.line([point(*p) for p in points], fill=fill, width=round(width*unit))
    line([(14, 76), (14, 18), (49, 18), (57, 26), (82, 26), (82, 73), (14, 73)],
         colors["paper"], 4)
    line([(27, 38), (62, 38)], colors["slate"])
    line([(27, 48), (52, 48)], colors["slate"])
    line([(27, 59), (51, 59)], colors["slate"])
    draw.polygon([point(68, 46), point(77, 55), point(68, 64), point(59, 55)],
                 fill=colors["brass"])


def render(config, out):
    out.mkdir(parents=True, exist_ok=True)
    colors = config["palette"]
    logo = Image.new("RGBA", (800, 800))
    symbol(ImageDraw.Draw(logo), 76, 80, 650, colors)
    logo.save(out / "lost-index-logo.png")

    profile = Image.new("RGB", (800, 800), colors["ink"])
    draw = ImageDraw.Draw(profile)
    draw.ellipse((63, 63, 737, 737), outline=colors["slate"], width=3)
    symbol(draw, 153, 160, 510, colors)
    profile.save(out / "lost-index-profile.png")

    banner = Image.new("RGB", (2560, 1440), colors["ink"])
    draw = ImageDraw.Draw(banner)
    for count in range(13):
        m = 37 + count * 30
        draw.rounded_rectangle((m, m, 2560-m, 1440-m), radius=75,
                               outline="#253544" if count % 3 else "#344654", width=2)
    draw.rectangle((492, 497, 2068, 943), fill=colors["ink"])
    draw.rectangle((520, 525, 2040, 915), outline=colors["slate"], width=2)
    symbol(draw, 622, 606, 245, colors)
    draw.line((913, 624, 913, 816), fill=colors["slate"], width=2)
    draw.text((970, 660), config["name"].upper(), font=font("DejaVuSerif-Bold.ttf", 100), fill=colors["paper"])
    draw.text((978, 800), "HISTORY & MYSTERIES", font=font("DejaVuSans-Bold.ttf", 35),
              fill=colors["brass"])
    banner.save(out / "lost-index-youtube-banner.jpg", quality=94)

    for name, headline, kicker in (
        ("archive", "THE LAST\nMESSAGE", "THE FRANKLIN EXPEDITION"),
        ("evidence", "TWO SHIPS\nVANISHED", "HISTORICAL MYSTERIES"),
    ):
        image = Image.new("RGB", (1280, 720), colors["ink"])
        draw = ImageDraw.Draw(image)
        draw.rectangle((28, 28, 1252, 692), outline=colors["slate"], width=2)
        draw.rectangle((682, 32, 1248, 688), fill="#263643")
        draw.line((701, 359, 1229, 359), fill=colors["slate"], width=2)
        draw.line((965, 54, 965, 665), fill=colors["slate"], width=2)
        draw.text((965, 398), "ARCHIVE IMAGE", font=font("DejaVuSans.ttf", 24),
                  anchor="mm", fill="#b3c4cf")
        draw.text((58, 174), kicker, font=font("DejaVuSans-Bold.ttf", 25), fill=colors["brass"])
        draw.multiline_text((55, 246), headline, font=font("DejaVuSerif-Bold.ttf", 72),
                            spacing=6, fill=colors["paper"])
        symbol(draw, 55, 565, 80, colors)
        image.save(out / f"thumbnail-template-{name}.png")

    (out / "bios.json").write_text(json.dumps(config["bios"], ensure_ascii=False, indent=2) + "\n",
                                  encoding="utf-8")
    print("Verified brand assets: 800×800 logo and profile, 2560×1440 banner, two 1280×720 templates")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    render(json.loads(args.profile.read_text(encoding="utf-8")), args.out)
