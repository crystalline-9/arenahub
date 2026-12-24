from pathlib import Path
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent

SOURCE_DIR = ROOT_DIR / "assets" / "originals"
OUTPUT_DIR = ROOT_DIR / "backend" / "static" / "images"

MAX_SIZE = (1200, 1200)
HERO_MAX_SIZE = (1920, 1920)
QUALITY = 85

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

for image_path in SOURCE_DIR.glob("*.png"):
    output_path = OUTPUT_DIR / f"{image_path.stem}.webp"

    with Image.open(image_path) as image:
        image = image.convert("RGB")

        max_size = (
            HERO_MAX_SIZE
            if image_path.stem.startswith("hero-")
            else MAX_SIZE
        )

        image.thumbnail(max_size, Image.Resampling.LANCZOS)

        image.save(
            output_path,
            format="WEBP",
            quality=QUALITY,
            method=6,
        )

    original_size = image_path.stat().st_size
    optimized_size = output_path.stat().st_size
    reduction = (1 - optimized_size / original_size) * 100

    print(f"Converted: {image_path.name}")
    print(f"Original: {original_size / 1024:.1f} KB")
    print(f"Optimized: {optimized_size / 1024:.1f} KB")
    print(f"Size reduction: {reduction:.1f}%")
    print("-" * 40)

print("Image optimization complete.")
