#!/usr/bin/env python3
"""Lightweight static validator for the GitHub Pages site (stdlib only)."""

from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_DIR = ROOT / "site"
MANIFEST_PATH = SITE_DIR / "manifest.json"


class PageInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.ids: set[str] = set()
        self.dup_ids: set[str] = set()
        self.links: list[tuple[str, str]] = []  # (attr, value)
        self.has_viewport = False
        self.has_charset = False
        self.in_title = False
        self.title_parts: list[str] = []
        self.in_script = False
        self.script_is_js = False
        self.current_script: list[str] = []
        self.inline_scripts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        el_id = attr_map.get("id", "")
        if el_id:
            if el_id in self.ids:
                self.dup_ids.add(el_id)
            self.ids.add(el_id)

        if tag == "meta":
            if attr_map.get("name", "").lower() == "viewport":
                self.has_viewport = True
            if "charset" in attr_map or "charset=" in attr_map.get("content", "").lower():
                self.has_charset = True
        elif tag == "title":
            self.in_title = True
        elif tag == "script":
            stype = attr_map.get("type", "").strip().lower()
            src = attr_map.get("src", "").strip()
            if src:
                self.links.append(("src", src))
            elif stype in ("", "text/javascript", "application/javascript", "module"):
                self.in_script = True
                self.script_is_js = True
                self.current_script = []

        if tag in ("a", "link") and attr_map.get("href"):
            self.links.append(("href", attr_map["href"]))
        if tag in ("img", "audio", "video", "source", "iframe") and attr_map.get("src"):
            self.links.append(("src", attr_map["src"]))

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag == "script" and self.in_script:
            if self.script_is_js:
                self.inline_scripts.append("".join(self.current_script))
            self.in_script = False
            self.script_is_js = False
            self.current_script = []

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.in_script and self.script_is_js:
            self.current_script.append(data)

    @property
    def title(self) -> str:
        return "".join(self.title_parts).strip()


def exists_exact_case(target: pathlib.Path, boundary: pathlib.Path) -> bool:
    """Return True if target exists inside boundary with exact case matching on every segment."""
    try:
        rel = target.resolve().relative_to(boundary.resolve())
    except ValueError:
        return False

    current = boundary.resolve()
    for part in rel.parts:
        entries = {p.name for p in current.iterdir()} if current.is_dir() else set()
        if part not in entries:
            return False
        current = current / part
    return current.exists()


def check_js_syntax(scripts: list[str], node_bin: str | None) -> list[str]:
    if not node_bin:
        return []
    errors: list[str] = []
    for idx, code in enumerate(scripts, 1):
        if not code.strip():
            continue
        with tempfile.NamedTemporaryFile("w", suffix=".js", encoding="utf-8", delete=False) as tf:
            tf.write(code)
            tmp_path = pathlib.Path(tf.name)
        try:
            proc = subprocess.run(
                [node_bin, "--check", str(tmp_path)],
                capture_output=True,
                text=True,
                check=False,
            )
            if proc.returncode != 0:
                msg = (proc.stderr or proc.stdout).strip().splitlines()[0]
                errors.append(f"inline script #{idx} syntax error: {msg}")
        finally:
            tmp_path.unlink(missing_ok=True)
    return errors


