# anubhavagr.github.io

Personal portfolio of **Anubhav Agrawal** — AI Engineer.
Live at **[anubhavagr.github.io](https://anubhavagr.github.io/)**.

## Stack

Zero build step. Plain HTML + CSS + vanilla JS, served statically by GitHub Pages.

```
index.html                      # landing: one reading column (hero, work, experience, writing, open source, skills, contact)
projects/
  adaptive-rag.html             # case study — stateful LangGraph RAG agent
  xray-superres.html            # case study — real-time blind X-ray super-resolution
  voice-pipeline.html           # case study — on-device Hindi voice pipeline (STT → TTS), 2,217 → 291 ms
posts/                          # 9 engineering posts (inference series, ipic series, ML theory)
assets/
  css/styles.css                # design system v4 (tokens, nav, homepage, article template)
  js/main.js                    # interactions (nav, mobile menu, scrollspy, résumé manifest)
  js/data.js                    # no longer loaded: index.html is the single source of homepage content
  img/favicon.svg, og.svg, og.png
  anubhav-agrawal-resume.pdf    # latest résumé (kept in sync by the resume repo CI — see below)
  resume.manifest.json          # { updated, sha } for "last updated" + cache-bust
robots.txt, sitemap.xml         # crawler surface
tools/
  make_voice_pipeline_figures.py  # regenerates the three voice-pipeline figures (run from repo root)
  sync_page_heads.py              # copies index.html's font link and cache-bust versions to the 12 inner pages
```

Every number on `voice-pipeline.html` is copied from a file committed in
[anubhavagr/voice-ai-optimization](https://github.com/anubhavagr/voice-ai-optimization)
(`results/*.json`, `docs/journey.md`); the figure script names its source
beside each constant. Re-verify against the repo before changing any.

The homepage is plain static HTML and `index.html` is the single source of
its content. When a change to `styles.css` or `main.js` needs a new cache-bust
version, bump it in `index.html`, then run `python3 tools/sync_page_heads.py`
to copy the new versions (and the font link) to every inner page.

## Résumé auto-deploy

The résumé PDF is **not** edited here. Source of truth is the private
[`resume`](https://github.com/anubhavagr/resume) repo (`main.tex`).

A GitHub Actions workflow in that repo compiles `main.tex` to PDF and pushes
`assets/anubhav-agrawal-resume.pdf` (+ a small `resume.manifest.json`) into this
repo. The site fetches the manifest at runtime to display "last updated" and to
cache-bust the download link.

## Run locally

Just open `index.html` — or:

```bash
python3 -m http.server 8000
# visit http://localhost:8000
```
