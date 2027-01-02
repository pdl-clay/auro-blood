#!/usr/bin/env python3
"""Build static GitHub Pages site with /llms.txt, /llms-full.txt, robots.txt, and sitemap.xml."""

from __future__ import annotations

import datetime
import html
import os
import pathlib
import re
import shutil
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from docs_portal import build_docs_portal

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
    "CONTRIBUTING.pt-BR.md",
    "CODE_OF_CONDUCT.md",
    "CODE_OF_CONDUCT.pt-BR.md",
    "SECURITY.md",
    "docs/README.md",
    "docs/architecture/hot-reload.md",
    "docs/architecture/security-boundaries.md",
    "docs/reference/platform-support.md",
    "examples/hot-ui/README.md",
    "examples/log-viewer/README.md",
    "examples/log-format-plugin/README.md",
    "examples/native-log-format-plugin/README.md",
    "examples/offline-docs/README.md",
]

LLMS_FULL_SOURCES = [
    ("README", "README.md"),
    ("Roadmap", "ROADMAP.md"),
    ("Hot Reload Architecture", "docs/architecture/hot-reload.md"),
    ("Security Boundaries", "docs/architecture/security-boundaries.md"),
    ("Platform Support Matrix", "docs/reference/platform-support.md"),
    ("Hot UI Example", "examples/hot-ui/README.md"),
    ("Log Viewer Example", "examples/log-viewer/README.md"),
    ("Log Format Plugin Example", "examples/log-format-plugin/README.md"),
    ("Native Log Format Plugin Example", "examples/native-log-format-plugin/README.md"),
    ("Offline Docs Example", "examples/offline-docs/README.md"),
    ("Contributing", "CONTRIBUTING.md"),
    ("Security Policy", "SECURITY.md"),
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
  <meta name="description" content="Native desktop apps in Blood. GPU UI, view-level hot reload, zero webview. Brazilian open-source project.">
  <meta name="theme-color" content="#fbfbfd" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
  <link rel="canonical" href="{SITE_URL}/">
  <script>try{{var t=localStorage.getItem("auro_theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);}}catch(_){{}}</script>
  <style>
    :root {{
      color-scheme: light dark;
      --bg: #fbfbfd;
      --surface: #ffffff;
      --surface-alt: #f5f5f7;
      --fg: #1d1d1f;
      --muted: #6e6e73;
      --line: rgba(29, 29, 31, 0.10);
      --accent: #d70015;
      --accent-hover: #b80012;
      --btn-accent-bg: #d70015;
      --btn-accent-hover: #b80012;
      --accent-tint: rgba(215, 0, 21, 0.09);
      --nav-bg: rgba(251, 251, 253, 0.80);
      --shadow-stage: 0 28px 70px rgba(0, 0, 0, 0.09), 0 4px 16px rgba(0, 0, 0, 0.04);
      --shadow-card: 0 12px 32px rgba(0, 0, 0, 0.045);
      --code-bg: #161618;
      --code-fg: #f5f5f7;
      --code-muted: #98989d;
      --r-sm: 8px;
      --r-md: 12px;
      --r-lg: 16px;
      --r-xl: 22px;
      --r-pill: 999px;
      --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "Segoe UI", system-ui, sans-serif;
      --font-mono: "SF Mono", ui-monospace, "JetBrains Mono", Menlo, Consolas, monospace;
      --ease: cubic-bezier(0.16, 1, 0.3, 1);
    }}

    @media (prefers-color-scheme: dark) {{
      :root:not([data-theme="light"]) {{
        color-scheme: dark;
        --bg: #000000;
        --surface: #161617;
        --surface-alt: #111113;
        --fg: #f5f5f7;
        --muted: #a1a1a6;
        --line: rgba(245, 245, 247, 0.11);
        --accent: #ff453a;
        --accent-hover: #ff6961;
        --btn-accent-bg: #d70015;
        --btn-accent-hover: #b80012;
        --accent-tint: rgba(255, 69, 58, 0.14);
        --nav-bg: rgba(0, 0, 0, 0.78);
        --shadow-stage: 0 32px 84px rgba(0, 0, 0, 0.65), 0 6px 20px rgba(0, 0, 0, 0.45);
        --shadow-card: 0 12px 32px rgba(0, 0, 0, 0.36);
        --code-bg: #0b0b0d;
        --code-fg: #f5f5f7;
        --code-muted: #8e8e93;
      }}
    }}
    :root[data-theme="dark"] {{
      color-scheme: dark;
      --bg: #000000;
      --surface: #161617;
      --surface-alt: #111113;
      --fg: #f5f5f7;
      --muted: #a1a1a6;
      --line: rgba(245, 245, 247, 0.11);
      --accent: #ff453a;
      --accent-hover: #ff6961;
      --btn-accent-bg: #d70015;
      --btn-accent-hover: #b80012;
      --accent-tint: rgba(255, 69, 58, 0.14);
      --nav-bg: rgba(0, 0, 0, 0.78);
      --shadow-stage: 0 32px 84px rgba(0, 0, 0, 0.65), 0 6px 20px rgba(0, 0, 0, 0.45);
      --shadow-card: 0 12px 32px rgba(0, 0, 0, 0.36);
      --code-bg: #0b0b0d;
      --code-fg: #f5f5f7;
      --code-muted: #8e8e93;
    }}
    :root[data-theme="light"] {{ color-scheme: light; }}

    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; -webkit-font-smoothing: antialiased; text-rendering: optimizeLegibility; }}
    body {{
      margin: 0;
      font-family: var(--font-sans);
      background: var(--bg);
      color: var(--fg);
      line-height: 1.5;
      font-size: 17px;
    }}
    ::selection {{ background: var(--accent-tint); color: var(--fg); }}

    a {{ color: inherit; text-decoration: none; }}
    a:focus-visible, button:focus-visible, select:focus-visible {{
      outline: 2px solid var(--accent);
      outline-offset: 3px;
      border-radius: var(--r-sm);
    }}

    .wrap {{
      width: 100%;
      max-width: 1040px;
      margin: 0 auto;
      padding: 0 24px;
    }}

    /* Sticky frosted top bar */
    .topbar {{
      position: sticky;
      top: 0;
      z-index: 50;
      background: var(--nav-bg);
      backdrop-filter: saturate(180%) blur(20px);
      -webkit-backdrop-filter: saturate(180%) blur(20px);
      border-bottom: 1px solid var(--line);
    }}
    .topbar-inner {{
      height: 54px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }}
    .brand {{
      display: inline-flex;
      align-items: center;
      gap: 9px;
      font-weight: 600;
      font-size: 15px;
      letter-spacing: -0.015em;
      white-space: nowrap;
    }}
    .brand-mark {{
      width: 10px;
      height: 10px;
      border-radius: var(--r-pill);
      background: var(--accent);
      display: inline-block;
      flex-shrink: 0;
    }}
    .nav-links {{
      display: flex;
      align-items: center;
      gap: 22px;
      font-size: 13px;
      color: var(--muted);
    }}
    .nav-links a {{ transition: color 0.18s var(--ease); white-space: nowrap; }}
    .nav-links a:hover {{ color: var(--fg); }}
    .nav-tools {{
      display: flex;
      align-items: center;
      gap: 10px;
      flex-shrink: 0;
    }}
    .lang-select {{
      appearance: none;
      -webkit-appearance: none;
      background: var(--surface-alt);
      color: var(--fg);
      border: 1px solid var(--line);
      border-radius: var(--r-pill);
      padding: 5px 28px 5px 12px;
      font-family: var(--font-sans);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath d='M1 1l4 4 4-4' fill='none' stroke='%236e6e73' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
      background-repeat: no-repeat;
      background-position: right 10px center;
      transition: border-color 0.18s var(--ease);
    }}
    .lang-select:hover {{ border-color: var(--muted); }}
    .theme-btn {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--surface-alt);
      color: var(--fg);
      border: 1px solid var(--line);
      border-radius: var(--r-pill);
      padding: 6px 10px;
      font: 500 12px/1.2 var(--font-sans);
      cursor: pointer;
      white-space: nowrap;
    }}
    .theme-btn:hover {{ border-color: var(--accent); }}
    .theme-btn:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
    .theme-btn svg {{ width: 13px; height: 13px; flex: none; }}
    .nav-cta {{
      font-size: 12px;
      font-weight: 500;
      padding: 6px 14px;
      border-radius: var(--r-pill);
      background: var(--fg);
      color: var(--bg);
      white-space: nowrap;
      transition: opacity 0.18s var(--ease);
    }}
    .nav-cta:hover {{ opacity: 0.84; }}

    /* Hero */
    .hero {{
      padding: clamp(52px, 8vw, 96px) 0 clamp(36px, 5vw, 56px);
      text-align: center;
    }}
    .hero h1 {{
      margin: 0 auto;
      max-width: 17ch;
      font-size: clamp(2.5rem, 6vw, 4.5rem);
      font-weight: 700;
      line-height: 1.05;
      letter-spacing: -0.035em;
      text-wrap: balance;
    }}
    .hero-sub {{
      margin: 18px auto 0;
      max-width: 48ch;
      font-size: clamp(1.06rem, 1.9vw, 1.26rem);
      line-height: 1.45;
      color: var(--muted);
      text-wrap: balance;
    }}
    .hero-actions {{
      margin-top: 28px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-wrap: wrap;
      gap: 12px;
    }}
    .btn-primary {{
      display: inline-flex;
      align-items: center;
      padding: 12px 24px;
      border-radius: var(--r-pill);
      background: var(--btn-accent-bg);
      color: #ffffff;
      font-size: 15px;
      font-weight: 500;
      letter-spacing: -0.01em;
      transition: background 0.18s var(--ease);
    }}
    .btn-primary:hover {{ background: var(--btn-accent-hover); }}
    .btn-secondary {{
      display: inline-flex;
      align-items: center;
      padding: 12px 22px;
      border-radius: var(--r-pill);
      background: var(--surface-alt);
      color: var(--fg);
      font-size: 15px;
      font-weight: 500;
      letter-spacing: -0.01em;
      transition: background 0.18s var(--ease);
    }}
    .btn-secondary:hover {{ background: var(--line); }}
    .hero-meta {{
      margin-top: 18px;
      font-size: 13px;
      color: var(--muted);
      font-variant-numeric: tabular-nums;
    }}
    .hero-meta span + span::before {{
      content: " · ";
      margin: 0 4px;
      opacity: 0.5;
    }}

    /* Interactive Native Window Stage */
    .stage-wrap {{
      margin: 28px auto 0;
      max-width: 960px;
    }}
    .stage {{
      background: var(--surface);
      border-radius: var(--r-xl);
      box-shadow: var(--shadow-stage);
      overflow: hidden;
      text-align: left;
    }}
    .stage-bar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 12px 18px;
      background: var(--surface-alt);
      border-bottom: 1px solid var(--line);
      gap: 12px;
      flex-wrap: wrap;
    }}
    .stage-title {{
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--muted);
    }}
    .seg {{
      display: inline-flex;
      background: var(--bg);
      padding: 3px;
      border-radius: var(--r-pill);
      gap: 2px;
    }}
    .seg button {{
      border: 0;
      background: transparent;
      color: var(--muted);
      font-family: var(--font-sans);
      font-size: 12px;
      font-weight: 500;
      padding: 5px 12px;
      border-radius: var(--r-pill);
      cursor: pointer;
      transition: background 0.18s var(--ease), color 0.18s var(--ease);
    }}
    .seg button[aria-pressed="true"] {{
      background: var(--surface);
      color: var(--fg);
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.10);
    }}
    .stage-body {{
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      text-align: left;
    }}
    .stage-code {{
      background: var(--code-bg);
      color: var(--code-fg);
      padding: 22px 24px;
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.65;
      overflow-x: auto;
      margin: 0;
    }}
    .tok-kw {{ color: #ff6961; }}
    .tok-fn {{ color: #f5f5f7; font-weight: 600; }}
    .tok-str {{ color: #d1d1d6; }}
    .tok-num {{ color: #ff8a80; }}
    .tok-cm {{ color: var(--code-muted); }}
    .stage-preview {{
      padding: 24px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 16px;
      background: var(--surface);
    }}
    .preview-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .preview-title {{
      font-size: 15px;
      font-weight: 600;
      letter-spacing: -0.015em;
    }}
    .pill-live {{
      font-family: var(--font-mono);
      font-size: 11px;
      font-weight: 500;
      padding: 3px 10px;
      border-radius: var(--r-pill);
      background: var(--accent-tint);
      color: var(--accent);
      font-variant-numeric: tabular-nums;
    }}
    .preview-card {{
      background: var(--surface-alt);
      border-radius: var(--r-lg);
      padding: 18px;
    }}
    .preview-count {{
      font-size: 32px;
      font-weight: 700;
      letter-spacing: -0.03em;
      font-variant-numeric: tabular-nums;
      line-height: 1.1;
    }}
    .preview-note {{
      margin-top: 6px;
      font-size: 13px;
      color: var(--muted);
    }}
    .preview-controls {{
      margin-top: 14px;
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .preview-btn {{
      border: 0;
      border-radius: var(--r-sm);
      padding: 8px 14px;
      font-family: var(--font-sans);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      background: var(--fg);
      color: var(--bg);
      transition: opacity 0.15s var(--ease);
    }}
    .preview-btn:hover {{ opacity: 0.85; }}
    .preview-btn-alt {{
      background: var(--btn-accent-bg);
      color: #ffffff;
    }}
    .preview-hint {{
      font-size: 12.5px;
      color: var(--muted);
    }}
    .stage-trace {{
      padding: 11px 18px;
      background: var(--surface-alt);
      border-top: 1px solid var(--line);
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      gap: 12px;
      flex-wrap: wrap;
      font-variant-numeric: tabular-nums;
    }}
    .stage-trace strong {{ color: var(--fg); font-weight: 500; }}
    #trace-json {{ min-width: 0; overflow-wrap: anywhere; }}

    /* Sections */
    section {{
      padding: clamp(56px, 8vw, 96px) 0 0;
    }}
    .sec-head {{
      max-width: 620px;
      margin-bottom: 30px;
    }}
    .sec-head h2 {{
      margin: 0;
      font-size: clamp(1.85rem, 3.6vw, 2.6rem);
      font-weight: 700;
      letter-spacing: -0.03em;
      line-height: 1.08;
      text-wrap: balance;
    }}
    .sec-head p {{
      margin: 12px 0 0;
      color: var(--muted);
      font-size: 16.5px;
      line-height: 1.5;
      max-width: 56ch;
    }}

    /* Asymmetric Apple Bento */
    .bento {{
      display: grid;
      grid-template-columns: repeat(12, minmax(0, 1fr));
      gap: 16px;
    }}
    .tile {{
      background: var(--surface);
      border-radius: var(--r-xl);
      padding: 28px;
      box-shadow: var(--shadow-card);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 16px;
      min-width: 0;
    }}
    .tile-wide {{ grid-column: span 7; }}
    .tile-narrow {{ grid-column: span 5; }}
    .tile-half {{ grid-column: span 6; }}
    .tile h3 {{
      margin: 0;
      font-size: 20px;
      font-weight: 600;
      letter-spacing: -0.02em;
      line-height: 1.2;
    }}
    .tile p {{
      margin: 8px 0 0;
      color: var(--muted);
      font-size: 15px;
      line-height: 1.5;
    }}
    .tile-metric {{
      font-size: clamp(2.1rem, 3.8vw, 2.9rem);
      font-weight: 700;
      letter-spacing: -0.035em;
      line-height: 1;
      font-variant-numeric: tabular-nums;
    }}
    .tile-metric small {{
      font-size: 14px;
      font-weight: 500;
      color: var(--muted);
      letter-spacing: -0.01em;
      margin-left: 6px;
    }}
    .tile-code {{
      font-family: var(--font-mono);
      font-size: 12.5px;
      background: var(--surface-alt);
      padding: 11px 14px;
      border-radius: var(--r-md);
      color: var(--fg);
      overflow-x: auto;
      white-space: nowrap;
    }}

    /* Measured Baseline Comparison Bars */
    .bench-panel {{
      background: var(--surface);
      border-radius: var(--r-xl);
      padding: 28px;
      box-shadow: var(--shadow-card);
    }}
    .bench-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 32px;
    }}
    .bench-group h3 {{
      margin: 0 0 16px;
      font-size: 15px;
      font-weight: 600;
      letter-spacing: -0.015em;
    }}
    .bar-row {{
      display: grid;
      grid-template-columns: 118px 1fr 68px;
      align-items: center;
      gap: 12px;
      margin-bottom: 12px;
      font-size: 14px;
    }}
    .bar-row:last-child {{ margin-bottom: 0; }}
    .bar-label {{ color: var(--muted); }}
    .bar-row.is-auro .bar-label {{ color: var(--fg); font-weight: 600; }}
    .bar-track {{
      display: block;
      height: 10px;
      border-radius: var(--r-pill);
      background: var(--surface-alt);
      overflow: hidden;
    }}
    .bar-fill {{
      display: block;
      height: 100%;
      min-width: 4px;
      border-radius: var(--r-pill);
      background: var(--muted);
      opacity: 0.38;
    }}
    .bar-row.is-auro .bar-fill {{
      background: var(--accent);
      opacity: 1;
    }}
    .bar-val {{
      text-align: right;
      font-family: var(--font-mono);
      font-size: 13px;
      font-variant-numeric: tabular-nums;
      color: var(--muted);
    }}
    .bar-row.is-auro .bar-val {{ color: var(--fg); font-weight: 600; }}
    .bench-footnote {{
      margin: 22px 0 0;
      padding-top: 16px;
      border-top: 1px solid var(--line);
      font-size: 13px;
      color: var(--muted);
    }}
    .bench-footnote a {{ text-decoration: underline; text-underline-offset: 3px; }}

    /* Quickstart Terminal */
    .quick {{
      background: var(--code-bg);
      color: var(--code-fg);
      border-radius: var(--r-xl);
      padding: 24px 26px;
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 18px;
      flex-wrap: wrap;
    }}
    .quick pre {{
      margin: 0;
      font-family: var(--font-mono);
      font-size: 13.5px;
      line-height: 1.7;
      overflow-x: auto;
      max-width: 100%;
    }}
    .copy-btn {{
      border: 1px solid rgba(255, 255, 255, 0.18);
      background: rgba(255, 255, 255, 0.08);
      color: #ffffff;
      font-family: var(--font-sans);
      font-size: 13px;
      font-weight: 500;
      padding: 8px 16px;
      border-radius: var(--r-pill);
      cursor: pointer;
      transition: background 0.18s var(--ease);
    }}
    .copy-btn:hover {{ background: rgba(255, 255, 255, 0.16); }}

    /* Docs Directory */
    .dir-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 28px;
    }}
    .dir-col h3 {{
      margin: 0 0 12px;
      font-size: 14px;
      font-weight: 600;
      color: var(--muted);
    }}
    .link-list {{
      list-style: none;
      margin: 0;
      padding: 0;
      border-top: 1px solid var(--line);
    }}
    .link-list li {{ border-bottom: 1px solid var(--line); }}
    .link-list a {{
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 14px;
      padding: 13px 4px;
      transition: color 0.15s var(--ease);
    }}
    .link-list a:hover {{ color: var(--accent); }}
    .link-title {{ font-size: 15px; font-weight: 500; }}
    .link-desc {{ font-size: 13px; color: var(--muted); text-align: right; }}
    .link-list code {{ font-family: var(--font-mono); font-size: 13px; }}

    /* Footer */
    footer {{
      margin-top: clamp(64px, 9vw, 96px);
      padding: 24px 0 40px;
      border-top: 1px solid var(--line);
      font-size: 13px;
      color: var(--muted);
    }}
    .footer-inner {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }}
    .footer-inner a {{ text-decoration: underline; text-underline-offset: 3px; }}
    .footer-inner a:hover {{ color: var(--fg); }}

    @media (max-width: 820px) {{
      .wrap {{ padding: 0 16px; }}
      .nav-links {{ display: none; }}
      .theme-btn span {{ display: none; }}
      .theme-btn {{ padding: 6px 8px; }}
      .stage-body, .bench-grid, .dir-grid {{ grid-template-columns: minmax(0, 1fr); }}
      .stage-trace {{ flex-direction: column; align-items: flex-start; gap: 4px; }}
      .stage-code, .quick pre {{ white-space: pre-wrap; overflow-wrap: anywhere; }}
      .tile-code {{ white-space: normal; overflow-wrap: anywhere; }}
      .tile-wide, .tile-narrow, .tile-half {{ grid-column: span 12; }}
      .tile, .bench-panel, .quick {{ padding: 20px; }}
      .stage-code {{ padding: 16px; font-size: 12px; }}
      .bar-row {{ grid-template-columns: 92px 1fr 60px; gap: 8px; font-size: 13px; }}
      .link-list a {{ flex-direction: column; gap: 2px; }}
      .link-desc {{ text-align: left; }}
    }}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="wrap topbar-inner">
      <a class="brand" href="index.html">
        <span class="brand-mark" aria-hidden="true"></span>
        <span>Auro-Blood</span>
      </a>
      <nav class="nav-links" aria-label="Primary">
        <a href="#features" data-i18n="nav_arch">Architecture</a>
        <a href="#benchmarks" data-i18n="nav_bench">Benchmarks</a>
        <a href="#quickstart" data-i18n="nav_quick">Quickstart</a>
        <a href="docs/index.html" data-i18n="nav_docs">Docs</a>
      </nav>
      <div class="nav-tools">
        <button type="button" id="theme-toggle" class="theme-btn" aria-label="Theme: Auto" title="Switch theme (Auto / Light / Dark)">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><circle cx="8" cy="8" r="5.5"/><path d="M8 2.5a5.5 5.5 0 0 1 0 11z" fill="currentColor" stroke="none"/></svg>
          <span id="theme-label">Auto</span>
        </button>
        <select id="lang-select" class="lang-select" aria-label="Language">
          <option value="en">English</option>
          <option value="pt-BR">Portugu&ecirc;s (BR)</option>
          <option value="es">Espa&ntilde;ol</option>
          <option value="zh">&#20013;&#25991;</option>
          <option value="ja">&#26085;&#26412;&#35486;</option>
          <option value="fr">Fran&ccedil;ais</option>
          <option value="de">Deutsch</option>
        </select>
        <a class="nav-cta" href="{REPO_URL}">GitHub</a>
      </div>
    </div>
  </header>

  <main class="wrap">
    <section class="hero">
      <h1 data-i18n="hero_h1">Native desktop apps. Zero webview.</h1>
      <p class="hero-sub" data-i18n="hero_sub">
        Build fast GPU desktop apps in Blood with instant view-level hot reload and relocatable Linux bundles.
      </p>
      <div class="hero-actions">
        <a class="btn-primary" href="#quickstart" data-i18n="cta_start">Start in 30 seconds</a>
        <a class="btn-secondary" href="docs/index.html" data-i18n="cta_roadmap">Open Docs</a>
      </div>
      <div class="hero-meta">
        <span>Blood 0.0.28</span>
        <span>MIT OR Apache-2.0</span>
        <span data-i18n="meta_status">Phases 0&ndash;4 complete</span>
        <span data-i18n="meta_origin">Made in Brazil</span>
      </div>

      <div class="stage-wrap">
        <div class="stage" aria-label="Interactive view-level hot reload demonstration">
          <div class="stage-bar">
            <span class="stage-title">auro dev &mdash; generated scaffold</span>
            <div class="seg" role="group" aria-label="Dylib generation switcher">
              <button type="button" id="btn-gen1" aria-pressed="true" data-i18n="seg_g1">Gen 1</button>
              <button type="button" id="btn-gen2" aria-pressed="false" data-i18n="seg_g2">Gen 2 (Hot Edit)</button>
            </div>
          </div>
          <div class="stage-body">
            <pre class="stage-code" id="stage-code"><span class="tok-cm">// view/lib.blood &mdash; compiled with --emit dylib</span>
<span class="tok-kw">@export</span>(<span class="tok-str">"step_view"</span>)
<span class="tok-kw">pub fn</span> <span class="tok-fn">step_view</span>(handle: u64) -&gt; u64 {{
  <span class="tok-kw">match</span> std.hot.<span class="tok-fn">try_with_box_mut</span>&lt;Session, u64&gt;(handle, |<span class="tok-kw">mut</span> s| {{
    ui.kit.<span class="tok-fn">button</span>(<span class="tok-kw">mut</span> s.v, <span class="tok-str">"inc"</span>, <span class="tok-str">"Increment"</span>, .Primary, .Dark, .Inc)
    <span class="tok-num">1u64</span>
  }}) {{ .Some(ok) =&gt; ok, .None =&gt; <span class="tok-num">0u64</span> }}
}}</pre>
            <div class="stage-preview">
              <div class="preview-head">
                <span class="preview-title" data-i18n="stage_win">Hot UI Window</span>
                <span class="pill-live" id="preview-gen">gen=1 &middot; applied</span>
              </div>
              <div class="preview-card">
                <div class="preview-count" id="preview-count">Count: 1</div>
                <div class="preview-note" id="preview-note">State lives in the host process.</div>
                <div class="preview-controls">
                  <button type="button" class="preview-btn" id="btn-inc" data-i18n="btn_inc">Increment</button>
                  <button type="button" class="preview-btn preview-btn-alt" id="btn-boost" hidden data-i18n="btn_boost">+10 Boost</button>
                </div>
              </div>
              <div class="preview-hint" data-i18n="stage_hint">
                Click Increment, then switch to Gen 2: the layout updates without losing state.
              </div>
            </div>
          </div>
          <div class="stage-trace">
            <span id="trace-json"><strong>trace</strong> {{&quot;generation&quot;:1,&quot;outcome&quot;:&quot;applied&quot;,&quot;build_ms&quot;:693,&quot;swap_ms&quot;:1,&quot;total_ms&quot;:694}}</span>
            <span>.rodata safe &middot; zero dlclose</span>
          </div>
        </div>
      </div>
    </section>

    <section id="features">
      <div class="sec-head">
        <h2 data-i18n="feat_h2">Native speed. Instant iteration.</h2>
        <p data-i18n="feat_p">No Chromium, no CSS engine, and no fork of pkg/ui. Just Blood&rsquo;s native GPU toolkit with the app shell you need.</p>
      </div>
      <div class="bento">
        <div class="tile tile-wide">
          <div>
            <h3 data-i18n="t1_h">View-level hot reload</h3>
            <p data-i18n="t1_p">Edit live UI widgets and layouts in place. Schema changes fall back cleanly to a versioned snapshot restart.</p>
          </div>
          <div class="tile-metric">693 ms<small data-i18n="t1_m">warm view reload on Linux</small></div>
        </div>
        <div class="tile tile-narrow">
          <div>
            <h3 data-i18n="t2_h">Relocatable bundles</h3>
            <p data-i18n="t2_p">Outputs an AppDir, $ORIGIN rpath, .tar.gz archive, and native BLAKE3 checksum in one command.</p>
          </div>
          <div class="tile-code">auro bundle . --name log-viewer --wgpu</div>
        </div>
        <div class="tile tile-half">
          <div>
            <h3 data-i18n="t3_h">Desktop parity</h3>
            <p data-i18n="t3_p">File dialogs, notifications, keychain, autostart, and single-instance locks with pure Memory test doubles.</p>
          </div>
          <div class="tile-code">caps: [.Fs, .Process] &middot; pure Blood &middot; 0 C FFI</div>
        </div>
        <div class="tile tile-half">
          <div>
            <h3 data-i18n="t4_h">4-tier regression CI</h3>
            <p data-i18n="t4_p">Every commit runs check, lint, --guard, 64-seed fuzzing, --asan, 4-gen .so swap, and clean-PATH bundle E2E.</p>
          </div>
          <div class="tile-code">REG-001 .. REG-063 &middot; append-only lock</div>
        </div>
      </div>
    </section>

    <section id="benchmarks">
      <div class="sec-head">
        <h2 data-i18n="bench_h2">Measured on real hardware.</h2>
        <p data-i18n="bench_p">Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1).</p>
      </div>
      <div class="bench-panel">
        <div class="bench-grid">
          <div class="bench-group">
            <h3 data-i18n="bench_ram">Idle RAM (480&times;320 window, PSS &mdash; lower is better)</h3>
            <div class="bar-row is-auro">
              <span class="bar-label">Auro-Blood</span>
              <span class="bar-track"><span class="bar-fill" style="width:28.3%"></span></span>
              <span class="bar-val">89 MB</span>
            </div>
            <div class="bar-row">
              <span class="bar-label">Auro (Rust)</span>
              <span class="bar-track"><span class="bar-fill" style="width:31.4%"></span></span>
              <span class="bar-val">99 MB</span>
            </div>
            <div class="bar-row">
              <span class="bar-label">Electron</span>
              <span class="bar-track"><span class="bar-fill" style="width:92.4%"></span></span>
              <span class="bar-val">291 MB</span>
            </div>
            <div class="bar-row">
              <span class="bar-label">Tauri</span>
              <span class="bar-track"><span class="bar-fill" style="width:100%"></span></span>
              <span class="bar-val">315 MB</span>
            </div>
          </div>
          <div class="bench-group">
            <h3 data-i18n="bench_size">Uncompressed Linux payload (lower is better)</h3>
            <div class="bar-row">
              <span class="bar-label">Tauri</span>
              <span class="bar-track"><span class="bar-fill" style="width:2.4%"></span></span>
              <span class="bar-val">6.7 MB</span>
            </div>
            <div class="bar-row is-auro">
              <span class="bar-label">Auro-Blood</span>
              <span class="bar-track"><span class="bar-fill" style="width:3.9%"></span></span>
              <span class="bar-val">10.7 MB</span>
            </div>
            <div class="bar-row">
              <span class="bar-label">Auro (Rust)</span>
              <span class="bar-track"><span class="bar-fill" style="width:5.4%"></span></span>
              <span class="bar-val">14.9 MB</span>
            </div>
            <div class="bar-row">
              <span class="bar-label">Electron</span>
              <span class="bar-track"><span class="bar-fill" style="width:100%"></span></span>
              <span class="bar-val">274 MB</span>
            </div>
          </div>
        </div>
        <p class="bench-footnote">
          <span data-i18n="bench_foot">Warm typecheck: 79 ms &middot; Logic reload: 196&ndash;231 ms &middot; View reload: 693 ms.</span>
          <a href="https://github.com/pdl-clay/auro#why" data-i18n="bench_src">Auro baseline</a>.
        </p>
      </div>
    </section>

    <section id="quickstart">
      <div class="sec-head">
        <h2 data-i18n="quick_h2">Start in 30 seconds.</h2>
        <p data-i18n="quick_p">Requires Blood 0.0.28. Run doctor --setup-gpu once on Linux to install wgpu-native v29 automatically.</p>
      </div>
      <div class="quick">
        <pre id="quick-cmd">git clone {REPO_URL}
cd auro-blood
blood run auro_cli.main -- doctor --setup-gpu
blood run auro_cli.main -- new demo
blood run auro_cli.main -- dev demo --watch</pre>
        <button type="button" class="copy-btn" id="btn-copy" data-i18n="btn_copy">Copy commands</button>
      </div>
    </section>

    <section id="docs">
      <div class="sec-head">
        <h2 data-i18n="docs_h2">Docs &amp; AI endpoints.</h2>
        <p data-i18n="docs_p">Human guides in English and PT-BR, plus machine-readable endpoints for coding agents.</p>
      </div>
      <div class="dir-grid">
        <div class="dir-col">
          <h3 data-i18n="docs_col1">Documentation</h3>
          <ul class="link-list">
            <li><a href="docs/index.html"><span class="link-title" data-label-en="Documentation Portal" data-label-pt="Portal de Documenta&ccedil;&atilde;o">Documentation Portal</span><span class="link-desc" data-i18n="d_en">Searchable guides &middot; synced from GitHub</span></a></li>
            <li><a href="docs/overview.html" data-href-en="docs/overview.html" data-href-pt="docs/overview-pt-br.html"><span class="link-title" data-label-en="Overview (README)" data-label-pt="Vis&atilde;o Geral (Portugu&ecirc;s BR)">Overview (README)</span><span class="link-desc" data-i18n="d_pt">Architecture &amp; measured baseline</span></a></li>
            <li><a href="docs/roadmap.html" data-href-en="docs/roadmap.html" data-href-pt="docs/roadmap-pt-br.html"><span class="link-title" data-label-en="Roadmap (Phases 0&ndash;5)" data-label-pt="Roadmap (Fases 0&ndash;5)">Roadmap (Phases 0&ndash;5)</span><span class="link-desc" data-i18n="d_road">Exit criteria</span></a></li>
            <li><a href="docs/hot-reload.html"><span class="link-title" data-label-en="Hot Reload Architecture" data-label-pt="Arquitetura de Hot Reload">Hot Reload Architecture</span><span class="link-desc" data-i18n="d_hot">ABI guard &amp; .rodata safety</span></a></li>
            <li><a href="docs/platform-support.html"><span class="link-title" data-label-en="Platform Support Matrix" data-label-pt="Suporte a Plataformas">Platform Support Matrix</span><span class="link-desc" data-i18n="d_plat">Linux, macOS &amp; Windows</span></a></li>
          </ul>
        </div>
        <div class="dir-col">
          <h3 data-i18n="docs_col2">AI &amp; Coding Agent Index</h3>
          <ul class="link-list">
            <li><a href="llms.txt"><code>/llms.txt</code><span class="link-desc" data-i18n="a_llms">Structured Markdown index</span></a></li>
            <li><a href="llms-full.txt"><code>/llms-full.txt</code><span class="link-desc" data-i18n="a_full">Complete docs in one file</span></a></li>
            <li><a href="AGENTS.md"><code>/AGENTS.md</code><span class="link-desc" data-i18n="a_agents">Engineering invariants</span></a></li>
            <li><a href="CHANGELOG.md"><code>/CHANGELOG.md</code><span class="link-desc" data-i18n="a_ch">Release history</span></a></li>
            <li><a href="sitemap.xml"><code>/sitemap.xml</code><span class="link-desc">sitemap &middot; robots.txt</span></a></li>
          </ul>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="wrap footer-inner">
      <span data-i18n="foot_left">Brazilian open-source project &middot; Dual-licensed MIT OR Apache-2.0.</span>
      <span><span data-i18n="foot_sister">Sister project to</span> <a href="https://github.com/pdl-clay/auro">pdl-clay/auro</a> &middot; <a href="robots.txt">robots.txt</a></span>
    </div>
  </footer>

  <script>
    (function () {{
      const I18N = {{
        "en": {{
          nav_arch: "Architecture", nav_bench: "Benchmarks", nav_quick: "Quickstart", nav_docs: "Docs",
          hero_h1: "Native desktop apps. Zero webview.",
          hero_sub: "Build fast GPU desktop apps in Blood with instant view-level hot reload and relocatable Linux bundles.",
          cta_start: "Start in 30 seconds", cta_roadmap: "Open Docs",
          meta_status: "Phases 0\u20134 complete", meta_origin: "Made in Brazil",
          seg_g1: "Gen 1", seg_g2: "Gen 2 (Hot Edit)", stage_win: "Hot UI Window",
          btn_inc: "Increment", btn_boost: "+10 Boost",
          stage_hint: "Click Increment, then switch to Gen 2: the layout updates without losing state.",
          note_g1: "State lives in the host process.",
          note_g2: "New widget loaded in-process. State preserved.",
          count_prefix: "Count: ",
          feat_h2: "Native speed. Instant iteration.",
          feat_p: "No Chromium, no CSS engine, and no fork of pkg/ui. Just Blood's native GPU toolkit with the app shell you need.",
          t1_h: "View-level hot reload", t1_p: "Edit live UI widgets and layouts in place. Schema changes fall back cleanly to a versioned snapshot restart.", t1_m: "warm view reload on Linux",
          t2_h: "Relocatable bundles", t2_p: "Outputs an AppDir, $ORIGIN rpath, .tar.gz archive, and native BLAKE3 checksum in one command.",
          t3_h: "Desktop parity", t3_p: "File dialogs, notifications, keychain, autostart, and single-instance locks with pure Memory test doubles.",
          t4_h: "4-tier regression CI", t4_p: "Every commit runs check, lint, --guard, 64-seed fuzzing, --asan, 4-gen .so swap, and clean-PATH bundle E2E.",
          bench_h2: "Measured on real hardware.", bench_p: "Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1).",
          bench_ram: "Idle RAM (480\u00d7320 window, PSS \u2014 lower is better)", bench_size: "Uncompressed Linux payload (lower is better)",
          bench_foot: "Warm typecheck: 79 ms \u00b7 Logic reload: 196\u2013231 ms \u00b7 View reload: 693 ms.", bench_src: "Auro baseline",
          quick_h2: "Start in 30 seconds.", quick_p: "Requires Blood 0.0.28. Run doctor --setup-gpu once on Linux to install wgpu-native v29 automatically.",
          btn_copy: "Copy commands", btn_copied: "Copied", btn_copy_err: "Copy failed",
          docs_h2: "Docs & AI endpoints.", docs_p: "Human guides in English and PT-BR, plus machine-readable endpoints for coding agents.",
          docs_col1: "Documentation", docs_col2: "AI & Coding Agent Index",
          d_en: "Searchable guides \u00b7 synced from GitHub", d_pt: "Architecture & measured baseline", d_road: "Exit criteria", d_hot: "ABI guard & .rodata safety", d_plat: "Linux, macOS & Windows",
          a_llms: "Structured Markdown index", a_full: "Complete docs in one file", a_agents: "Engineering invariants", a_ch: "Release history",
          foot_left: "Brazilian open-source project \u00b7 Dual-licensed MIT OR Apache-2.0.", foot_sister: "Sister project to"
        }},
        "pt-BR": {{
          nav_arch: "Arquitetura", nav_bench: "Benchmarks", nav_quick: "In\u00edcio R\u00e1pido", nav_docs: "Docs & IA",
          hero_h1: "Apps desktop nativos. Zero webview.",
          hero_sub: "Crie apps desktop em GPU com Blood, hot reload real na view e pacotes Linux realoc\u00e1veis.",
          cta_start: "Come\u00e7ar em 30 segundos", cta_roadmap: "Abrir Docs",
          meta_status: "Fases 0\u20134 conclu\u00eddas", meta_origin: "Feito no Brasil",
          seg_g1: "Gen 1", seg_g2: "Gen 2 (Hot Edit)", stage_win: "Janela Hot UI",
          btn_inc: "Incrementar", btn_boost: "+10 Boost",
          stage_hint: "Clique em Incrementar e mude para Gen 2: o layout atualiza sem perder o estado.",
          note_g1: "O estado vive no processo host.",
          note_g2: "Novo widget carregado no processo. Estado preservado.",
          count_prefix: "Contador: ",
          feat_h2: "Velocidade nativa. Itera\u00e7\u00e3o instant\u00e2nea.",
          feat_p: "Sem Chromium, sem CSS e sem fork do pkg/ui. Apenas a UI nativa em GPU do Blood com a casca de app que faltava.",
          t1_h: "Hot reload na view", t1_p: "Edite widgets e layouts ao vivo sem fechar a janela. Mudan\u00e7as de schema reiniciam restaurando snapshot JSON.", t1_m: "reload warm de view no Linux",
          t2_h: "Pacotes realoc\u00e1veis", t2_p: "Gera AppDir, rpath $ORIGIN, arquivo .tar.gz e checksum BLAKE3 nativo em um comando.",
          t3_h: "Paridade de desktop", t3_p: "Di\u00e1logos de arquivo, notifica\u00e7\u00f5es, keychain, autostart e trava single-instance com dubl\u00eas Memory.",
          t4_h: "CI anti-regress\u00e3o em 4 tiers", t4_p: "Todo commit roda check, lint, --guard, fuzzing de 64 seeds, --asan, swap de 4 gera\u00e7\u00f5es .so e bundle E2E.",
          bench_h2: "Medido em hardware real.", bench_p: "Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1).",
          bench_ram: "RAM em repouso (janela 480\u00d7320, PSS \u2014 menor \u00e9 melhor)", bench_size: "Payload Linux n\u00e3o comprimido (menor \u00e9 melhor)",
          bench_foot: "Typecheck warm: 79 ms \u00b7 Reload l\u00f3gica: 196\u2013231 ms \u00b7 Reload view: 693 ms.", bench_src: "Baseline do Auro",
          quick_h2: "Comece em 30 segundos.", quick_p: "Requer Blood 0.0.28. Rode doctor --setup-gpu uma vez no Linux para instalar o wgpu-native v29 automaticamente.",
          btn_copy: "Copiar comandos", btn_copied: "Copiado", btn_copy_err: "Erro ao copiar",
          docs_h2: "Documenta\u00e7\u00e3o & IA.", docs_p: "Guias humanos em Portugu\u00eas e Ingl\u00eas, al\u00e9m de endpoints estruturados para agentes de c\u00f3digo.",
          docs_col1: "Documenta\u00e7\u00e3o", docs_col2: "\u00cdndice para IA & Agentes",
          d_en: "Vis\u00e3o geral e baseline", d_pt: "Documenta\u00e7\u00e3o em Portugu\u00eas", d_road: "Crit\u00e9rios de sa\u00edda", d_hot: "Guarda ABI e seguran\u00e7a .rodata", d_plat: "Linux, macOS e Windows",
          a_llms: "\u00cdndice Markdown estruturado", a_full: "Docs completas em 1 arquivo", a_agents: "Invariantes de engenharia", a_ch: "Hist\u00f3rico de vers\u00f5es",
          foot_left: "Projeto brasileiro open-source \u00b7 Licen\u00e7a dupla MIT OU Apache-2.0.", foot_sister: "Projeto irm\u00e3o de"
        }},
        "es": {{
          nav_arch: "Arquitectura", nav_bench: "Benchmarks", nav_quick: "Inicio R\u00e1pido", nav_docs: "Docs & IA",
          hero_h1: "Apps de escritorio nativas. Cero webview.",
          hero_sub: "Crea apps de escritorio en GPU con Blood, hot reload real en la vista y paquetes Linux reubicables.",
          cta_start: "Empezar en 30 segundos", cta_roadmap: "Abrir Docs",
          meta_status: "Fases 0\u20134 completadas", meta_origin: "Hecho en Brasil",
          seg_g1: "Gen 1", seg_g2: "Gen 2 (Hot Edit)", stage_win: "Ventana Hot UI",
          btn_inc: "Incrementar", btn_boost: "+10 Boost",
          stage_hint: "Haz clic en Incrementar y cambia a Gen 2: el dise\u00f1o se actualiza sin perder el estado.",
          note_g1: "El estado vive en el proceso host.",
          note_g2: "Nuevo widget cargado en el proceso. Estado conservado.",
          count_prefix: "Contador: ",
          feat_h2: "Velocidad nativa. Iteraci\u00f3n instant\u00e1nea.",
          feat_p: "Sin Chromium, sin motor CSS y sin fork de pkg/ui. Solo la UI nativa en GPU de Blood con la capa de app que necesitas.",
          t1_h: "Hot reload en la vista", t1_p: "Edita widgets y dise\u00f1os en vivo sin cerrar la ventana. Los cambios de esquema reinician con snapshot JSON.", t1_m: "recarga warm en Linux",
          t2_h: "Paquetes reubicables", t2_p: "Genera AppDir, rpath $ORIGIN, archivo .tar.gz y checksum BLAKE3 nativo en un comando.",
          t3_h: "Paridad de escritorio", t3_p: "Di\u00e1logos de archivo, notificaciones, llavero, inicio autom\u00e1tico y bloqueo de instancia \u00fanica.",
          t4_h: "CI anti-regresi\u00f3n de 4 niveles", t4_p: "Cada commit ejecuta check, lint, --guard, fuzzing de 64 semillas, --asan, swap .so y bundle E2E.",
          bench_h2: "Medido en hardware real.", bench_p: "Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1).",
          bench_ram: "RAM en reposo (ventana 480\u00d7320, PSS \u2014 menor es mejor)", bench_size: "Peso sin comprimir en Linux (menor es mejor)",
          bench_foot: "Typecheck warm: 79 ms \u00b7 Recarga l\u00f3gica: 196\u2013231 ms \u00b7 Recarga vista: 693 ms.", bench_src: "Baseline de Auro",
          quick_h2: "Empieza en 30 segundos.", quick_p: "Requiere Blood 0.0.28. Ejecuta doctor --setup-gpu una vez en Linux para instalar wgpu-native v29.",
          btn_copy: "Copiar comandos", btn_copied: "Copiado", btn_copy_err: "Error al copiar",
          docs_h2: "Docs y endpoints de IA.", docs_p: "Gu\u00edas en ingl\u00e9s y portugu\u00e9s, m\u00e1s endpoints estructurados para agentes de c\u00f3digo.",
          docs_col1: "Documentaci\u00f3n", docs_col2: "\u00cdndice para IA y Agentes",
          d_en: "Resumen y baseline", d_pt: "Docs en portugu\u00e9s BR", d_road: "Criterios de salida", d_hot: "Guarda ABI y seguridad .rodata", d_plat: "Linux, macOS y Windows",
          a_llms: "\u00cdndice Markdown estructurado", a_full: "Docs completas en 1 archivo", a_agents: "Invariantes de ingenier\u00eda", a_ch: "Historial de versiones",
          foot_left: "Proyecto brasile\u00f1o open-source \u00b7 Doble licencia MIT O Apache-2.0.", foot_sister: "Proyecto hermano de"
        }},
        "zh": {{
          nav_arch: "\u67b6\u6784", nav_bench: "\u57fa\u51c6\u6d4b\u8bd5", nav_quick: "\u5feb\u901f\u5f00\u59cb", nav_docs: "\u6587\u6863\u4e0e AI",
          hero_h1: "\u539f\u751f\u684c\u9762\u5e94\u7528\uff0c\u96f6 WebView\u3002",
          hero_sub: "\u4f7f\u7528 Blood \u539f\u751f GPU UI \u6784\u5efa\u9ad8\u6027\u80fd\u684c\u9762\u5e94\u7528\uff0c\u652f\u6301\u89c6\u56fe\u7ea7\u70ed\u91cd\u8f7d\u4e0e\u53ef\u91cd\u5b9a\u4f4d Linux \u6253\u5305\u3002",
          cta_start: "30 \u79d2\u5feb\u901f\u4e0a\u624b", cta_roadmap: "\u67e5\u770b\u6587\u6863",
          meta_status: "\u9636\u6bb5 0\u20134 \u5df2\u5b8c\u6210", meta_origin: "\u5df4\u897f\u5f00\u6e90\u9879\u76ee",
          seg_g1: "\u7b2c 1 \u4ee3", seg_g2: "\u7b2c 2 \u4ee3 (\u70ed\u66f4\u65b0)", stage_win: "Hot UI \u7a97\u53e3",
          btn_inc: "\u9012\u589e", btn_boost: "+10 \u52a0\u901f",
          stage_hint: "\u70b9\u51fb\u9012\u589e\uff0c\u7136\u540e\u5207\u6362\u5230\u7b2c 2 \u4ee3\uff1a\u5e03\u5c40\u5373\u65f6\u66f4\u65b0\u4e14\u72b6\u6001\u4e0d\u4e22\u5931\u3002",
          note_g1: "\u72b6\u6001\u4fdd\u5b58\u5728\u5bbf\u4e3b\u8fdb\u7a0b\u4e2d\u3002",
          note_g2: "\u65b0\u7ec4\u4ef6\u5df2\u8fdb\u7a0b\u5185\u52a0\u8f7d\uff0c\u8ba1\u6570\u72b6\u6001\u5df2\u4fdd\u7559\u3002",
          count_prefix: "\u8ba1\u6570: ",
          feat_h2: "\u539f\u751f\u901f\u5ea6\uff0c\u77ac\u65f6\u8fed\u4ee3\u3002",
          feat_p: "\u65e0 Chromium\u3001\u65e0 CSS \u5f15\u64ce\uff0c\u4e5f\u4e0d fork pkg/ui\u3002\u76f4\u63a5\u57fa\u4e8e Blood \u539f\u751f GPU \u5de5\u5177\u5305\u6784\u5efa\u5e94\u7528\u6846\u67b6\u3002",
          t1_h: "\u89c6\u56fe\u7ea7\u70ed\u91cd\u8f7d", t1_p: "\u5728\u7a97\u53e3\u8fd0\u884c\u65f6\u5b9e\u65f6\u4fee\u6539 UI \u5e03\u5c40\uff1b\u7ed3\u6784\u53d8\u66f4\u65f6\u81ea\u52a8\u5feb\u7167\u91cd\u542f\u3002", t1_m: "Linux \u70ed\u91cd\u8f7d\u5ef6\u8fdf",
          t2_h: "\u53ef\u91cd\u5b9a\u4f4d\u6253\u5305", t2_p: "\u4e00\u6761\u547d\u4ee4\u751f\u6210 AppDir\u3001$ORIGIN rpath\u3001.tar.gz \u4e0e\u539f\u751f BLAKE3 \u6821\u9a8c\u3002",
          t3_h: "\u684c\u9762\u539f\u751f\u80fd\u529b", t3_p: "\u6587\u4ef6\u5bf9\u8bdd\u6846\u3001\u901a\u77e5\u3001\u5bc6\u94a5\u4e32\u3001\u5f00\u673a\u81ea\u542f\u4e0e\u5355\u5b9e\u4f8b\u9501\uff0c\u5185\u7f6e\u7eaf\u5185\u5b58\u6d4b\u8bd5\u66ff\u8eab\u3002",
          t4_h: "4 \u5c42\u9632\u56de\u5f52 CI", t4_p: "\u6bcf\u6b21\u63d0\u4ea4\u8fd0\u884c check\u3001lint\u3001--guard\u300164 \u79cd\u5b50\u6a21\u7cca\u6d4b\u8bd5\u3001--asan \u4e0e E2E\u3002",
          bench_h2: "\u771f\u5b9e\u786c\u4ef6\u5b9e\u6d4b\u3002", bench_p: "Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1)\u3002",
          bench_ram: "\u7a7a\u95f2\u5185\u5b58 (480\u00d7320 \u7a97\u53e3, PSS \u2014 \u8d8a\u4f4e\u8d8a\u597d)", bench_size: "Linux \u672a\u538b\u7f29\u4f53\u79ef (\u8d8a\u4f4e\u8d8a\u597d)",
          bench_foot: "\u70ed\u7c7b\u578b\u68c0\u67e5: 79 ms \u00b7 \u903b\u8f91\u91cd\u8f7d: 196\u2013231 ms \u00b7 \u89c6\u56fe\u91cd\u8f7d: 693 ms\u3002", bench_src: "Auro \u57fa\u51c6",
          quick_h2: "30 \u79d2\u5f00\u59cb\u3002", quick_p: "\u9700\u8981 Blood 0.0.28\u3002\u5728 Linux \u4e0a\u8fd0\u884c\u4e00\u6b21 doctor --setup-gpu \u5373\u53ef\u81ea\u52a8\u5b89\u88c5 wgpu-native v29\u3002",
          btn_copy: "\u590d\u5236\u547d\u4ee4", btn_copied: "\u5df2\u590d\u5236", btn_copy_err: "\u590d\u5236\u5931\u8d25",
          docs_h2: "\u6587\u6863\u4e0e AI \u7aef\u70b9\u3002", docs_p: "\u63d0\u4f9b\u82f1\u8bed\u4e0e\u5df4\u897f\u8461\u8bed\u6587\u6863\uff0c\u4ee5\u53ca\u9762\u5411 AI \u7f16\u7a0b\u4ee3\u7406\u7684\u7ed3\u6784\u5316\u7d22\u5f15\u3002",
          docs_col1: "\u6587\u6863", docs_col2: "AI \u4e0e\u4ee3\u7406\u7d22\u5f15",
          d_en: "\u6982\u89c8\u4e0e\u57fa\u51c6", d_pt: "\u5df4\u897f\u8461\u8bed\u6587\u6863", d_road: "\u9636\u6bb5\u9a8c\u6536\u6807\u51c6", d_hot: "ABI \u68c0\u67e5\u4e0e .rodata \u5b89\u5168", d_plat: "Linux\u3001macOS \u4e0e Windows",
          a_llms: "\u7ed3\u6784\u5316 Markdown \u7d22\u5f15", a_full: "\u5355\u6587\u4ef6\u5b8c\u6574\u6587\u6863", a_agents: "\u5de5\u7a0b\u4e0d\u53d8\u91cf\u89c4\u8303", a_ch: "\u7248\u672c\u53d8\u66f4\u8bb0\u5f55",
          foot_left: "\u5df4\u897f\u5f00\u6e90\u9879\u76ee \u00b7 MIT \u6216 Apache-2.0 \u53cc\u8bb8\u53ef\u3002", foot_sister: "\u59d0\u59b9\u9879\u76ee"
        }},
        "ja": {{
          nav_arch: "\u30a2\u30fc\u30ad\u30c6\u30af\u30c1\u30e3", nav_bench: "\u30d9\u30f3\u30c1\u30de\u30fc\u30af", nav_quick: "\u30af\u30a4\u30c3\u30af\u30b9\u30bf\u30fc\u30c8", nav_docs: "\u30c9\u30ad\u30e5\u30e1\u30f3\u30c8 & AI",
          hero_h1: "\u30cd\u30a4\u30c6\u30a3\u30d6\u30c7\u30b9\u30af\u30c8\u30c3\u30d7\u3002WebView \u30bc\u30ed\u3002",
          hero_sub: "Blood \u306e GPU UI \u3067\u9ad8\u901f\u306a\u30c7\u30b9\u30af\u30c8\u30c3\u30d7\u30a2\u30d7\u30ea\u3092\u69cb\u7bc9\u3002\u30d3\u30e5\u30fc\u5358\u4f4d\u306e\u30db\u30c3\u30c8\u30ea\u30ed\u30fc\u30c9\u3068 Linux \u30d0\u30f3\u30c9\u30eb\u5bfe\u5fdc\u3002",
          cta_start: "30\u79d2\u3067\u59cb\u3081\u308b", cta_roadmap: "\u30c9\u30ad\u30e5\u30e1\u30f3\u30c8\u3092\u898b\u308b",
          meta_status: "Phase 0\u20134 \u5b8c\u4e86", meta_origin: "\u30d6\u30e9\u30b8\u30eb\u767a OSS",
          seg_g1: "Gen 1", seg_g2: "Gen 2 (\u30db\u30c3\u30c8\u7de8\u96c6)", stage_win: "Hot UI \u30a6\u30a3\u30f3\u30c9\u30a6",
          btn_inc: "\u30ab\u30a6\u30f3\u30c8+1", btn_boost: "+10 \u30d6\u30fc\u30b9\u30c8",
          stage_hint: "\u30ab\u30a6\u30f3\u30c8\u3092\u5897\u3084\u3057\u3066 Gen 2 \u3078\u5207\u308a\u66ff\u3048\u308b\u3068\u3001\u72b6\u614b\u3092\u4fdd\u3063\u305f\u307e\u307e UI \u304c\u66f4\u65b0\u3055\u308c\u307e\u3059\u3002",
          note_g1: "\u72b6\u614b\u306f\u30db\u30b9\u30c8\u30d7\u30ed\u30bb\u30b9\u306b\u4fdd\u6301\u3055\u308c\u307e\u3059\u3002",
          note_g2: "\u65b0\u30a6\u30a3\u30b8\u30a7\u30c3\u30c8\u3092\u540c\u4e00\u30d7\u30ed\u30bb\u30b9\u3067\u8aad\u307f\u8fbc\u307f\u6e08\u307f\u3002",
          count_prefix: "\u30ab\u30a6\u30f3\u30c8: ",
          feat_h2: "\u30cd\u30a4\u30c6\u30a3\u30d6\u306e\u901f\u3055\u3068\u5373\u6642\u53cd\u6620\u3002",
          feat_p: "Chromium \u3082 CSS \u30a8\u30f3\u30b8\u30f3\u3082 pkg/ui \u306e\u30d5\u30a9\u30fc\u30af\u3082\u4e0d\u8981\u3002",
          t1_h: "\u30d3\u30e5\u30fc\u5358\u4f4d\u30db\u30c3\u30c8\u30ea\u30ed\u30fc\u30c9", t1_p: "\u30a6\u30a3\u30f3\u30c9\u30a6\u3092\u958b\u3044\u305f\u307e\u307e UI \u3092\u66f4\u65b0\u3002\u30b9\u30ad\u30fc\u30de\u5909\u66f4\u6642\u306f\u30b9\u30ca\u30c3\u30d7\u30b7\u30e7\u30c3\u30c8\u3067\u5fa9\u5143\u3002", t1_m: "Linux \u30a6\u30a9\u30fc\u30e0\u30ea\u30ed\u30fc\u30c9",
          t2_h: "\u30ea\u30ed\u30b1\u30fc\u30bf\u30d6\u30eb\u30d0\u30f3\u30c9\u30eb", t2_p: "AppDir\u3001$ORIGIN rpath\u3001.tar.gz\u3001BLAKE3 \u30c1\u30a7\u30c3\u30af\u30b5\u30e0\u3092 1 \u30b3\u30de\u30f3\u30c9\u3067\u751f\u6210\u3002",
          t3_h: "\u30c7\u30b9\u30af\u30c8\u30c3\u30d7\u7d71\u5408", t3_p: "\u30d5\u30a1\u30a4\u30eb\u30c0\u30a4\u30a2\u30ed\u30b0\u3001\u901a\u77e5\u3001\u30ad\u30fc\u30c1\u30a7\u30fc\u30f3\u3001\u81ea\u52d5\u8d77\u52d5\u3001\u5358\u4e00\u30a4\u30f3\u30b9\u30bf\u30f3\u30b9\u30ed\u30c3\u30af\u3002",
          t4_h: "4 \u5c64\u56de\u5e30\u9632\u6b62 CI", t4_p: "check\u3001lint\u3001--guard\u300164 \u30b7\u30fc\u30c9\u30d5\u30a1\u30ba\u3001--asan\u3001E2E \u3092\u5168\u30b3\u30df\u30c3\u30c8\u3067\u5b9f\u884c\u3002",
          bench_h2: "\u5b9f\u6a5f\u3067\u306e\u5b9f\u6e2c\u5024\u3002", bench_p: "Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1).",
          bench_ram: "\u30a2\u30a4\u30c9\u30eb RAM (480\u00d7320, PSS \u2014 \u4f4e\u3044\u307b\u3069\u826f\u3044)", bench_size: "Linux \u975e\u5727\u7e2e\u30b5\u30a4\u30ba (\u4f4e\u3044\u307b\u3069\u826f\u3044)",
          bench_foot: "\u578b\u30c1\u30a7\u30c3\u30af: 79 ms \u00b7 \u30ed\u30b8\u30c3\u30af\u30ea\u30ed\u30fc\u30c9: 196\u2013231 ms \u00b7 \u30d3\u30e5\u30fc\u30ea\u30ed\u30fc\u30c9: 693 ms.", bench_src: "Auro \u30d9\u30fc\u30b9\u30e9\u30a4\u30f3",
          quick_h2: "30\u79d2\u3067\u30b9\u30bf\u30fc\u30c8\u3002", quick_p: "Blood 0.0.28 \u304c\u5fc5\u8981\u3067\u3059\u3002Linux \u3067\u306f doctor --setup-gpu \u3067 wgpu-native v29 \u3092\u81ea\u52d5\u5c0e\u5165\u3002",
          btn_copy: "\u30b3\u30de\u30f3\u30c9\u3092\u30b3\u30d4\u30fc", btn_copied: "\u30b3\u30d4\u30fc\u6e08\u307f", btn_copy_err: "\u30b3\u30d4\u30fc\u5931\u6557",
          docs_h2: "\u30c9\u30ad\u30e5\u30e1\u30f3\u30c8 & AI \u30a8\u30f3\u30c9\u30dd\u30a4\u30f3\u30c8\u3002", docs_p: "\u82f1\u8a9e\u30fb\u30dd\u30eb\u30c8\u30ac\u30eb\u8a9e\u30ac\u30a4\u30c9\u3068 AI \u30a8\u30fc\u30b8\u30a7\u30f3\u30c8\u5411\u3051\u30a4\u30f3\u30c7\u30c3\u30af\u30b9\u3002",
          docs_col1: "\u30c9\u30ad\u30e5\u30e1\u30f3\u30c8", docs_col2: "AI & \u30a8\u30fc\u30b8\u30a7\u30f3\u30c8\u7d22\u5f15",
          d_en: "\u6982\u8981\u3068\u30d9\u30fc\u30b9\u30e9\u30a4\u30f3", d_pt: "\u30dd\u30eb\u30c8\u30ac\u30eb\u8a9e\u7248", d_road: "\u5b8c\u4e86\u6761\u4ef6", d_hot: "ABI \u30ac\u30fc\u30c9\u3068 .rodata \u5b89\u5168\u6027", d_plat: "Linux / macOS / Windows",
          a_llms: "\u69cb\u9020\u5316 Markdown \u7d22\u5f15", a_full: "1 \u30d5\u30a1\u30a4\u30eb\u5168\u6587", a_agents: "\u8a2d\u8a08\u4e0d\u5909\u6761\u4ef6", a_ch: "\u5909\u66f4\u5c65\u6b74",
          foot_left: "\u30d6\u30e9\u30b8\u30eb\u767a\u30aa\u30fc\u30d7\u30f3\u30bd\u30fc\u30b9 \u00b7 MIT OR Apache-2.0.", foot_sister: "\u59c9\u59b9\u30d7\u30ed\u30b8\u30a7\u30af\u30c8:"
        }},
        "fr": {{
          nav_arch: "Architecture", nav_bench: "Benchmarks", nav_quick: "D\u00e9marrage", nav_docs: "Docs & IA",
          hero_h1: "Apps desktop natives. Z\u00e9ro webview.",
          hero_sub: "Cr\u00e9ez des apps GPU rapides en Blood avec hot reload de vue et paquets Linux relocalisables.",
          cta_start: "D\u00e9marrer en 30 s", cta_roadmap: "Ouvrir la doc",
          meta_status: "Phases 0\u20134 termin\u00e9es", meta_origin: "Fait au Br\u00e9sil",
          seg_g1: "Gen 1", seg_g2: "Gen 2 (Hot Edit)", stage_win: "Fen\u00eatre Hot UI",
          btn_inc: "Incr\u00e9menter", btn_boost: "+10 Boost",
          stage_hint: "Cliquez sur Incr\u00e9menter puis passez en Gen 2 : la vue change sans perdre l'\u00e9tat.",
          note_g1: "L'\u00e9tat r\u00e9side dans le processus h\u00f4te.",
          note_g2: "Nouveau widget charg\u00e9 en m\u00e9moire. \u00c9tat conserv\u00e9.",
          count_prefix: "Compteur : ",
          feat_h2: "Vitesse native. It\u00e9ration instantan\u00e9e.",
          feat_p: "Sans Chromium, sans moteur CSS et sans fork de pkg/ui. Juste la couche applicative sur Blood.",
          t1_h: "Hot reload de vue", t1_p: "Modifiez vos widgets en direct. Un changement de sch\u00e9ma red\u00e9marre proprement via snapshot JSON.", t1_m: "rechargement warm Linux",
          t2_h: "Paquets relocalisables", t2_p: "G\u00e9n\u00e8re AppDir, rpath $ORIGIN, archive .tar.gz et empreinte BLAKE3 en une commande.",
          t3_h: "Parit\u00e9 bureau", t3_p: "Dialogues de fichiers, notifications, trousseau, d\u00e9marrage auto et verrou d'instance unique.",
          t4_h: "CI anti-r\u00e9gression 4 niveaux", t4_p: "Chaque commit lance check, lint, --guard, fuzzing 64 graines, --asan et tests E2E.",
          bench_h2: "Mesur\u00e9 sur mat\u00e9riel r\u00e9el.", bench_p: "Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1).",
          bench_ram: "RAM au repos (480\u00d7320, PSS \u2014 plus bas = mieux)", bench_size: "Poids Linux non compress\u00e9 (plus bas = mieux)",
          bench_foot: "Typecheck warm : 79 ms \u00b7 Logique : 196\u2013231 ms \u00b7 Vue : 693 ms.", bench_src: "Baseline Auro",
          quick_h2: "D\u00e9marrez en 30 secondes.", quick_p: "N\u00e9cessite Blood 0.0.28. Lancez doctor --setup-gpu une fois sur Linux pour installer wgpu-native v29.",
          btn_copy: "Copier les commandes", btn_copied: "Copi\u00e9", btn_copy_err: "\u00c9chec de copie",
          docs_h2: "Docs & endpoints IA.", docs_p: "Guides en anglais et portugais, plus des endpoints structur\u00e9s pour agents IA.",
          docs_col1: "Documentation", docs_col2: "Index IA & Agents",
          d_en: "Aper\u00e7u & baseline", d_pt: "Docs en portugais BR", d_road: "Crit\u00e8res de sortie", d_hot: "Garde ABI & s\u00fbret\u00e9 .rodata", d_plat: "Linux, macOS & Windows",
          a_llms: "Index Markdown structur\u00e9", a_full: "Docs compl\u00e8tes en 1 fichier", a_agents: "Invariants d'ing\u00e9nierie", a_ch: "Historique",
          foot_left: "Projet open-source br\u00e9silien \u00b7 Double licence MIT OU Apache-2.0.", foot_sister: "Projet fr\u00e8re de"
        }},
        "de": {{
          nav_arch: "Architektur", nav_bench: "Benchmarks", nav_quick: "Schnellstart", nav_docs: "Docs & KI",
          hero_h1: "Native Desktop-Apps. Kein Webview.",
          hero_sub: "Schnelle GPU-Desktop-Apps in Blood mit echtem View-Hot-Reload und relokierbaren Linux-Bundles.",
          cta_start: "In 30 Sekunden starten", cta_roadmap: "Doku \u00f6ffnen",
          meta_status: "Phasen 0\u20134 abgeschlossen", meta_origin: "Aus Brasilien",
          seg_g1: "Gen 1", seg_g2: "Gen 2 (Hot Edit)", stage_win: "Hot-UI-Fenster",
          btn_inc: "Erh\u00f6hen", btn_boost: "+10 Boost",
          stage_hint: "Klicke auf Erh\u00f6hen und wechsle zu Gen 2: das Layout aktualisiert sich ohne Zustandsverlust.",
          note_g1: "Zustand bleibt im Host-Prozess.",
          note_g2: "Neues Widget im Prozess geladen. Zustand erhalten.",
          count_prefix: "Z\u00e4hler: ",
          feat_h2: "Native Geschwindigkeit. Sofortige Iteration.",
          feat_p: "Kein Chromium, keine CSS-Engine und kein Fork von pkg/ui. Nur die App-Shell auf Bloods GPU-UI.",
          t1_h: "View-Hot-Reload", t1_p: "Bearbeite Live-Widgets im offenen Fenster. Schema-\u00c4nderungen starten sauber per JSON-Snapshot neu.", t1_m: "Warm-Reload unter Linux",
          t2_h: "Relokierbare Bundles", t2_p: "Erzeugt AppDir, $ORIGIN-rpath, .tar.gz-Archiv und BLAKE3-Pr\u00fcfsumme in einem Befehl.",
          t3_h: "Desktop-Parit\u00e4t", t3_p: "Dateidialoge, Benachrichtigungen, Schl\u00fcsselbund, Autostart und Single-Instance-Lock mit Memory-Doubles.",
          t4_h: "4-Stufen-Regressions-CI", t4_p: "Jeder Commit pr\u00fcft check, lint, --guard, 64-Seed-Fuzzing, --asan, .so-Swap und Bundle-E2E.",
          bench_h2: "Auf echter Hardware gemessen.", bench_p: "Linux x86_64 (Wayland/niri, Clang 23.1.7, Blood 0.0.28, wgpu-native v29.0.1.1).",
          bench_ram: "Leerlauf-RAM (480\u00d7320, PSS \u2014 niedriger ist besser)", bench_size: "Unkomprimiertes Linux-Paket (niedriger ist besser)",
          bench_foot: "Warm-Typecheck: 79 ms \u00b7 Logik-Reload: 196\u2013231 ms \u00b7 View-Reload: 693 ms.", bench_src: "Auro-Baseline",
          quick_h2: "In 30 Sekunden starten.", quick_p: "Erfordert Blood 0.0.28. F\u00fchre doctor --setup-gpu einmal unter Linux aus f\u00fcr wgpu-native v29.",
          btn_copy: "Befehle kopieren", btn_copied: "Kopiert", btn_copy_err: "Kopieren fehlgeschlagen",
          docs_h2: "Docs & KI-Endpunkte.", docs_p: "Anleitungen auf Englisch & Portugiesisch sowie strukturierte Endpunkte f\u00fcr Coding-Agenten.",
          docs_col1: "Dokumentation", docs_col2: "KI- & Agenten-Index",
          d_en: "\u00dcberblick & Baseline", d_pt: "Portugiesische Docs", d_road: "Exit-Kriterien", d_hot: "ABI-Guard & .rodata-Sicherheit", d_plat: "Linux, macOS & Windows",
          a_llms: "Strukturierter Markdown-Index", a_full: "Alle Docs in 1 Datei", a_agents: "Engineering-Invarianten", a_ch: "Release-Verlauf",
          foot_left: "Brasilianisches Open-Source-Projekt \u00b7 Dual-Lizenz MIT ODER Apache-2.0.", foot_sister: "Schwesterprojekt von"
        }}
      }};

      let count = 1;
      let gen = 1;
      let lang = "en";

      const selectEl = document.getElementById("lang-select");
      const countEl = document.getElementById("preview-count");
      const genEl = document.getElementById("preview-gen");
      const noteEl = document.getElementById("preview-note");
      const boostBtn = document.getElementById("btn-boost");
      const traceEl = document.getElementById("trace-json");
      const codeEl = document.getElementById("stage-code");
      const b1 = document.getElementById("btn-gen1");
      const b2 = document.getElementById("btn-gen2");
      const copyBtn = document.getElementById("btn-copy");
      const themeBtn = document.getElementById("theme-toggle");
      const themeLabel = document.getElementById("theme-label");
      const THEME_LABELS = {{
        "en": {{ auto: "Auto", light: "Light", dark: "Dark" }},
        "pt-BR": {{ auto: "Auto", light: "Claro", dark: "Escuro" }},
        "es": {{ auto: "Auto", light: "Claro", dark: "Oscuro" }},
        "zh": {{ auto: "\u81ea\u52a8", light: "\u6d45\u8272", dark: "\u6df1\u8272" }},
        "ja": {{ auto: "\u81ea\u52d5", light: "\u30e9\u30a4\u30c8", dark: "\u30c0\u30fc\u30af" }},
        "fr": {{ auto: "Auto", light: "Clair", dark: "Sombre" }},
        "de": {{ auto: "Auto", light: "Hell", dark: "Dunkel" }}
      }};
      let themeMode = "auto";
      try {{
        const savedTheme = localStorage.getItem("auro_theme");
        if (savedTheme === "light" || savedTheme === "dark") themeMode = savedTheme;
      }} catch (_) {{}}

      function applyTheme(mode) {{
        themeMode = (mode === "light" || mode === "dark") ? mode : "auto";
        if (themeMode === "auto") {{
          document.documentElement.removeAttribute("data-theme");
          try {{ localStorage.removeItem("auro_theme"); }} catch (_) {{}}
        }} else {{
          document.documentElement.setAttribute("data-theme", themeMode);
          try {{ localStorage.setItem("auro_theme", themeMode); }} catch (_) {{}}
        }}
        const tl = THEME_LABELS[lang] || THEME_LABELS["en"];
        if (themeLabel) themeLabel.textContent = tl[themeMode];
        if (themeBtn) themeBtn.setAttribute("aria-label", "Theme: " + tl[themeMode]);
      }}
      if (themeBtn) {{
        themeBtn.addEventListener("click", function () {{
          const next = themeMode === "auto" ? "light" : (themeMode === "light" ? "dark" : "auto");
          applyTheme(next);
        }});
      }}

      const code1 = `<span class="tok-cm">// view/lib.blood &mdash; compiled with --emit dylib</span>
<span class="tok-kw">@export</span>(<span class="tok-str">"step_view"</span>)
<span class="tok-kw">pub fn</span> <span class="tok-fn">step_view</span>(handle: u64) -&gt; u64 {{
  <span class="tok-kw">match</span> std.hot.<span class="tok-fn">try_with_box_mut</span>&lt;Session, u64&gt;(handle, |<span class="tok-kw">mut</span> s| {{
    ui.kit.<span class="tok-fn">button</span>(<span class="tok-kw">mut</span> s.v, <span class="tok-str">"inc"</span>, <span class="tok-str">"Increment"</span>, .Primary, .Dark, .Inc)
    <span class="tok-num">1u64</span>
  }}) {{ .Some(ok) =&gt; ok, .None =&gt; <span class="tok-num">0u64</span> }}
}}`;
      const code2 = `<span class="tok-cm">// view/lib.blood &mdash; Gen 2 hot-swapped in-process</span>
<span class="tok-kw">@export</span>(<span class="tok-str">"step_view"</span>)
<span class="tok-kw">pub fn</span> <span class="tok-fn">step_view</span>(handle: u64) -&gt; u64 {{
  <span class="tok-kw">match</span> std.hot.<span class="tok-fn">try_with_box_mut</span>&lt;Session, u64&gt;(handle, |<span class="tok-kw">mut</span> s| {{
    s.v.<span class="tok-fn">row</span>(<span class="tok-str">"actions"</span>, ui.Box {{ gap: <span class="tok-num">8.0</span> }}) {{ <span class="tok-kw">mut</span> v =&gt;
      ui.kit.<span class="tok-fn">button</span>(<span class="tok-kw">mut</span> v, <span class="tok-str">"inc"</span>, <span class="tok-str">"Increment"</span>, .Primary, .Dark, .Inc)
      ui.kit.<span class="tok-fn">button</span>(<span class="tok-kw">mut</span> v, <span class="tok-str">"boost"</span>, <span class="tok-str">"+10 Boost"</span>, .Secondary, .Dark, .Boost)
    }}
    <span class="tok-num">1u64</span>
  }}) {{ .Some(ok) =&gt; ok, .None =&gt; <span class="tok-num">0u64</span> }}
}}`;

      function detectLang() {{
        try {{
          const saved = localStorage.getItem("auro_lang");
          if (saved && I18N[saved]) return saved;
        }} catch (_) {{}}
        const nav = (navigator.language || "en").toLowerCase();
        if (nav.startsWith("pt")) return "pt-BR";
        if (nav.startsWith("es")) return "es";
        if (nav.startsWith("zh")) return "zh";
        if (nav.startsWith("ja")) return "ja";
        if (nav.startsWith("fr")) return "fr";
        if (nav.startsWith("de")) return "de";
        return "en";
      }}

      function applyLang(next) {{
        lang = I18N[next] ? next : "en";
        document.documentElement.lang = lang;
        selectEl.value = lang;
        try {{ localStorage.setItem("auro_lang", lang); }} catch (_) {{}}
        const dict = I18N[lang];
        const isPt = lang === "pt-BR";
        document.querySelectorAll("[data-i18n]").forEach(function (el) {{
          const key = el.getAttribute("data-i18n");
          if (dict[key]) el.textContent = dict[key];
        }});
        document.querySelectorAll("[data-href-en]").forEach(function (el) {{
          const href = isPt ? (el.getAttribute("data-href-pt") || el.getAttribute("data-href-en")) : el.getAttribute("data-href-en");
          if (href) el.setAttribute("href", href);
        }});
        document.querySelectorAll("[data-label-en]").forEach(function (el) {{
          const txt = isPt ? (el.getAttribute("data-label-pt") || el.getAttribute("data-label-en")) : el.getAttribute("data-label-en");
          if (txt) el.textContent = txt;
        }});
        applyTheme(themeMode);
        renderStage();
      }}

      function renderStage() {{
        const dict = I18N[lang];
        countEl.textContent = dict.count_prefix + count;
        genEl.textContent = "gen=" + gen + " \u00b7 applied";
        b1.setAttribute("aria-pressed", String(gen === 1));
        b2.setAttribute("aria-pressed", String(gen === 2));
        boostBtn.hidden = gen !== 2;
        codeEl.innerHTML = gen === 1 ? code1 : code2;
        noteEl.textContent = gen === 1 ? dict.note_g1 : dict.note_g2;
        traceEl.innerHTML = gen === 1
          ? '<strong>trace</strong> {{"generation":1,"outcome":"applied","build_ms":693,"swap_ms":1,"total_ms":694}}'
          : '<strong>trace</strong> {{"generation":2,"outcome":"applied","build_ms":214,"swap_ms":1,"total_ms":215}}';
      }}

      selectEl.addEventListener("change", function () {{ applyLang(selectEl.value); }});
      b1.addEventListener("click", function () {{ gen = 1; renderStage(); }});
      b2.addEventListener("click", function () {{ gen = 2; renderStage(); }});
      document.getElementById("btn-inc").addEventListener("click", function () {{ count += 1; renderStage(); }});
      boostBtn.addEventListener("click", function () {{ count += 10; renderStage(); }});

      copyBtn.addEventListener("click", function () {{
        const dict = I18N[lang];
        const txt = document.getElementById("quick-cmd").textContent;
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          navigator.clipboard.writeText(txt).then(function () {{
            copyBtn.textContent = dict.btn_copied;
            setTimeout(function () {{ copyBtn.textContent = I18N[lang].btn_copy; }}, 1800);
          }}, function () {{
            copyBtn.textContent = dict.btn_copy_err;
            setTimeout(function () {{ copyBtn.textContent = I18N[lang].btn_copy; }}, 1800);
          }});
        }} else {{
          copyBtn.textContent = dict.btn_copy_err;
          setTimeout(function () {{ copyBtn.textContent = I18N[lang].btn_copy; }}, 1800);
        }}
      }});

      applyLang(detectLang());
    }})();
  </script>
</body>
</html>
"""


def build_llms_txt() -> str:
    root_llms = ROOT / "llms.txt"
    published = set(PUBLISHED_MD)
    if root_llms.exists():
        raw = root_llms.read_text(encoding="utf-8")

        def rewrite_link(m: re.Match[str]) -> str:
            label, target = m.group(1), m.group(2)
            if target.startswith(("http://", "https://", "mailto:", "#")):
                return m.group(0)
            clean = target.lstrip("./")
            if clean in published:
                return f"[{label}]({SITE_URL}/{clean})"
            return f"[{label}]({REPO_URL}/blob/main/{clean})"

        rewritten = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", rewrite_link, raw)
        header_note = (
            f"\n> Web docs portal: {SITE_URL}/docs/ · Full single-file dump: {SITE_URL}/llms-full.txt\n"
        )
        lines = rewritten.splitlines()
        if lines and lines[0].startswith("# "):
            return "\n".join([lines[0], header_note, *lines[1:]]) + "\n"
        return header_note + rewritten
    return f"# Auro-Blood\n\n- [Docs Portal]({SITE_URL}/docs/)\n- [Full Docs]({SITE_URL}/llms-full.txt)\n"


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


def build_sitemap_xml(extra_paths: list[str] | None = None) -> str:
    today = datetime.date.today().isoformat()
    urls = [
        f"{SITE_URL}/",
        f"{SITE_URL}/llms.txt",
        f"{SITE_URL}/llms-full.txt",
        *[f"{SITE_URL}/{p}" for p in (extra_paths or [])],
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

    docs_urls = build_docs_portal(ROOT, OUT, SITE_URL, REPO_URL)
    (OUT / "index.html").write_text(build_index_html(), encoding="utf-8")
    (OUT / "llms.txt").write_text(build_llms_txt(), encoding="utf-8")
    (OUT / "llms-full.txt").write_text(build_llms_full_txt(), encoding="utf-8")
    (OUT / "robots.txt").write_text(build_robots_txt(), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(build_sitemap_xml(docs_urls), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    if CUSTOM_DOMAIN:
        (OUT / "CNAME").write_text(f"{CUSTOM_DOMAIN}\n", encoding="utf-8")
    print(f"Built static docs site in {OUT} ({len(list(OUT.rglob('*')))} entries)")


if __name__ == "__main__":
    main()
