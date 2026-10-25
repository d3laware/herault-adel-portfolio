"""Génère les versions web des photos et la liste js/photos.js.

Usage (depuis le dossier du projet) :
    python tools/build_images.py

Lit les originaux dans photos/, écrit :
    images/hero/   -> 3200 px max, haute qualité, pour la page d'accueil
    images/large/  -> 2400 px max, pour le visualiseur et la photo d'accueil
    images/thumbs/ -> 900 px max, pour la grille
    js/photos.js   -> liste des photos avec leurs dimensions

Nécessite Pillow : pip install pillow
"""
import re
from pathlib import Path

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "photos"
LARGE = ROOT / "images" / "large"
THUMBS = ROOT / "images" / "thumbs"
HERO_DIR = ROOT / "images" / "hero"
SIZES = [(LARGE, 2400, 82), (THUMBS, 900, 80)]

# Photos de la page d'accueil, affichées côte à côte (nom du fichier original sans extension, genre).
HERO = [
    ("P1080688-3", "Sport"),
    ("P1100753", "Portrait"),
    ("P1090294", "Architecture"),
    ("P1120776-Avec accentuation-Bruit", "Paysage"),
]
EXTS = {".jpg", ".jpeg", ".png"}


CAMERAS = {
    "EX-S10": "Casio EX-S10",
    "DMC-FZ45": "Lumix FZ45",
    "ILCE-7M3": "Sony A7 III",
}
# Photos sans EXIF (métadonnées retirées à l'export) : appareil déduit du nom de fichier.
FALLBACK = [("DSC", "Sony A7 III")]


def camera(path: Path, im: Image.Image) -> str:
    model = im.getexif().get(272)
    if model and model.strip() in CAMERAS:
        return CAMERAS[model.strip()]
    for marker, name in FALLBACK:
        if marker in path.stem:
            return name
    return ""


def slug(stem: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "-", stem).strip("-")


def main() -> None:
    for folder in [HERO_DIR] + [f for f, _, _ in SIZES]:
        folder.mkdir(parents=True, exist_ok=True)

    entries = []
    hero_entries = []
    for path in sorted(SRC.iterdir()):
        if path.suffix.lower() not in EXTS:
            continue
        name = slug(path.stem) + ".jpg"
        with Image.open(path) as im:
            cam = camera(path, im)
            im = ImageOps.exif_transpose(im).convert("RGB")
            for folder, edge, quality in SIZES:
                out = im.copy()
                out.thumbnail((edge, edge), Image.LANCZOS)
                out.save(folder / name, "JPEG", quality=quality, optimize=True, progressive=True)
                if folder is THUMBS:
                    w, h = out.size
        for stem, label in HERO:
            if path.stem == stem:
                with Image.open(path) as im:
                    big = ImageOps.exif_transpose(im).convert("RGB")
                    big.thumbnail((3200, 3200), Image.LANCZOS)
                    big.save(HERO_DIR / name, "JPEG", quality=90, optimize=True, progressive=True)
                hero_entries.append((name, w, h))
        entries.append((name, w, h, cam))
        print(f"{path.name} -> {name} ({w}x{h})")

    lines = [
        "// Fichier généré par tools/build_images.py — ne pas modifier à la main.",
        "const PHOTOS = [",
    ]
    for name, w, h, cam in entries:
        lines.append(f'  {{ file: "{name}", w: {w}, h: {h}, camera: "{cam}" }},')
    lines.append("];")
    lines.append("")
    lines.append("// Photos de la page d'accueil (images/hero/).")
    lines.append("const HERO = [")
    for name, w, h in hero_entries:
        lines.append(f'  {{ file: "{name}", w: {w}, h: {h} }},')
    lines.append("];")
    (ROOT / "js" / "photos.js").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
