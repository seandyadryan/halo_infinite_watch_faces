"""Render the production dial plates and the companion's illustrative previews."""

from pathlib import Path
from math import cos, sin, radians
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "art"
WATCH = ROOT / "watchface/src/main/res"
MOBILE = ROOT / "mobile/src/main/res"
DIAL_SIZE = 450
SCALE = 3
SIZE = DIAL_SIZE * SCALE
CREW = [
    ("aegis", "Aegis", (232, 183, 112)),
    ("tidal", "Tidal", (105, 221, 219)),
    ("cinder", "Cinder", (255, 124, 89)),
    ("vesper", "Vesper", (196, 163, 241)),
]
BASE = (10, 14, 17)
INK = (233, 239, 236)
BAR_YS = tuple(194 - 8 * index for index in range(8))


def font(name, size):
    return ImageFont.truetype(str(ART / "fonts" / f"{name}.ttf"), round(size * SCALE))


def save_png(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, optimize=True)


def dim(color, amount):
    return tuple(round(low + (high - low) * amount) for low, high in zip(BASE, color))


def dial(index, portrait):
    _, name, accent = CREW[index]
    background = Image.new("RGB", (SIZE, SIZE))
    background_draw = ImageDraw.Draw(background)
    for y in range(SIZE):
        height = y / SCALE
        haze = max(0, 1 - abs(height - 145) / 200) * 0.055
        background_draw.line((0, y, SIZE, y), fill=dim(accent, haze))
    draw = ImageDraw.Draw(background)

    def line(points, color, width=1):
        draw.line([(round(x * SCALE), round(y * SCALE)) for x, y in points],
                  fill=color, width=round(width * SCALE), joint="curve")

    def arc(x, y, radius, start, end, color, width=1):
        box = tuple(round(v * SCALE) for v in (x-radius, y-radius, x+radius, y+radius))
        draw.arc(box, start, end, fill=color, width=round(width * SCALE))

    def box(x1, y1, x2, y2, color):
        draw.rectangle(tuple(round(v * SCALE) for v in (x1, y1, x2, y2)), fill=color)

    def dot(x, y, radius, color):
        draw.ellipse(tuple(round(v * SCALE) for v in (x-radius, y-radius, x+radius, y+radius)),
                     fill=color)

    def tracking(value, x, y, size, color):
        face = font("Barlow-SemiBold", size)
        lengths = [draw.textlength(char, font=face) for char in value]
        spacing = 1.9 * SCALE
        left = x * SCALE - (sum(lengths) + spacing * (len(value) - 1)) / 2
        for char, length in zip(value, lengths):
            draw.text((round(left), y * SCALE), char, font=face, fill=color, anchor="lm")
            left += length + spacing

    arc(225, 225, 223, 0, 359, dim(accent, .15))
    arc(225, 225, 211, 0, 359, dim(accent, .29))
    arc(225, 225, 206, 203, 337, dim(accent, .53), 1.6)
    arc(225, 225, 206, 31, 149, dim(accent, .30), 1.3)
    for first, last in [(207, 227), (313, 333), (36, 47), (133, 144), (260, 280)]:
        arc(225, 225, 214, first, last, dim(accent, .78), 2.7)

    for tick in range(60):
        angle = radians(tick * 6 - 90)
        outer = 202
        inner = 194 if tick % 5 == 0 else 199
        line([(225 + radius*cos(angle), 225 + radius*sin(angle)) for radius in (inner, outer)],
             dim(accent, .51 if tick % 5 == 0 else .24), 1.3 if tick % 5 == 0 else 1)
    for radius, opacity in [(68, .17), (88, .23), (108, .36), (122, .15)]:
        arc(225, 157, radius, 0, 359, dim(accent, opacity))
    for angle in range(0, 360, 15):
        direction = radians(angle)
        line([(225 + r*cos(direction), 157 + r*sin(direction)) for r in (110, 115)],
             dim(accent, .29))
    line([(99, 157), (351, 157)], dim(accent, .14))
    line([(225, 58), (225, 254)], dim(accent, .14))
    arc(225, 157, 109, 190, 232, dim(accent, .69), 2)
    arc(225, 157, 109, 308, 350, dim(accent, .69), 2)

    # Use an exterior-connected mask so dark visor details stay intact.
    portrait = portrait.crop(ImageOps.grayscale(portrait).point(lambda p: 255 if p > 14 else 0).getbbox())
    grayscale = ImageOps.grayscale(portrait)
    outside = grayscale.point(lambda pixel: 255 if pixel > 23 else 0)
    padded = ImageOps.expand(outside, border=1, fill=0)
    ImageDraw.floodfill(padded, (0, 0), 125)
    mask = padded.crop((1, 1, outside.width + 1, outside.height + 1))
    mask = mask.point(lambda pixel: 0 if pixel == 125 else 255)
    portrait.putalpha(mask)
    portrait.thumbnail((224 * SCALE, 206 * SCALE), Image.Resampling.LANCZOS)
    fade = portrait.getchannel("A")
    fade_draw = ImageDraw.Draw(fade)
    for offset in range(38 * SCALE):
        y = portrait.height - offset - 1
        if y < 0:
            break
        alpha = offset / (38 * SCALE)
        for x in range(portrait.width):
            pixel = fade.getpixel((x, y))
            if pixel:
                fade_draw.point((x, y), fill=round(pixel * alpha))
    portrait.putalpha(fade)
    background.paste(portrait, ((SIZE-portrait.width)//2, 256*SCALE-portrait.height), portrait)

    # Reticle indicators and panel rules.
    for x, direction in ((57, 1), (393, -1)):
        line([(x + direction*4, 127), (x - direction*8, 139),
              (x - direction*8, 191), (x + direction*4, 203)], dim(accent, .37))
        dot(x+direction*4, 127, 1.3, accent)
        dot(x+direction*4, 203, 1.3, accent)
    for x in (56, 374):
        for y in BAR_YS:
            box(x, y, x+19, y+3, dim(accent, .24))
    tracking("PWR", 65, 218, 10, dim(accent, .85))
    tracking("GOAL", 383, 218, 10, dim(accent, .85))

    line([(213, 42), (225, 32), (237, 42)], accent, 2)
    dot(225, 42, 1.5, accent)
    tracking("ORBITAL SHIFT", 225, 50, 10, dim(accent, .87))
    # Draw the clock panel after the illustration to give the type a clean field.
    outline = [(40, 264), (107, 264), (121, 251), (329, 251), (343, 264), (410, 264),
               (389, 321), (367, 341), (83, 341), (61, 321)]
    draw.polygon([(x*SCALE, y*SCALE) for x, y in outline], fill=BASE)
    line(outline + [outline[0]], dim(accent, .42), 1.3)
    line([(122, 251), (148, 251)], accent, 2.4)
    line([(302, 251), (328, 251)], accent, 2.4)
    tracking(name.upper(), 225, 263, 11, accent)
    line([(105, 358), (345, 358)], dim(accent, .38))
    for x in (186, 264):
        line([(x, 369), (x, 399)], dim(accent, .28))
    for title, x in zip(("BATTERY", "STEPS", "DATE"), (144, 225, 306)):
        tracking(title, x, 373, 10, dim(accent, .87))
    line([(145, 411), (174, 423), (276, 423), (305, 411)], dim(accent, .45))
    dot(225, 423, 2, accent)

    # The black square outside the round dial stays opaque for store previews.
    clip = Image.new("L", (SIZE, SIZE))
    ImageDraw.Draw(clip).ellipse((0, 0, SIZE-1, SIZE-1), fill=255)
    background.putalpha(clip)
    return background


def preview(plate):
    image = plate.copy()
    draw = ImageDraw.Draw(image)
    for x, active_count in ((56, 6), (374, 4)):
        for y in BAR_YS[:active_count]:
            draw.rectangle((x*SCALE, y*SCALE, (x+19)*SCALE, (y+3)*SCALE), fill=INK)
    draw.text((225*SCALE, 312*SCALE), "08:28", font=font("Rajdhani-Bold", 93),
              fill=INK, anchor="mm")
    for value, x in zip(("76%", "5,136", "03"), (144, 225, 306)):
        draw.text((x*SCALE, 391*SCALE), value, font=font("Rajdhani-Bold", 22),
                  fill=INK, anchor="mm")
    flat = Image.new("RGB", image.size, "#080b0d")
    flat.paste(image, mask=image.getchannel("A"))
    return flat


def main():
    source = Image.open(ART / "portraits/contact-sheet.png").convert("RGB")
    half_w, half_h = source.width // 2, source.height // 2
    for index, (slug, _, accent) in enumerate(CREW):
        x, y = index % 2 * half_w, index // 2 * half_h
        plate = dial(index, source.crop((x, y, x + half_w, y + half_h)))
        face = preview(plate)
        save_png(plate.resize((450, 450), Image.Resampling.LANCZOS),
                 WATCH / f"drawable-nodpi/dial_{slug}.png")
        save_png(face.resize((680, 680), Image.Resampling.LANCZOS),
                 MOBILE / f"drawable-nodpi/preview_{slug}.png")
        save_png(face.resize((144, 144), Image.Resampling.LANCZOS),
                 WATCH / f"drawable-nodpi/option_{slug}.png")
        if index == 0:
            save_png(face.resize((512, 512), Image.Resampling.LANCZOS),
                     WATCH / "drawable-nodpi/preview.png")
            save_png(face.resize((192, 192), Image.Resampling.LANCZOS),
                     MOBILE / "drawable-nodpi/app_icon.png")
            save_png(face.resize((512, 512), Image.Resampling.LANCZOS).convert("RGBA"),
                     ROOT / "store/app-icon.png")

    ambient = Image.new("RGB", (680, 680), "black")
    render = ImageDraw.Draw(ambient)
    render.text((340, 337), "08:28", anchor="mm", fill="#9aa5a1",
                font=ImageFont.truetype(str(ART / "fonts/Barlow-Regular.ttf"), 112))
    render.text((340, 407), "DEC 03", anchor="mm", fill="#687470",
                font=ImageFont.truetype(str(ART / "fonts/Barlow-SemiBold.ttf"), 28))
    save_png(ambient, MOBILE / "drawable-nodpi/preview_ambient.png")
    save_png(Image.new("RGBA", (20, 4), "#e9efec"), WATCH / "drawable-nodpi/gauge_lit.png")


if __name__ == "__main__":
    main()
