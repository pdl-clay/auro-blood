#!/usr/bin/env python3
"""Build static GitHub Pages site with /llms.txt, /llms-full.txt, robots.txt, and sitemap.xml."""

from __future__ import annotations

import datetime
import html
import os
import pathlib
import shutil

CUSTOM_DOMAIN = os.environ.get("AURO_CUSTOM_DOMAIN", "").strip()
SITE_URL = (
    f"https://{CUSTOM_DOMAIN}"
    if CUSTOM_DOMAIN
    else os.environ.get("AURO_SITE_URL", "https://pdl-clay.github.io/auro-blood").rstrip("/")
)
REPO_URL = "https://github.com/pdl-clay/auro-blood"

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"

PUBLISHED_MD = [
    "README.md",
    "README.pt-BR.md",
    "ROADMAP.md",
    "ROADMAP.pt-BR.md",
    "AGENTS.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "docs/README.md",
    "docs/architecture/hot-reload.md",
    "docs/reference/platform-support.md",
]

LLMS_FULL_SOURCES = [
    ("README", "README.md"),
    ("Roadmap", "ROADMAP.md"),
    ("Hot Reload Architecture", "docs/architecture/hot-reload.md"),
    ("Platform Support Matrix", "docs/reference/platform-support.md"),
    ("Agent Instructions (AGENTS.md)", "AGENTS.md"),
    ("Changelog", "CHANGELOG.md"),
]


