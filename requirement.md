# Requirements Document — Interactive Academic Book Website

**Project:** Academic Website (`*.github.io` static learning portal)  
**Source Brief:** [scratch.txt](file:///home/eliot/projects/academic-website/prep-d/scratch.txt)  
**Target Audience:** Indian school students (Class 6–10 — NCERT, CBSE, and state/private school curricula)  
**Document Status:** Draft v3.0 (Pure Static Website — No Ingestion Pipeline)

---

## 1. Purpose & Scope

Build a **reader-friendly, responsive static HTML website** hosted on **GitHub Pages (`*.github.io`)** that showcases interactive school textbook chapters (already prepared using `skill1` / `skill2`).

Chapters are added directly as ready static folders under `site/chapters/` and listed in `site/manifest.json`. There is **no ingestion pipeline, no `inbox/` watcher, no OCR/LLM extraction, and no backend server**.

### 1.1 Reference Artifacts in This Repository

| Artifact | Role |
|---|---|
| [scratch.txt](file:///home/eliot/projects/academic-website/prep-d/scratch.txt) | Original project notes (note: references `History Book ... .htmlb`, which corresponds to the `.html` file below) |
| [skill1](file:///home/eliot/projects/academic-website/prep-d/skill1) | `student-interactive-book-html` — Design & UX guideline for Science, Maths, English & general chapters |
| [skill2](file:///home/eliot/projects/academic-website/prep-d/skill2) | `student-history-book-html` — Design & UX guideline for History / Social Science chapters |
| [Interactive_Book_Chapters_Bundle_v2.zip](file:///home/eliot/projects/academic-website/prep-d/Interactive_Book_Chapters_Bundle_v2.zip) | Active chapter bundle (~345 KB) containing self-contained `Class_7_History_Ch6_India_After_the_Mughals.html` (322 KB, 17 embedded `data:image` refs), `Class_9_Science_Ch10_Sound_Waves.html` (237 KB), and `Class_7_History_images/` (all 6 original cropped textbook JPEGs) |
| [NCERT Explore — Class 9 Science · Ch. 10_ Sound Waves.html](file:///home/eliot/projects/academic-website/prep-d/NCERT%20Explore%20%E2%80%94%20Class%209%20Science%20%C2%B7%20Ch.%2010_%20Sound%20Waves.html) | Standalone reference HTML for `skill1` (~235 KB) |
| [History Book — Class 7 · Ch. 6_ India After the Mughals.html](file:///home/eliot/projects/academic-website/prep-d/History%20Book%20%E2%80%94%20Class%207%20%C2%B7%20Ch.%206_%20India%20After%20the%20Mughals.html) | Standalone reference HTML for `skill2` (~319 KB) |

---

## 2. Goals & Non-Goals

### 2.1 Goals
1. **Reader-Friendly & Calm Aesthetic:** Warm book-paper reading experience matching both existing chapter HTML files.
2. **Fully Responsive:** Works comfortably on mobile (`375px`), tablet (`768px`), laptop (`1280px`), and desktop (`1440px`) with zero horizontal overflow.
3. **Simple Static Structure:** Pure HTML/CSS/JS hosted directly on GitHub Pages (`*.github.io`), with relative links that work on both user sites and project subpaths.
4. **Easy Chapter Organization:** Group chapters clearly by **Class**, **Board**, and **Subject** via `site/manifest.json` and a filterable/searchable homepage.
5. **Self-Contained Chapter Hosting:** Use the ready self-contained HTML files from `Interactive_Book_Chapters_Bundle_v2.zip` (all images embedded as `data:image` URIs, zero broken relative paths) while keeping the original `images/` JPEGs alongside for easy reference/editing.
6. **Basic Pre-Deploy Validation:** Verify links, relative `images/*` case-matching, JS sanity, and mobile responsiveness before deploying to GitHub Pages.

### 2.2 Non-Goals
- No ingestion pipeline, `inbox/` folder, file watcher, zip auto-unpacker, or automated HTML rewriting.
- No PDF/screenshot OCR or Vision LLM conversion.
- No backend server, user accounts, database, or API keys.

---

## 3. Site Structure

```text
academic-website/
├── requirement.md                  # This requirements document
├── plan.md                         # Phased implementation plan
├── README.md                       # Simple guide to add a chapter & deploy
├── prep-d/                         # Original reference files (kept untouched)
│   ├── skill1
│   ├── skill2
│   ├── Interactive_Book_Chapters_Bundle_v2.zip
│   ├── History Book — Class 7 · Ch. 6_ India After the Mughals.html
│   └── NCERT Explore — Class 9 Science · Ch. 10_ Sound Waves.html
├── site/                           # Published GitHub Pages root
│   ├── index.html                  # Responsive portal homepage
│   ├── manifest.json               # Chapter catalog (drives homepage cards/filters)
│   └── chapters/
│       ├── class-7/
│       │   └── history/
│       │       └── ch-06-india-after-the-mughals/
│       │           ├── index.html  # Self-contained HTML (17 embedded data:image refs)
│       │           └── images/     # 6 original cropped textbook JPEGs (from Class_7_History_images/)
│       └── class-9/
│           └── science/
│               └── ch-10-sound-waves/
│                   └── index.html
├── scripts/
│   └── check_site.py               # Optional lightweight link/image/HTML/size check
└── .github/workflows/
    └── deploy-pages.yml            # Validate & deploy site/ to GitHub Pages
```

> **Adding a future chapter (manual, simple):** Copy the ready chapter folder into `site/chapters/class-<N>/<subject>/ch-<NN>-<slug>/`, add one entry to `site/manifest.json`, and push to GitHub. GitHub Actions validates and deploys `site/` automatically.

---

## 4. Functional Requirements

### 4.1 Portal Homepage (`site/index.html`)
- **Warm Book Theme (Default) + 3-Way Theme Switcher:**
  - **Read / Book (Default):** Warm archival ivory (`#fbf7ef`), charcoal ink (`#231f1a`), sepia muted ink (`#5c5449`), hairline borders (`#e5dcc9`).
  - **Regular:** Crisp white (`#ffffff`), neutral dark ink (`#1f1f1f`).
  - **Dark:** Low-glare dark background (`#13151a`), off-white ink (`#eceae4`), muted warm gray (`#a6a39a`).
  - Theme choice persisted in `localStorage` wrapped in `try/catch`.
- **Typography:** `Lora` (fallback: `Georgia, serif`) paired with `Nunito` (fallback: `Inter, system-ui, sans-serif`).
- **Chapter Discovery (driven by `site/manifest.json`):**
  - Filter by **Class** (e.g., Class 6–10), **Board** (e.g., NCERT, CBSE), and **Subject** (Science, History, etc.).
  - Instant client-side search across title, chapter number, subject, and tags.
  - Chapter cards showing title, chapter number, class/board badge, subject accent, estimated read time, and feature chips (e.g., *Timelines*, *Maps*, *Simulations*, *Numericals*, *Read-Aloud*).
  - Friendly empty state with a one-click **Clear filters** button.
  - Optional local **Last Read / Bookmark** indicator via `localStorage` (`try/catch`).
- **Relative Links Only:** Works identically at `https://<username>.github.io/` and `https://<username>.github.io/<repo>/`.
- **Static Fallback:** Loads `site/manifest.json` (and works cleanly even if opened directly via `file://` by embedding or gracefully handling fallback data).
- **Zero Native Dialogs:** No `alert()`, `confirm()`, or `prompt()`.

### 4.2 Chapter Pages (`site/chapters/.../index.html`)
- Placed directly from `Interactive_Book_Chapters_Bundle_v2.zip` (self-contained HTML files with all images embedded, plus `Class_7_History_images/` copied into the History chapter's `images/` folder).
- Preserved faithfully according to `skill1` and `skill2`:
  - **`skill1` (`student-interactive-book-html`):** Centered calm reading column (`max-width: 820px`), live `<canvas>`/SVG simulations, book-style worked numericals (`.calc-line`, HTML `<sub>`/`<sup>`, Unicode math, zero underscore variables / raw LaTeX / `Step 1:` / input bars), Read-Aloud & language toggles.
  - **`skill2` (`student-history-book-html`):** Full-width calm layout, textbook-matched visual identity, opening color-coded Parallel Timeline + Vertical Illustrated Event Timeline toggle with tap-to-jump links, cropped `images/*.jpg` portraits/maps/concept map placed in-context, printed-book model answers with zero click-gating.
- Minimal subtle **← All Chapters** back-link (`../../../../index.html`) so students can easily return to the homepage from any chapter (hidden in `@media print`).

### 4.3 GitHub Pages Hosting & Deployment
- Deployed via `.github/workflows/deploy-pages.yml` using `actions/upload-pages-artifact` and `actions/deploy-pages`.
- Optional `.nojekyll` file in `site/` so GitHub Pages serves all files verbatim without Jekyll processing.

---

## 5. Quality & Non-Functional Requirements

| Category | Requirement |
|---|---|
| **Responsiveness** | Verified at `375×812` (mobile), `768×1024` (tablet), `1280×720`, and `1440×900` (desktop); zero horizontal overflow. |
| **Asset Integrity** | Every relative image/link in `site/` resolves on disk with **exact case matching** (critical for Linux / GitHub Pages). |
| **Accessibility** | Semantic landmarks (`<header>`, `<nav>`, `<main>`, `<footer>`), visible focus rings, `aria-label`s on icon buttons, WCAG AA contrast across all 3 themes. |
| **Performance** | Self-contained chapters load cleanly with zero missing assets (~237 KB Science, ~322 KB History); zero build step or heavy JS framework. |
| **Print Support** | Clean `@media print` styling on both homepage and chapters (back-link hidden in print). |
| **Zero Dependencies at Runtime** | Pure static HTML/CSS/JS; no server, database, or API keys. |

---

## 6. Acceptance Criteria (Definition of Done)

1. Both chapters from [Interactive_Book_Chapters_Bundle_v2.zip](file:///home/eliot/projects/academic-website/prep-d/Interactive_Book_Chapters_Bundle_v2.zip) are placed cleanly in `site/chapters/...` (with History's 17 embedded `data:image` refs intact and the 6 JPEGs in `images/`).
2. `site/index.html` renders cleanly and responsively across Read, Regular, and Dark themes with working Class/Board/Subject filters, search, and links to both chapters.
3. Every relative link and image path resolves with exact case matching; zero console errors and zero horizontal overflow on mobile and desktop.
4. `.github/workflows/deploy-pages.yml` deploys `site/` cleanly to GitHub Pages (`*.github.io`).
5. `README.md` documents how to add a new ready chapter folder + `manifest.json` entry in under a minute.