def check_html_file(html_path: pathlib.Path, node_bin: str | None) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    rel = html_path.relative_to(SITE_DIR)
    raw = html_path.read_text(encoding="utf-8")

    inspector = PageInspector()
    inspector.feed(raw)

    if not inspector.has_charset:
        warnings.append(f"{rel}: missing <meta charset>")
    if not inspector.has_viewport:
        errors.append(f"{rel}: missing <meta name='viewport'>")
    if not inspector.title:
        errors.append(f"{rel}: empty or missing <title>")
    if inspector.dup_ids:
        warnings.append(f"{rel}: duplicate id(s): {sorted(inspector.dup_ids)[:5]}")

    if "/home/" in raw:
        errors.append(f"{rel}: contains accidental local absolute path (/home/...)")

    for js_err in check_js_syntax(inspector.inline_scripts, node_bin):
        errors.append(f"{rel}: {js_err}")

    joined_js = "\n".join(inspector.inline_scripts)
    for banned in ("alert(", "confirm(", "prompt("):
        # Match standalone calls (not foo.alert or text inside comments/strings where preceded by word char)
        if re.search(rf"(?<![\w.]){re.escape(banned)}", joined_js):
            errors.append(f"{rel}: uses banned native dialog call '{banned}'")

    for attr, raw_val in inspector.links:
        val = raw_val.strip()
        if not val or val.startswith(("data:", "http://", "https://", "mailto:", "tel:", "javascript:")):
            continue
        # Ignore template placeholders inside JS strings if any leaked into HTML attributes
        if "${" in val or "' +" in val or "\" +" in val:
            continue
        parts = urlsplit(val)
        if parts.scheme or parts.netloc:
            continue
        if not parts.path:
            # Same-page anchor
            if parts.fragment and parts.fragment not in inspector.ids:
                warnings.append(f"{rel}: broken anchor '#{parts.fragment}'")
            continue

        decoded_path = unquote(parts.path)
        target = (html_path.parent / decoded_path)
        if not exists_exact_case(target, SITE_DIR):
            errors.append(f"{rel}: missing/case-mismatched {attr}='{raw_val}'")

    size_mb = html_path.stat().st_size / (1024 * 1024)
    if size_mb > 5.0:
        errors.append(f"{rel}: HTML exceeds 5 MB limit ({size_mb:.2f} MB)")
    elif size_mb > 1.5:
        warnings.append(f"{rel}: HTML is fairly large ({size_mb:.2f} MB)")

    return errors, warnings


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    node_bin = shutil.which("node")

    if not SITE_DIR.is_dir():
        print("ERROR: site/ directory not found", file=sys.stderr)
        return 1

    if not MANIFEST_PATH.is_file():
        errors.append("manifest.json missing in site/")
    else:
        try:
            manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"manifest.json invalid JSON: {exc}")
            manifest = {}

        chapters = manifest.get("chapters", [])
        if not isinstance(chapters, list) or not chapters:
            warnings.append("manifest.json has no chapters listed")

        seen_ids: set[str] = set()
        for ch in chapters:
            cid = ch.get("id", "<missing>")
            if cid in seen_ids:
                errors.append(f"manifest.json duplicate chapter id: {cid}")
            seen_ids.add(cid)
            for field in ("id", "title", "class", "subject", "chapter_number", "path"):
                if field not in ch or ch[field] in (None, ""):
                    errors.append(f"manifest.json chapter '{cid}' missing field '{field}'")
            ch_path = ch.get("path", "")
            if ch_path:
                target = SITE_DIR / ch_path
                if not exists_exact_case(target, SITE_DIR):
                    errors.append(f"manifest.json chapter '{cid}' path not found (exact case): {ch_path}")

    html_files = sorted(SITE_DIR.rglob("*.html"))
    if not html_files:
        errors.append("No HTML files found under site/")

    for html_file in html_files:
        e, w = check_html_file(html_file, node_bin)
        errors.extend(e)
        warnings.extend(w)

    total_bytes = sum(p.stat().st_size for p in SITE_DIR.rglob("*") if p.is_file())
    print(f"Checked {len(html_files)} HTML file(s) in site/ ({total_bytes / 1024:.1f} KB total)")
    print(f"JS syntax check: {'enabled (node)' if node_bin else 'skipped (node not installed)'}")

    if warnings:
        print(f"\nWarnings ({len(warnings)}):")
        for w in warnings:
            print(f"  WARN: {w}")

    if errors:
        print(f"\nErrors ({len(errors)}):", file=sys.stderr)
        for e in errors:
            print(f"  ERROR: {e}", file=sys.stderr)
        return 1

    print("\nOK: site/ passed all static checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
