"""Keep every page's <head> in step with index.html.

Two things drift across the 13 pages by hand:
  1. the Google Fonts <link> (the font stack lives in styles.css, so every
     page must request the same families and weights), and
  2. the cache-bust versions on styles.css and main.js, which have to be
     bumped together or browsers mix an old stylesheet with new markup.

index.html is the source of truth for both. This script copies its font link
and its two version numbers onto every other page.

Run from repo root after editing index.html:  python3 tools/sync_page_heads.py
Idempotent: pages that already match are reported as unchanged.
"""

import glob
import re
import sys

FONT_LINK = re.compile(r'<link href="https://fonts\.googleapis\.com/css2\?[^"]*" rel="stylesheet" />')
STYLES = re.compile(r"((?:\.\./)?assets/css/styles\.css)\?v=\d+")
SCRIPT = re.compile(r"((?:\.\./)?assets/js/main\.js)\?v=\d+")


def main() -> int:
    home = open("index.html", encoding="utf-8").read()
    font = FONT_LINK.search(home)
    styles_v = re.search(r"assets/css/styles\.css\?v=(\d+)", home)
    main_v = re.search(r"assets/js/main\.js\?v=(\d+)", home)
    if not (font and styles_v and main_v):
        print("index.html is missing the font link or a cache-bust version; nothing done")
        return 1
    print(f"source of truth: styles.css v{styles_v.group(1)}, main.js v{main_v.group(1)}")

    pages = sorted(glob.glob("projects/*.html") + glob.glob("posts/*.html"))
    changed = 0
    for page in pages:
        src = open(page, encoding="utf-8").read()
        out, n_font = FONT_LINK.subn(font.group(0), src)
        out, n_css = STYLES.subn(rf"\1?v={styles_v.group(1)}", out)
        out, n_js = SCRIPT.subn(rf"\1?v={main_v.group(1)}", out)
        if not (n_font and n_css and n_js):
            print(f"  LEFT ALONE (unexpected head): {page} font={n_font} css={n_css} js={n_js}")
            continue
        if out != src:
            open(page, "w", encoding="utf-8").write(out)
            changed += 1
            print(f"  synced      {page}")
        else:
            print(f"  unchanged   {page}")
    print(f"\n{changed} of {len(pages)} inner pages updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
