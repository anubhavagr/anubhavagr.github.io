"""One-shot repair: add the missing hamburger button to every subpage nav.

All 12 subpages (projects/*, posts/*) share a byte-identical .nav__cta
block that contains only the Résumé link. Below 760px the CSS hides that
link and slides .nav__links off-screen, and with no burger button there is
no way to open the menu. This inserts the homepage's exact button markup so
every page shares one identical nav.

Run from repo root:  python3 tools/add_missing_burger.py
Idempotent: pages that already have the button are skipped.
"""

import glob
import sys

BUTTON = """        <button id="burger" class="nav__burger" aria-label="Toggle menu" aria-expanded="false">
          <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/></svg>
        </button>
"""

# The exact line that ends the Résumé link inside .nav__cta on every subpage.
ANCHOR = 'download>Résumé</a>\n'


def fix(path: str) -> str:
    src = open(path, encoding="utf-8").read()
    if 'id="burger"' in src:
        return "skipped (already has button)"
    start = src.index('<div class="nav__cta">')
    end = src.index("</div>", start)
    block = src[start:end]
    if "nav__burger" in block or block.count("<a ") != 1 or ANCHOR not in block:
        return "LEFT ALONE (block differs from the known shape)"
    new_block = block.replace(ANCHOR, ANCHOR + BUTTON)
    open(path, "w", encoding="utf-8").write(src[:start] + new_block + src[end:])
    return "fixed"


def main() -> int:
    pages = sorted(glob.glob("projects/*.html") + glob.glob("posts/*.html"))
    changed = 0
    for page in pages:
        result = fix(page)
        changed += result == "fixed"
        print(f"  {result:14s} {page}")
    print(f"\n{changed} of {len(pages)} subpages fixed")
    return 0 if all('id="burger"' in open(p, encoding="utf-8").read() for p in pages) else 1


if __name__ == "__main__":
    sys.exit(main())