def build_index_html() -> str:
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Auro-Blood — Native Desktop Framework for Blood</title>
  <meta name="description" content="Tauri's app shell. Blood's native GPU UI. View-level hot reload. Zero webview. Brazilian open-source project.">
  <link rel="canonical" href="{SITE_URL}/">
  <style>
    :root {{ color-scheme: dark light; --bg: #0d1117; --fg: #e6edf3; --muted: #8b949e; --card: #161b22; --border: #30363d; --accent: #f85149; --green: #2ea043; }}
    @media (prefers-color-scheme: light) {{ :root {{ --bg: #ffffff; --fg: #1f2328; --muted: #59636e; --card: #f6f8fa; --border: #d0d7de; }} }}
    body {{ font-family: system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--fg); max-width: 820px; margin: 0 auto; padding: 3rem 1.5rem; line-height: 1.6; }}
    h1 {{ font-size: 2.2rem; margin-bottom: 0.4rem; }}
    .subtitle {{ color: var(--muted); font-size: 1.15rem; margin-top: 0; }}
    .badge {{ display: inline-block; padding: 0.2rem 0.6rem; border-radius: 999px; font-size: 0.85rem; border: 1px solid var(--border); margin-right: 0.4rem; margin-bottom: 0.4rem; }}
    .badge-br {{ border-color: var(--green); }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 1rem; margin: 2rem 0; }}
    .card {{ background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 1.1rem; text-decoration: none; color: inherit; display: block; }}
    .card:hover {{ border-color: var(--accent); }}
    .card h2 {{ font-size: 1.05rem; margin: 0 0 0.35rem 0; }}
    .card p {{ margin: 0; color: var(--muted); font-size: 0.92rem; }}
    code {{ background: var(--card); padding: 0.15rem 0.35rem; border-radius: 4px; }}
    footer {{ margin-top: 3rem; padding-top: 1.5rem; border-top: 1px solid var(--border); color: var(--muted); font-size: 0.9rem; }}
    a {{ color: var(--accent); }}
  </style>
</head>
<body>
  <header>
    <h1>Auro-Blood</h1>
    <p class="subtitle">Tauri's app shell. Blood's native GPU UI. View-level hot reload. Zero webview.</p>
    <div>
      <span class="badge badge-br">Made in Brazil 🇧🇷</span>
      <span class="badge">Blood 0.0.28</span>
      <span class="badge">MIT OR Apache-2.0</span>
      <span class="badge">Pre-Alpha</span>
    </div>
  </header>

  <main>
    <div class="grid">
      <a class="card" href="{REPO_URL}">
        <h2>GitHub Repository</h2>
        <p>Source code, issues, discussions, and Phase 0 Blood workspace.</p>
      </a>
      <a class="card" href="{SITE_URL}/README.md">
        <h2>README (EN)</h2>
        <p>Architecture, measured Linux/Wayland baseline, and quick start.</p>
      </a>
      <a class="card" href="{SITE_URL}/README.pt-BR.md">
        <h2>README (PT-BR)</h2>
        <p>Documentação completa em Português do Brasil.</p>
      </a>
      <a class="card" href="{SITE_URL}/ROADMAP.md">
        <h2>Roadmap (Phases 0–5)</h2>
        <p>Objective exit criteria from Foundations to 1.0.</p>
      </a>
      <a class="card" href="{SITE_URL}/docs/architecture/hot-reload.md">
        <h2>Hot Reload Architecture</h2>
        <p>--export-rt, --emit dylib, composite State/Msg ABI guard, and .rodata safety.</p>
      </a>
      <a class="card" href="{SITE_URL}/docs/reference/platform-support.md">
        <h2>Platform Support Matrix</h2>
        <p>Honest Linux, macOS, and Windows status and prerequisites.</p>
      </a>
    </div>

    <h2>AI &amp; Coding Agent Endpoints</h2>
    <ul>
      <li><a href="{SITE_URL}/llms.txt"><code>/llms.txt</code></a> — Structured Markdown index for LLMs and coding agents.</li>
      <li><a href="{SITE_URL}/llms-full.txt"><code>/llms-full.txt</code></a> — Complete English documentation concatenated into a single file.</li>
      <li><a href="{SITE_URL}/AGENTS.md"><code>/AGENTS.md</code></a> — Canonical engineering invariants and Blood 0.0.28 tooling guide.</li>
      <li><a href="{SITE_URL}/sitemap.xml"><code>/sitemap.xml</code></a> · <a href="{SITE_URL}/robots.txt"><code>/robots.txt</code></a></li>
    </ul>
  </main>

  <footer>
    Dual-licensed under MIT OR Apache-2.0. Sister project to <a href="https://github.com/pdl-clay/auro">pdl-clay/auro</a> (Rust + GPUI).
  </footer>
</body>
</html>
"""


def build_llms_txt() -> str:
    return f"""# Auro-Blood

> Native desktop application framework for the Blood programming language — Tauri's app shell over Blood's native GPU `pkg/ui` with view-level hot reload (`--export-rt` + `--emit dylib`). Brazilian open-source project (`pdl-clay/auro-blood`), dual-licensed MIT OR Apache-2.0.

## Canonical Endpoints

- [Full Documentation (Single File)]({SITE_URL}/llms-full.txt): Complete English documentation concatenated for LLM context ingestion.
- [GitHub Repository]({REPO_URL}): Source code, Blood 0.0.28 workspace, CI, and issue tracker.

## Core Documentation

- [README (EN)]({SITE_URL}/README.md): Overview, thesis, measured Linux/Wayland baseline (89 MB PSS, 196–693 ms warm dylib reload), and architecture.
- [README (PT-BR)]({SITE_URL}/README.pt-BR.md): Brazilian Portuguese overview and quick start.
- [Roadmap (EN)]({SITE_URL}/ROADMAP.md): Phased roadmap (Phases 0–5) with objective exit criteria.
- [Hot Reload Architecture]({SITE_URL}/docs/architecture/hot-reload.md): Two-phase swap (`stage_load` -> ABI probe -> `commit_active`), composite `State`/`Msg` ABI guard, and `.rodata` safety invariant.
- [Platform Support Matrix]({SITE_URL}/docs/reference/platform-support.md): Linux, macOS, and Windows support status and prerequisites.
- [Agent Instructions (AGENTS.md)]({SITE_URL}/AGENTS.md): Engineering invariants, Blood 0.0.28 native introspection commands, upgrade checklist, and verification gates.
- [Changelog]({SITE_URL}/CHANGELOG.md): Chronological record of changes under `[Unreleased]` and releases.
"""


def build_llms_full_txt() -> str:
    chunks = [
        "# Auro-Blood — Full Documentation (llms-full.txt)\n",
        f"> Canonical site: {SITE_URL}/ · Repository: {REPO_URL}\n",
    ]
    for title, rel in LLMS_FULL_SOURCES:
        content = (ROOT / rel).read_text(encoding="utf-8").strip()
        chunks.append(f"\n---\n\n<!-- source: {rel} -->\n## Document: {title}\n\n{content}\n")
    return "\n".join(chunks)


def build_robots_txt() -> str:
    return f"""User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Google-Extended
Allow: /

Sitemap: {SITE_URL}/sitemap.xml
"""


def build_sitemap_xml() -> str:
    today = datetime.date.today().isoformat()
    urls = [
        f"{SITE_URL}/",
        f"{SITE_URL}/llms.txt",
        f"{SITE_URL}/llms-full.txt",
        *[f"{SITE_URL}/{rel}" for rel in PUBLISHED_MD],
    ]
    entries = "\n".join(
        f"  <url><loc>{html.escape(u)}</loc><lastmod>{today}</lastmod></url>" for u in urls
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    for rel in PUBLISHED_MD:
        src = ROOT / rel
        dst = OUT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    (OUT / "index.html").write_text(build_index_html(), encoding="utf-8")
    (OUT / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")
    (OUT / "llms-full.txt").write_text(build_llms_full_txt(), encoding="utf-8")
    (OUT / "robots.txt").write_text(build_robots_txt(), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(build_sitemap_xml(), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if CUSTOM_DOMAIN:
        (OUT / "CNAME").write_text(f"{CUSTOM_DOMAIN}\n", encoding="utf-8")
    print(f"Built static docs site in {OUT} ({len(list(OUT.rglob('*')))} entries)")


if __name__ == "__main__":
    main()
