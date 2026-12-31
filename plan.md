# Implementation Plan — Interactive Academic Book Website

**Source Requirements:** [requirement.md](file:///home/eliot/projects/academic-website/requirement.md) (v3.0 — Pure Static Website, No Ingestion Pipeline)  
**Source Bundle:** [Interactive_Book_Chapters_Bundle_v2.zip](file:///home/eliot/projects/academic-website/prep-d/Interactive_Book_Chapters_Bundle_v2.zip)  

---

## 1. Overview

Simple, clean, **zero-ingestion** static website delivered in **4 focused phases (Phase 0–3)**:

```mermaid
flowchart LR
    P0["Phase 0\nUnpack Chapters into site/"] --> P1["Phase 1\nResponsive Portal Homepage"]
    P1 --> P2["Phase 2\nVerify Links, Images & Mobile UX"]
    P2 --> P3["Phase 3\nGitHub Pages Deploy & Docs"]
```

---

## 2. Phase Breakdown

| Phase | Goal | Deliverables | Exit Gate |
|---|---|---|---|
| **0** | Place ready chapters in `site/` | `site/chapters/...`, `site/.nojekyll`, initial `site/manifest.json` | Both chapters present with `images/` intact; `prep-d/` untouched |
| **1** | Build responsive portal homepage | `site/index.html` (+ subtle back-to-portal link in chapters) | Clean UI with filters, search, and 3-way theme toggle |
| **2** | Verify quality & responsiveness | `scripts/check_site.py`, Playwright responsive check | Zero broken links/images (case-exact), zero console errors, zero overflow |
| **3** | GitHub Pages deployment & docs | `.github/workflows/deploy-pages.yml`, `README.md` | Ready to push and serve live on `*.github.io` |

---

## 3. Detailed Phases

### Phase 0 — Place Ready Chapters in `site/`
- **Tasks:**
  1. Create `site/chapters/` and extract both chapters from [Interactive_Book_Chapters_Bundle_v2.zip](file:///home/eliot/projects/academic-website/prep-d/Interactive_Book_Chapters_Bundle_v2.zip) into clean URL-safe paths (keep `prep-d/` untouched):
     - `site/chapters/class-7/history/ch-06-india-after-the-mughals/index.html` (from `Class_7_History_Ch6_India_After_the_Mughals.html`, 322 KB, 17 embedded `data:image` refs) + `images/` (all 6 JPEGs from `Class_7_History_images/`)
     - `site/chapters/class-9/science/ch-10-sound-waves/index.html` (from `Class_9_Science_Ch10_Sound_Waves.html`, 237 KB)
  2. Add empty `site/.nojekyll` so GitHub Pages serves static files directly without Jekyll processing.
  3. Create `site/manifest.json` describing both chapters (`id`, `title`, `board`, `class`, `subject`, `chapter_number`, `path`, `read_time_min`, `summary`, `features`, `tags`, `accent`).
- **Exit Criteria:** Both chapter folders sit cleanly in `site/chapters/...` with valid `site/manifest.json`.

---

### Phase 1 — Build Responsive Portal Homepage (`site/index.html`)
- **Tasks:**
  1. Build a single, clean, responsive `site/index.html` matching the calm book aesthetic of the chapters:
     - Default **Read / Book** warm ivory paper theme (`#fbf7ef`), plus **Regular** (`#ffffff`) and **Dark** (`#13151a`) switcher (`localStorage` in `try/catch`).
     - `Lora` + `Nunito` typography with system fallbacks.
     - Filters by **Class**, **Board**, and **Subject**, plus instant client-side search.
     - Chapter cards displaying title, class/board badge, chapter number, read time, feature chips, and local **Last Read / Bookmark** state.
     - Friendly empty state with one-click reset.
     - Relative URLs throughout so both `<user>.github.io/` and `<user>.github.io/<repo>/` work identically.
  2. Add an unobtrusive, print-hidden **← All Chapters** back-link (`../../../../index.html`) to both chapter pages (preserving their original theme, layout, and JS behavior).
- **Exit Criteria:** Opening `site/index.html` lets students browse, filter, search, toggle themes, open both chapters, and navigate back smoothly.

---

### Phase 2 — Verify Quality, Links & Responsiveness
- **Tasks:**
  1. Add lightweight `scripts/check_site.py` (standard library Python, zero API keys):
     - Checks `site/manifest.json` parses cleanly and every chapter `path` exists.
     - Checks every relative `href` / `src` (`images/*.jpg`, back-links, internal `#anchor` targets) exists with **exact case matching** for GitHub Pages (Linux).
     - Checks basic HTML hygiene (`<meta name="viewport">`, `<title>`, no accidental `/home/...` paths, no `alert()`/`confirm()`/`prompt()`).
     - Reports file/folder sizes.
  2. Run a Playwright visual check (or local HTTP server + headless Chromium) at `375×812`, `768×1024`, and `1440×900` across `read`, `regular`, and `dark` themes to verify:
     - Zero console errors / failed network requests (all 6 History images load).
     - Zero horizontal overflow (`scrollWidth <= clientWidth`).
     - Readable contrast and clean header/card spacing.
- **Exit Criteria:** `scripts/check_site.py` passes with zero errors, and both homepage and chapter pages render cleanly on mobile and desktop.

---

### Phase 3 — GitHub Pages Deployment & Docs
- **Tasks:**
  1. Create `.github/workflows/deploy-pages.yml`:
     - Runs on `push` to `main` (and manual `workflow_dispatch`).
     - Runs `python3 scripts/check_site.py`.
     - Uploads `site/` via `actions/upload-pages-artifact` and deploys via `actions/deploy-pages`.
  2. Write a short `README.md` covering:
     - Project structure.
     - One-time GitHub Pages setup (Settings → Pages → Source: GitHub Actions).
     - 3-step manual guide to add a new chapter (copy folder into `site/chapters/...`, add entry to `site/manifest.json`, push).
- **Exit Criteria:** Ready to push to GitHub and go live on `*.github.io` with zero external services or secrets.

---

## 4. Suggested First Step

Start right away with **Phase 0 + Phase 1 + Phase 2 + Phase 3** — it's a compact, clean static build that can be finished and verified in one pass.
