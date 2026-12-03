"""Build English promotional artwork from the captured Orbital Shift app."""

from math import cos, pi, sin
from pathlib import Path
import subprocess
import tempfile
import wave
from array import array

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
STORE = ROOT / "store"
GOLD = "#e8b770"
WHITE = "#f3ece2"
MUTED = "#adbab8"
CREW = ("aegis", "tidal", "cinder", "vesper")


def font(name, size):
    return ImageFont.truetype(str(ROOT / f"art/fonts/{name}.ttf"), size)


def write(draw, pos, value, size, fill=WHITE, name="Barlow-Regular", anchor="la"):
    draw.text(pos, value, font=font(name, size), fill=fill, anchor=anchor)


def eyebrow(draw, pos, label, size):
    x, y = pos
    font_face = font("Barlow-SemiBold", size)
    for char in label:
        draw.text((x, y), char, fill=GOLD, font=font_face)
        x += draw.textlength(char, font=font_face) + size * 0.17


def backdrop(width, height):
    sample = Image.new("RGB", (160, 90))
    pixels = sample.load()
    for y in range(90):
        for x in range(160):
            light = max(0, 1 - (((x / 160 - .76) / .9) ** 2 + ((y / 90 - .46) / 1.05) ** 2) ** .5)
            pixels[x, y] = (9 + int(22 * light), 13 + int(24 * light), 15 + int(25 * light))
    return sample.resize((width, height), Image.Resampling.BICUBIC)


def dial(slug, width):
    file = STORE / f"wear-os/{slug}.png"
    return Image.open(file).convert("RGB").resize((width, width), Image.Resampling.LANCZOS)


def round_image(image, radius):
    mask = Image.new("L", image.size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, image.width - 1, image.height - 1), radius, fill=255)
    return mask


