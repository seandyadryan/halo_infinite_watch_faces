"""Check the Play Store upload set for dimensions, counts and file sizes."""

from pathlib import Path
from PIL import Image

STORE = Path(__file__).resolve().parents[1] / "store"

GROUPS = {
    "phone": (2, 8, {(1080, 1920)}),
    "foldable": (3, 8, {(1440, 1440), (1600, 1200), (1200, 1920)}),
    "desktop": (4, 8, {(1920, 1080)}),
    "tablet-7": (4, 8, {(1280, 720)}),
    "tablet-10": (4, 8, {(1920, 1080)}),
    "wear-os": (2, 8, {(454, 454)}),
    "phone-promotional": (3, 8, {(1080, 1920)}),
}


def check_image(path, allowed, max_bytes):
    if path.stat().st_size > max_bytes:
        raise ValueError(f"{path.name} exceeds its file size limit.")
    with Image.open(path) as image:
        if image.format != "PNG" or image.size not in allowed:
            raise ValueError(f"{path.name} has unexpected format or dimensions: {image.format} {image.size}.")
        dimensions = image.size
        image.verify()
    with Image.open(path) as image:
        if ("A" in image.getbands() and image.getchannel("A").getextrema() != (255, 255)
                or "transparency" in image.info):
            raise ValueError(f"{path.name} contains transparency.")
        if not image.convert("RGB").getbbox():
            raise ValueError(f"{path.name} is blank.")
    return dimensions


def main():
    for name, (min_count, max_count, dimensions) in GROUPS.items():
        paths = sorted((STORE / name).glob("*.png"))
        if not min_count <= len(paths) <= max_count:
            raise ValueError(f"{name} has {len(paths)} screenshots, expected {min_count} to {max_count}.")
        present = {check_image(p, dimensions, 8_000_000) for p in paths}
        if present != dimensions:
            raise ValueError(f"{name} is missing one or more screen sizes.")
        print(f"{name}: {len(paths)} valid screenshots")
    check_image(STORE / "app-icon.png", {(512, 512)}, 1_024_000)
    check_image(STORE / "feature-graphic.png", {(1024, 500)}, 15_000_000)
    listing = (STORE / "listing-en-US.md").read_text(encoding="utf-8")
    short = listing.split("## Short description", 1)[1].split("## Full description", 1)[0].strip()
    full = listing.split("## Full description", 1)[1].strip()
    if not 0 < len(short) <= 80 or not 0 < len(full) <= 4000:
        raise ValueError(f"Invalid description lengths: short {len(short)}, full {len(full)}.")
    if not (STORE / "orbital-shift-trailer.mp4").is_file():
        raise ValueError("Trailer is missing.")
    print(f"English descriptions: {len(short)} and {len(full)} characters")


if __name__ == "__main__":
    main()
