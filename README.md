# Rish & Ivan: Locked in the Dino Museum

A page-turning web comic. On a computer the pages sit side by side like a real book and flip in 3D; on a phone it shows one page at a time. Click a page, tap the starburst buttons, swipe, or use the ← → keys. Every page turn pops a comic sound effect.

**Read it:** https://aupsy.github.io/ivan-comic-dino-museum/

## What's in here

```
docs/                 the website (GitHub Pages serves this folder)
  index.html          the reader: layout, page-flip, sound effects, page list
  pages/pNN.jpg       comic pages (01 = front cover, last = back cover)
  thumbs/tNN.jpg      small previews for the page strip
  .nojekyll           tells GitHub Pages to serve files as-is
tools/build_comic.py  rebuilds docs/ from a folder of page images
requirements.txt      Python dependency (Pillow)
```

There's no framework or build step for the site itself: `docs/index.html` is plain HTML, CSS and JavaScript.

## Updating the pages

1. Download the page images (for example the Google Drive folder) into a folder such as `source/`. Name them `ivan_comic_01.jpeg`, `ivan_comic_02.png`, … `ivan_comic_46.jpeg`. If two files have the same number, the newest one is used.
2. Rebuild:

   ```bash
   pip install -r requirements.txt
   python tools/build_comic.py source/
   ```

   The lowest number becomes the front cover, the highest becomes the back cover, and everything in between becomes Page 1, Page 2, …. Use `--no-back-cover` if the last image is a story page.
3. Open `docs/index.html` in a browser to check, then commit and push. GitHub Pages updates in a minute or two.

`source/` is git-ignored, so the full-size originals stay on your computer.

## Turning on GitHub Pages (one time)

In the repo on GitHub: **Settings → Pages → Build and deployment → Source: Deploy from a branch**, then pick **main** and **/docs**, and save. The site appears at `https://aupsy.github.io/ivan-comic-dino-museum/`.
