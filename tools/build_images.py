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


# Catégorie de chaque photo : début du nom de fichier original.
CATEGORIES = {
    "paysage": "CIMG4496 CIMG4708 CIMG4720-2 CIMG4724 CIMG4769 CIMG4771 DSC00094 DSC00390 P1070823 P1070837 P1080593 P1080594 P1080620 P1090640 P1100257 P1110751 P1110922 P1110923 P1120587 P1120742 P1120754 P1120765 P1120767 P1120776 P1120799 P1120843 P1120852 P1120853 P1120857 psDSC00124-Avec accentuation-Bruitps",
    "architecture": "CIMG4583 CIMG4772 DSC00631 DSC00760 DSC01732 P1090128-2 P1090294 P1090295 P1090299 P1090679-2 P1090695 P1100309 P1100760 P1100761 P1120207 P1120252 P1120306 P1120307 Sans",
    "rue": "DSC00211 DSC00227 DSC00677 DSC01727 DSC01788 P1090147 P1100156 P1110430 P1120290 P1120296 P1130019",
    "portrait": "CIMG4760 P1090160 P1100722 P1100726 P1100753 P1100785 P1120262 P1120298",
    "sport": "DSC00999 DSC01233 DSC01243 DSC01283 DSC01319 DSC01350 DSC01381 DSC01659 P1080688-2 P1080688-3 P1080689 P1090393",
}


def category(stem: str) -> str:
    # La clé la plus longue l'emporte (P1080688-2 avant P1080688).
    matches = [
        (len(key), cat)
        for cat, keys in CATEGORIES.items()
        for key in keys.split()
        if stem == key or stem.startswith((key + "-", key + " ", key + "_"))
    ]
    if not matches:
        print(f"ATTENTION : pas de catégorie pour {stem}")
        return ""
    return max(matches)[1]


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
        entries.append((name, w, h, cam, category(path.stem)))
        print(f"{path.name} -> {name} ({w}x{h})")

    lines = [
        "// Fichier généré par tools/build_images.py — ne pas modifier à la main.",
        "const PHOTOS = [",
    ]
    for name, w, h, cam, cat in entries:
        lines.append(f'  {{ file: "{name}", w: {w}, h: {h}, camera: "{cam}", category: "{cat}" }},')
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
