# Interactive Study Books

A calm, reader-friendly, responsive static HTML library of interactive school textbook chapters (Class 6–10) hosted on **GitHub Pages (`*.github.io`)**.

## Structure

```text
site/                         # Published GitHub Pages root
├── .nojekyll
├── index.html                # Responsive portal homepage (Read / Regular / Dark)
├── manifest.json             # Chapter catalog (cards, filters, search)
└── chapters/
    ├── class-7/history/ch-06-india-after-the-mughals/
    │   ├── index.html
    │   └── images/           # 6 cropped textbook JPEGs
    └── class-9/science/ch-10-sound-waves/
        └── index.html
scripts/
└── check_site.py             # Stdlib link/image/HTML/JS validator
.github/workflows/
└── deploy-pages.yml          # Validates and deploys site/ to GitHub Pages
prep-d/                       # Original reference bundles & skills
```

## Run Locally

From the repository root:

```bash
python3 -m http.server --directory site 8000
```

Then open `http://localhost:8000` in your browser. (Double-clicking `site/index.html` directly also works thanks to the inline fallback catalog.)

Validate links, exact-case image paths, HTML hygiene, and inline JS syntax:

```bash
python3 scripts/check_site.py
```

## Adding a New Chapter (3 Steps)

1. Copy the ready chapter folder into `site/chapters/class-<N>/<subject>/ch-<NN>-<slug>/` (with its `index.html` and optional `images/`).
   - *(Optional)* Add the subtle **← Library** link (`../../../../index.html`, class `no-print`) inside the chapter's top header so readers can jump back to the homepage.
2. Add one entry to `site/manifest.json`:
   ```json
   {
     "id": "class-8-maths-ch-01",
     "title": "Rational Numbers",
     "display_prefix": "NCERT Explore",
     "board": "NCERT / CBSE",
     "class": 8,
     "subject": "Mathematics",
     "chapter_number": 1,
     "path": "chapters/class-8/maths/ch-01-rational-numbers/index.html",
     "read_time_min": 20,
     "summary": "Short student-friendly description of what the chapter covers.",
     "features": ["Worked Examples", "Practice Quiz"],
     "tags": ["maths", "numbers", "class 8"],
     "accent": "#1d6f63",
     "accent_dark": "#5eead4",
     "accent_soft": "rgba(29, 111, 99, 0.10)"
   }
   ```
3. Run `python3 scripts/check_site.py`, commit, and push to `main`. GitHub Actions will validate and deploy automatically.

## GitHub Pages Setup (One-Time)

1. Push this repository to GitHub (default branch `main`).
2. Open **Settings → Pages**.
3. Under **Build and deployment → Source**, choose **GitHub Actions**.
4. The workflow in `.github/workflows/deploy-pages.yml` will validate `site/` and publish it to your `*.github.io` URL.
