"""Generate cinematic, reusable 16:9 environment plates for planned Lotus scenes.

Requires FAL_KEY. Characters remain in the original renderer so their animation,
voice timing, and lip-sync are not baked into static images.
"""
from __future__ import annotations
import json
import os
import struct
import sys
import time
from pathlib import Path
from urllib.request import Request, urlopen

MODEL = os.getenv("FAL_IMAGE_MODEL", "fal-ai/nano-banana-2")
ROOT = Path(__file__).resolve().parent
ART = ROOT / "artwork"
BACKGROUNDS = {
    "forest_waterfall": "a lush tropical rainforest clearing with a magnificent waterfall and clear stream",
    "waterfall_rocks": "a detailed tropical waterfall pool with mossy rocks, wet stones and dense rainforest",
    "forest_mud_pit": "a tropical forest rescue clearing beside a muddy pool, roots and lush foliage",
    "forest_sunset": "a magical tropical forest lake at golden hour, fireflies and warm sunset light",
    "village": "a charming Sri Lankan village lane with tropical gardens and distant green hills",
    "city": "a colorful modern Sri Lankan town street with tropical trees and warm daylight",
    "park": "a beautiful tropical public garden with flowers, winding paths and mature trees",
    "coast": "a lush tropical beach with turquoise sea, palms and distant headlands",
    "castle": "a whimsical fairytale castle courtyard surrounded by richly detailed gardens",
    "moon": "a magical moonlit fantasy landscape with a luminous lake and distant hills",
}

def download_png(url: str, path: Path) -> None:
    req = Request(url, headers={"User-Agent": "Automatic-Cartoon-Engine/1.0"})
    with urlopen(req, timeout=120) as response:
        data = response.read()
    if len(data) < 24 or data[:16] != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
        raise ValueError("fal returned a non-PNG image")
    width, height = struct.unpack(">II", data[16:24])
    if width < 1280 or height < 720 or abs(width / height - 16 / 9) >= .015:
        raise ValueError(f"Expected 16:9 PNG >=1280x720; got {width}x{height}")
    path.write_bytes(data)

def main(queue: Path) -> int:
    if not os.getenv("FAL_KEY"):
        print("AI artwork skipped: configure the FAL_KEY GitHub Actions secret to enable it.", flush=True)
        return 0
    try:
        import fal_client
    except ImportError:
        raise RuntimeError("Install fal-client before running AI artwork generation")
    ART.mkdir(parents=True, exist_ok=True)
    files = sorted(queue.glob("story-*.json"))
    for story_file in files:
        story = json.loads(story_file.read_text(encoding="utf-8"))
        changed = False
        for index, scene in enumerate(story.get("scenes", []), 1):
            bg = scene.get("background", "lotus_lake")
            if bg == "lotus_lake" or scene.get("artwork"):
                continue  # Keep the original Lotus Lake artwork untouched.
            if bg not in BACKGROUNDS:
                print(f"Skipping unsupported AI background: {bg}", flush=True)
                continue
            filename = f"ai_{story_file.stem}_{index:02d}.png"
            target = ART / filename
            if not target.exists():
                visual = " ".join(str(scene.get(k, "")) for k in ("heading", "visual")).strip()
                prompt = (
                    "Create a breathtaking premium feature-film 3D animated family-cartoon environment "
                    "background plate, not a photograph. Rich handcrafted detail, soft physically based "
                    "materials, lush foliage, layered depth, beautiful cinematic golden-hour lighting, "
                    "natural shadows, atmospheric perspective, vibrant but tasteful colors, polished "
                    "storybook animation art direction. Scene environment: " + BACKGROUNDS[bg] + ". "
                    "Scene context: " + visual[:700] + ". "
                    "Wide 16:9 establishing composition with a clear foreground, middle ground and "
                    "detailed distant background. Keep the central action area visually readable. "
                    "ENVIRONMENT ONLY: absolutely no animals, no people, no characters, no silhouettes, "
                    "no text, no letters, no logos, no watermark. The animation engine will composite "
                    "the original moving characters over this background."
                )
                print(f"Generating environment {story_file.name} scene {index} with {MODEL}", flush=True)
                result = fal_client.subscribe(
                    MODEL,
                    arguments={
                        "prompt": prompt,
                        "aspect_ratio": "16:9",
                        "resolution": "1K",
                        "output_format": "png",
                        "num_images": 1,
                    },
                )
                images = result.get("images") or []
                if not images or not images[0].get("url"):
                    raise RuntimeError(f"No image returned for {story_file.name} scene {index}")
                download_png(images[0]["url"], target)
                print(f"Saved {target} ({target.stat().st_size} bytes)", flush=True)
            scene["artwork"] = filename
            changed = True
        if changed:
            story_file.write_text(json.dumps(story, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python3 lotus/ai_artwork.py plans")
    raise SystemExit(main(Path(sys.argv[1])))
