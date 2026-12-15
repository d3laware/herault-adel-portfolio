"""Génère les versions web (sans son) des vidéos et la liste js/videos.js.

Les vidéos de KEEP_AUDIO gardent leur son ; les autres sont publiées sans piste audio.

Usage (depuis le dossier du projet) :
    python tools/build_videos.py

Lit les originaux dans videos/, écrit :
    images/videos/  -> MP4 H.264 sans piste audio ni métadonnées, plus une vignette
    js/videos.js    -> liste des vidéos

Nécessite : pip install imageio-ffmpeg
"""
import subprocess
from pathlib import Path

import imageio_ffmpeg

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "videos"
OUT = ROOT / "images" / "videos"
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
# Vidéos dont on garde le son (toutes les autres sont publiées sans piste audio).
KEEP_AUDIO = {"12122026uscreteil", "13122026vestiaireuscreteil"}
# Conversion HDR (HLG) -> couleurs standard.
HDR = (
    "zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
    "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,"
)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    names = []
    for path in sorted(SRC.glob("*.mp4")):
        info = subprocess.run([FFMPEG, "-hide_banner", "-i", str(path)],
                              capture_output=True, text=True, errors="replace").stderr
        filters = (HDR if "arib-std-b67" in info else "") + "scale='min(1280,iw)':-2,format=yuv420p"
        video = OUT / (path.stem + ".mp4")
        if video.exists() and video.stat().st_mtime > path.stat().st_mtime:
            names.append(path.stem)  # déjà converti
            continue
        audio = ["-c:a", "aac", "-b:a", "128k"] if path.stem in KEEP_AUDIO else ["-an"]
        subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(path), "-map", "0:v:0",
                        *(["-map", "0:a:0"] if path.stem in KEEP_AUDIO else []),
                        *audio, "-map_metadata", "-1", "-vf", filters,
                        "-c:v", "libx264", "-crf", "23", "-preset", "slow",
                        "-movflags", "+faststart", str(video)], check=True)
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", "2", "-i", str(video),
                        "-frames:v", "1", "-q:v", "3", str(video.with_suffix(".jpg"))], check=True)
        names.append(path.stem)
        print(f"{path.name} -> {video.stat().st_size / 1e6:.1f} Mo")

    lines = ["// Fichier généré par tools/build_videos.py — ne pas modifier à la main.", "const VIDEOS = ["]
    lines += [f'  "{n}",' for n in names]
    lines.append("];")
    lines.append("")
    lines.append("// Vidéos publiées avec leur son.")
    lines.append("const VIDEOS_WITH_SOUND = [" + ", ".join(f'"{n}"' for n in names if n in KEEP_AUDIO) + "];")
    (ROOT / "js" / "videos.js").write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
