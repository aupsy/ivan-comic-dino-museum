#!/usr/bin/env python3
"""
Build the web comic from a folder of page images.

Usage:
    python tools/build_comic.py path/to/source_images

The source folder holds one image per page, named like the Google Drive export:
    ivan_comic_01.jpeg   -> front cover
    ivan_comic_02.png    -> Page 1
    ...
    ivan_comic_45.png    -> last story page
    ivan_comic_46.jpeg   -> back cover

Any of .png / .jpg / .jpeg works. If two files share a number (for example
ivan_comic_26.png and ivan_comic_26.jpeg), the most recently modified one wins.

What it writes (into docs/, which GitHub Pages serves):
    docs/pages/pNN.jpg    1200x1600 JPEGs for reading
    docs/thumbs/tNN.jpg   small thumbnails for the page strip
    docs/index.html       the reader, with its page list updated

Options:
    --back-cover/--no-back-cover   treat the highest number as the back cover (default: yes)
    --title "..."                  page title shown in the browser tab
"""
import argparse
import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow is required: pip install -r requirements.txt")

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
PAGE_SIZE = (1200, 1600)   # 3:4 comic page
THUMB_SIZE = (90, 120)
NAME = re.compile(r"(\d+)\.(png|jpe?g)$", re.I)


def collect(src: Path) -> dict:
    """Map page number -> newest source file for that number."""
    found = {}
    for f in src.iterdir():
        m = NAME.search(f.name)
        if not m or not f.is_file():
            continue
        n = int(m.group(1))
        if n not in found or f.stat().st_mtime > found[n].stat().st_mtime:
            found[n] = f
    return dict(sorted(found.items()))


def render(src: Path, n: int) -> None:
    im = Image.open(src).convert("RGB")
    if abs(im.width / im.height - 0.75) < 0.03:
        im = im.resize(PAGE_SIZE, Image.LANCZOS)
    else:
        im.thumbnail(PAGE_SIZE, Image.LANCZOS)
    im.save(DOCS / "pages" / f"p{n:02d}.jpg", "JPEG", quality=82, optimize=True, progressive=True)
    t = im.copy()
    t.thumbnail(THUMB_SIZE)
    t.save(DOCS / "thumbs" / f"t{n:02d}.jpg", "JPEG", quality=75)


def write_manifest(manifest: dict, title: str) -> None:
    html_path = DOCS / "index.html"
    html = html_path.read_text(encoding="utf-8")
    block = re.compile(r'(<script id="comic-manifest" type="application/json">\n)(.*?)(\n</script>)', re.S)
    if not block.search(html):
        sys.exit("Could not find the comic-manifest block in docs/index.html")
    html = block.sub(lambda m: m.group(1) + json.dumps(manifest) + m.group(3), html, count=1)
    safe_title = title.replace("&", "&amp;").replace("<", "&lt;")
    html = re.sub(r"<title>.*?</title>", f"<title>{safe_title}</title>", html, count=1, flags=re.S)
    html_path.write_text(html, encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", type=Path, help="folder with ivan_comic_NN images")
    ap.add_argument("--title", default="Rish & Ivan: Locked in the Dino Museum")
    ap.add_argument("--back-cover", dest="back", action=argparse.BooleanOptionalAction, default=True)
    args = ap.parse_args()

    files = collect(args.src)
    if len(files) < 2:
        sys.exit(f"Found {len(files)} page image(s) in {args.src}; need at least a cover and one page.")

    nums = list(files)
    missing = [n for n in range(nums[0], nums[-1] + 1) if n not in files]
    if missing:
        print("Warning: no image for page number(s):", ", ".join(f"{n:02d}" for n in missing))

    (DOCS / "pages").mkdir(parents=True, exist_ok=True)
    (DOCS / "thumbs").mkdir(parents=True, exist_ok=True)
    for old in list((DOCS / "pages").glob("p*.jpg")) + list((DOCS / "thumbs").glob("t*.jpg")):
        old.unlink()

    for n, f in files.items():
        render(f, n)
        print(f"  {f.name:28s} -> pages/p{n:02d}.jpg")

    cover, rest = nums[0], nums[1:]
    back = rest.pop() if args.back and len(rest) > 1 else None
    manifest = {"title": args.title, "cover": f"{cover:02d}",
                "pages": [f"{n:02d}" for n in rest], "back": f"{back:02d}" if back else None}
    write_manifest(manifest, args.title)
    print(f"Done: cover + {len(rest)} pages" + (" + back cover" if back else "") + ". Open docs/index.html to check.")


if __name__ == "__main__":
    main()