def watch(canvas, center_x, center_y, diameter, slug):
    d = ImageDraw.Draw(canvas)
    scale = diameter / 360
    x = center_x - diameter // 2
    y = center_y - diameter // 2
    band = int(diameter * .27)
    d.rounded_rectangle((center_x-band, y-int(diameter*.26), center_x+band, y+int(diameter*1.26)),
                        radius=int(20*scale), fill="#191e20", outline="#303b3d", width=max(1, int(2*scale)))
    for iy in (y-int(diameter*.19), y+int(diameter*1.12), y+int(diameter*1.18)):
        d.line((center_x-band+16*scale, iy, center_x+band-16*scale, iy),
               fill="#323b3c", width=max(1, int(scale*2)))
    d.rounded_rectangle((x+diameter-int(13*scale), center_y-int(59*scale),
                         x+diameter+int(9*scale), center_y-int(12*scale)), int(6*scale), fill="#394749")
    d.ellipse((x-4*scale, y+4*scale, x+diameter+5*scale, y+diameter+12*scale), fill="#090b0c")
    d.ellipse((x, y, x+diameter, y+diameter), fill="#313b3d", outline="#607072", width=max(1, int(scale*2)))
    inset = int(7*scale)
    d.ellipse((x+inset, y+inset, x+diameter-inset, y+diameter-inset), fill="#0c1012")
    bevel = int(13*scale)
    face = dial(slug, diameter - 2*bevel)
    canvas.paste(face, (x+bevel, y+bevel), round_image(face, face.width // 2))


def phone(canvas, cx, top, width, screenshot):
    d = ImageDraw.Draw(canvas)
    captured = Image.open(screenshot).convert("RGB")
    captured = captured.resize((width, width*captured.height//captured.width), Image.Resampling.LANCZOS)
    x = cx - width // 2
    rim = max(4, width // 40)
    h = captured.height
    d.rounded_rectangle((x-rim+7, top-rim+10, x+width+rim+7, top+h+rim+10),
                        width//14, fill="#080a0b")
    d.rounded_rectangle((x-rim, top-rim, x+width+rim, top+h+rim), width//14,
                        fill="#101516", outline="#5e7072", width=max(1, rim//4))
    canvas.paste(captured, (x, top), round_image(captured, width//21))


def graphics():
    canvas = backdrop(1024, 500)
    d = ImageDraw.Draw(canvas)
    d.line((65, 105, 155, 105), fill=GOLD, width=3)
    eyebrow(d, (65, 127), "WEAR OS WATCH FACE", 16)
    write(d, (65, 163), "Orbital", 93, name="Rajdhani-Bold")
    write(d, (65, 240), "Shift", 93, name="Rajdhani-Bold")
    write(d, (69, 357), "Four pilots. One dial.", 23, MUTED)
    d.arc((538, 19, 1001, 482), 26, 318, fill="#4f5045", width=1)
    watch(canvas, 775, 249, 358, "aegis")
    canvas.save(STORE / "feature-graphic.png", optimize=True)

    concerns = [
        ("01-aegis.png", "Choose your pilot", "Four styles for your Wear OS watch."),
        ("03-display.png", "Read it at a glance", "Battery, daily steps and date on the dial."),
        ("04-always-on.png", "Keep the time visible", "A quiet, minimal always-on clock."),
    ]
    promo = STORE / "phone-promotional"
    promo.mkdir(parents=True, exist_ok=True)
    for i, (screen, title, detail) in enumerate(concerns, 1):
        canvas = backdrop(1080, 1920)
        d = ImageDraw.Draw(canvas)
        d.line((90, 96, 207, 96), fill=GOLD, width=4)
        eyebrow(d, (90, 129), "ORBITAL SHIFT", 23)
        write(d, (90, 177), title, 79, name="Rajdhani-Bold")
        write(d, (93, 279), detail, 30, MUTED)
        phone(canvas, 540, 385, 770, STORE / "phone" / screen)
        canvas.save(promo / f"{i:02d}-orbital-shift.png", optimize=True)


def title_card(label, title, description):
    canvas = backdrop(1920, 1080)
    d = ImageDraw.Draw(canvas)
    d.line((146, 293, 316, 293), fill=GOLD, width=4)
    eyebrow(d, (146, 333), label, 27)
    for i, line in enumerate(title.split("\n")):
        write(d, (140, 390 + 139*i), line, 153, name="Rajdhani-Bold")
    for i, line in enumerate(description.split("\n")):
        write(d, (150, 737 + 52*i), line, 40, MUTED)
    return canvas


def video_cards():
    title = title_card("WEAR OS WATCH FACE", "Orbital\nShift", "Four pilots. One dial.")
    watch(title, 1350, 540, 755, "aegis")
    roster = backdrop(1920, 1080)
    d = ImageDraw.Draw(roster)
    eyebrow(d, (148, 157), "CHARACTER SELECTION", 24)
    write(d, (143, 214), "Choose your pilot", 118, name="Rajdhani-Bold")
    for index, (slug, accent) in enumerate(zip(CREW, (GOLD, "#69dddb", "#ff7c59", "#c4a3f1"))):
        x = 153+index*426
        face = dial(slug, 344)
        roster.paste(face, (x, 453), round_image(face, 172))
        write(d, (x+172, 851), slug.capitalize(), 46, accent, "Rajdhani-Bold", "ma")
    glance = title_card("ACTIVE DISPLAY", "At a\nglance", "Time, battery, daily steps and date.")
    watch(glance, 1345, 540, 728, "tidal")
    ambient = title_card("ALWAYS-ON DISPLAY", "A quieter\nclock", "Time and date on a dim display.")
    watch(ambient, 1345, 540, 728, "ambient")
    end = title_card("ANDROID COMPANION", "Preview.\nThen wear.", "Orbital Shift for Wear OS 4+")
    phone(end, 1340, 77, 510, STORE / "phone/01-aegis.png")
    return title, roster, glance, ambient, end


def sound(path, duration, transitions):
    rate = 44100
    values = array("h")
    for index in range(round(rate*duration)):
        t = index / rate
        fade = min(1, t/.55, (duration-t)/1.4)
        bed = sum(sin(2*pi*f*t + .1*sin(t*omega)) for f, omega in
                  ((55, 1.3), (82.41, .83), (110, .52), (164.81, 1.0))) * .013
        cue = 0
        for start in transitions:
            delta = t-start
            if 0 <= delta < 1.5:
                envelope = min(1, delta * 28) * (1-delta/1.5) ** 3
                cue += envelope * (sin(2*pi*440*delta)*.07 + sin(2*pi*659.25*delta)*.025)
        values.append(round(32767 * fade * (bed + cue)))
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, rate, len(values), "NONE", "not compressed"))
        wav.writeframes(values.tobytes())


def encode_video():
    import imageio_ffmpeg

    cards = video_cards()
    durations = (3.5, 4, 3.5, 3.5, 4.5)
    fps = 30
    fade_frames = 14
    with tempfile.TemporaryDirectory(prefix="orbital-video-") as tmp:
        wav = Path(tmp) / "score.wav"
        sound(wav, sum(durations), [0, 3.5, 7.5, 11, 14.5])
        command = [
            imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "warning", "-f", "rawvideo",
            "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(fps), "-i", "pipe:0",
            "-i", str(wav), "-c:v", "libx264", "-preset", "fast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
            "-shortest", str(STORE / "orbital-shift-trailer.mp4"),
        ]
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            for index, (card, seconds) in enumerate(zip(cards, durations)):
                still = card.tobytes()
                for frame in range(round(seconds*fps)):
                    if index and frame < fade_frames:
                        linear = frame / fade_frames
                        eased = linear * linear * (3 - 2*linear)
                        pixels = Image.blend(cards[index-1], card, eased).tobytes()
                    else:
                        pixels = still
                    encoder.stdin.write(pixels)
            encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("Video encoder failed")


if __name__ == "__main__":
    graphics()
    encode_video()
