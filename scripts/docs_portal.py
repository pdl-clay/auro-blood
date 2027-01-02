#!/usr/bin/env python3
"""Static documentation portal generator for Auro-Blood.

Renders repository Markdown files directly into a Steve Krug ("Don't Make Me Think")
documentation site under `_site/docs/` so every push to GitHub `main` updates the
published docs automatically. Pure Python 3 stdlib (zero external dependencies).
"""

from __future__ import annotations

import dataclasses
import html
import json
import pathlib
import re
import subprocess
from typing import Any


@dataclasses.dataclass(frozen=True)
class DocSpec:
    slug: str
    source: str
    title: str
    summary: str
    group: str
    lang: str = "en"
    pair_slug: str | None = None
    in_sidebar: bool = True
    title_pt: str = ""
    summary_pt: str = ""


GROUPS: list[tuple[str, str]] = [
    ("start", "Start Here"),
    ("arch", "Architecture & Reference"),
    ("project", "Project & Community"),
    ("ai", "AI & Agents"),
]

DOC_SPECS: list[DocSpec] = [
    DocSpec(
        slug="overview",
        source="README.md",
        title="Overview",
        summary="What Auro-Blood is, measured Linux/Wayland baseline, and 30-second quickstart.",
        group="start",
        lang="en",
        pair_slug="overview-pt-br",
        in_sidebar=True,
        title_pt="Visão Geral",
        summary_pt="O que é o Auro-Blood, números medidos em Linux/Wayland e início rápido em 30 segundos.",
    ),
    DocSpec(
        slug="overview-pt-br",
        source="README.pt-BR.md",
        title="Visão Geral",
        summary="O que é o Auro-Blood, números medidos em Linux/Wayland e início rápido em 30 segundos.",
        group="start",
        lang="pt-BR",
        pair_slug="overview",
        in_sidebar=False,
        title_pt="Visão Geral",
        summary_pt="O que é o Auro-Blood, números medidos em Linux/Wayland e início rápido em 30 segundos.",
    ),
    DocSpec(
        slug="roadmap",
        source="ROADMAP.md",
        title="Roadmap",
        summary="Phases 0–5 with objective exit criteria and current delivery status.",
        group="start",
        lang="en",
        pair_slug="roadmap-pt-br",
        in_sidebar=True,
        title_pt="Roadmap",
        summary_pt="Fases 0–5 com critérios objetivos de saída e status atual das entregas.",
    ),
    DocSpec(
        slug="roadmap-pt-br",
        source="ROADMAP.pt-BR.md",
        title="Roadmap",
        summary="Fases 0–5 com critérios objetivos de saída e status atual das entregas.",
        group="start",
        lang="pt-BR",
        pair_slug="roadmap",
        in_sidebar=False,
        title_pt="Roadmap",
        summary_pt="Fases 0–5 com critérios objetivos de saída e status atual das entregas.",
    ),
    DocSpec(
        slug="example-hot-ui",
        source="examples/hot-ui/README.md",
        title="Hot UI Example",
        summary="Live view-level hot reload app editing widgets in place without losing state.",
        group="start",
        title_pt="Exemplo Hot UI",
        summary_pt="App de hot reload ao vivo editando widgets na hora sem perder o estado.",
    ),
    DocSpec(
        slug="example-log-viewer",
        source="examples/log-viewer/README.md",
        title="Log Viewer Example",
        summary="Two-window desktop app exercising file dialogs, notifications, autostart, and bundling.",
        group="start",
        title_pt="Exemplo Log Viewer",
        summary_pt="App desktop de 2 janelas testando diálogos, notificações, autostart e empacotamento.",
    ),
    DocSpec(
        slug="example-log-format-plugin",
        source="examples/log-format-plugin/README.md",
        title="Log Format Plugin Example",
        summary="Standalone Linux log formatter demonstrating the isolated Bubblewrap RPC plugin host.",
        group="start",
        title_pt="Exemplo de Plugin Formatador de Log",
        summary_pt="Formatador de log Linux autônomo demonstrando o host RPC isolado em Bubblewrap.",
    ),
    DocSpec(
        slug="example-native-log-format-plugin",
        source="examples/native-log-format-plugin/README.md",
        title="Native Log Format Plugin Example",
        summary="Trusted Blood cdylib log formatter loaded by the native plugin host through a versioned C ABI.",
        group="start",
        title_pt="Exemplo de Plugin Nativo de Log",
        summary_pt="Formatador de log Blood cdylib confiável carregado pelo host nativo via ABI C versionada.",
    ),
    DocSpec(
        slug="example-offline-docs",
        source="examples/offline-docs/README.md",
        title="Offline Docs Example",
        summary="Optional WebKitGTK 6 helper and Blood app rendering bundled offline HTML with network blocked.",
        group="start",
        title_pt="Exemplo de Docs Offline",
        summary_pt="Helper WebKitGTK 6 opcional e app Blood renderizando HTML offline com rede bloqueada.",
    ),
    DocSpec(
        slug="hot-reload",
        source="docs/architecture/hot-reload.md",
        title="Hot Reload Architecture",
        summary="Two-phase swap (stage_load -> ABI probe -> commit_active) and .rodata safety.",
        group="arch",
        title_pt="Arquitetura de Hot Reload",
        summary_pt="Troca em duas fases (stage_load -> ABI probe -> commit_active) e segurança de .rodata.",
    ),
    DocSpec(
        slug="security-boundaries",
        source="docs/architecture/security-boundaries.md",
        title="Security Boundaries",
        summary="Phase 5 trust-boundary review covering hot reload, plugin RPC, native plugins, webview, desktop autostart, launcher path validation, CLI diagnostic escaping, and bundle manifest validation.",
        group="arch",
        title_pt="Fronteiras de Segurança",
        summary_pt="Revisão da Fase 5 das fronteiras de confiança cobrindo hot reload, RPC de plugins, plugins nativos, webview, autostart, validação de caminhos do launcher, escape de diagnósticos da CLI e validação do manifesto de bundle.",
    ),
    DocSpec(
        slug="platform-support",
        source="docs/reference/platform-support.md",
        title="Platform Support",
        summary="Linux, macOS, and Windows support matrix, prerequisites, and known gaps.",
        group="arch",
        title_pt="Suporte a Plataformas",
        summary_pt="Matriz de suporte Linux, macOS e Windows, pré-requisitos e limitações conhecidas.",
    ),
    DocSpec(
        slug="docs-index",
        source="docs/README.md",
        title="Docs Map",
        summary="Repository documentation map and canonical reading order.",
        group="arch",
        title_pt="Mapa da Documentação",
        summary_pt="Mapa completo dos documentos do repositório e ordem recomendada de leitura.",
    ),
    DocSpec(
        slug="changelog",
        source="CHANGELOG.md",
        title="Changelog",
        summary="Chronological log of shipped milestones, regressions, and releases.",
        group="project",
        title_pt="Changelog",
        summary_pt="Histórico cronológico de entregas, testes de regressão e versões.",
    ),
    DocSpec(
        slug="contributing",
        source="CONTRIBUTING.md",
        title="Contributing",
        summary="Workflow, PR checklist, regression IDs, and local verification gates.",
        group="project",
        lang="en",
        pair_slug="contributing-pt-br",
        in_sidebar=True,
        title_pt="Contribuindo",
        summary_pt="Fluxo de trabalho, checklist de PR, IDs de regressão e verificação local.",
    ),
    DocSpec(
        slug="contributing-pt-br",
        source="CONTRIBUTING.pt-BR.md",
        title="Contribuindo",
        summary="Fluxo de trabalho, checklist de PR, IDs de regressão e verificação local.",
        group="project",
        lang="pt-BR",
        pair_slug="contributing",
        in_sidebar=False,
        title_pt="Contribuindo",
        summary_pt="Fluxo de trabalho, checklist de PR, IDs de regressão e verificação local.",
    ),
    DocSpec(
        slug="security",
        source="SECURITY.md",
        title="Security Policy",
        summary="Vulnerability reporting, supported versions, and threat-model boundaries.",
        group="project",
        title_pt="Política de Segurança",
        summary_pt="Relato de vulnerabilidades, versões suportadas e modelo de ameaças.",
    ),
    DocSpec(
        slug="code-of-conduct",
        source="CODE_OF_CONDUCT.md",
        title="Code of Conduct",
        summary="Community standards and expected behavior.",
        group="project",
        lang="en",
        pair_slug="code-of-conduct-pt-br",
        in_sidebar=True,
        title_pt="Código de Conduta",
        summary_pt="Padrões da comunidade e conduta esperada.",
    ),
    DocSpec(
        slug="code-of-conduct-pt-br",
        source="CODE_OF_CONDUCT.pt-BR.md",
        title="Código de Conduta",
        summary="Padrões da comunidade e conduta esperada.",
        group="project",
        lang="pt-BR",
        pair_slug="code-of-conduct",
        in_sidebar=False,
        title_pt="Código de Conduta",
        summary_pt="Padrões da comunidade e conduta esperada.",
    ),
    DocSpec(
        slug="agents",
        source="AGENTS.md",
        title="Agent Instructions",
        summary="Engineering invariants, Blood 0.0.28 introspection, and anti-regression rules.",
        group="ai",
        title_pt="Instruções para Agentes (AGENTS.md)",
        summary_pt="Invariantes de engenharia, introspecção Blood 0.0.28 e regras anti-regressão.",
    ),
]

SOURCE_TO_SLUG: dict[str, str] = {d.source: d.slug for d in DOC_SPECS}
SLUG_TO_SPEC: dict[str, DocSpec] = {d.slug: d for d in DOC_SPECS}
SITE_ROOT_ARTIFACTS = {"llms.txt", "llms-full.txt", "robots.txt", "sitemap.xml"}


def _git_output(root: pathlib.Path, args: list[str]) -> str:
    try:
        res = subprocess.run(
            ["git", *args],
            cwd=root,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        return res.stdout.strip() if res.returncode == 0 else ""
    except OSError:
        return ""


def _slugify(text: str) -> str:
    clean = re.sub(r"`([^`]+)`", r"\1", text)
    clean = re.sub(r"<[^>]+>", "", clean)
    clean = html.unescape(clean).lower().strip()
    clean = re.sub(r"[^\w\s-]", "", clean)
    clean = re.sub(r"[\s_-]+", "-", clean).strip("-")
    return clean or "section"


def _resolve_md_href(href: str, current_source: str, repo_url: str) -> str:
    """Rewrite internal repo .md links to rendered /docs/<slug>.html pages."""
    if href.startswith(("http://", "https://", "mailto:", "#")):
        return href

    path_part, _, frag = href.partition("#")
    if not path_part:
        return f"#{frag}" if frag else href

    base_dir = pathlib.PurePosixPath(current_source).parent
    resolved = pathlib.PurePosixPath(path_part)
    if not path_part.startswith("/"):
        parts: list[str] = []
        for seg in (base_dir / resolved).parts:
            if seg in ("", "."):
                continue
            if seg == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(seg)
        norm = "/".join(parts)
    else:
        norm = path_part.lstrip("/")

    if norm in SOURCE_TO_SLUG:
        target = f"{SOURCE_TO_SLUG[norm]}.html"
        return f"{target}#{frag}" if frag else target

    if norm in SITE_ROOT_ARTIFACTS:
        return f"../{norm}" + (f"#{frag}" if frag else "")

    return f"{repo_url}/blob/main/{norm}" + (f"#{frag}" if frag else "")


def _escape_preserving_tokens(text: str) -> str:
    parts = re.split(r"(\x00TOK\d+\x00)", text)
    return "".join(p if p.startswith("\x00TOK") else html.escape(p) for p in parts)


def _render_inline(text: str, current_source: str, repo_url: str) -> str:
    """Render inline Markdown: code spans, images, links, bold, italic, strikethrough."""
    tokens: list[str] = []

    def stash(html_chunk: str) -> str:
        idx = len(tokens)
        tokens.append(html_chunk)
        return f"\x00TOK{idx}\x00"

    # 1. Inline code spans first so inner chars are never parsed
    def repl_code(m: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(m.group(1))}</code>")

    out = re.sub(r"`([^`]+)`", repl_code, text)

    # 2. Images ![alt](src) — supports one level of balanced parentheses in URLs
    url_pat = r"((?:[^()\s]|\([^()\s]*\))+)"

    def repl_img(m: re.Match[str]) -> str:
        alt = html.escape(m.group(1))
        src = html.escape(m.group(2), quote=True)
        return stash(f'<img src="{src}" alt="{alt}" loading="lazy">')

    out = re.sub(rf"!\[([^\]]*)\]\({url_pat}\)", repl_img, out)

    # 3. Links [label](href) — supports one level of balanced parentheses in URLs
    def repl_link(m: re.Match[str]) -> str:
        label_raw = m.group(1)
        href_raw = m.group(2).strip()
        href = _resolve_md_href(href_raw, current_source, repo_url)
        is_ext = href.startswith(("http://", "https://"))
        attrs = ' target="_blank" rel="noopener"' if is_ext else ""
        label_esc = _escape_preserving_tokens(label_raw)
        return stash(f'<a href="{html.escape(href, quote=True)}"{attrs}>{label_esc}</a>')

    out = re.sub(rf"\[([^\]]+)\]\({url_pat}\)", repl_link, out)

    # Escape remaining HTML safely while keeping stashed tokens
    out = _escape_preserving_tokens(out)

    # 4. Bold, italic, strikethrough
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"__([^_]+)__", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", out)
    out = re.sub(r"~~([^~]+)~~", r"<del>\1</del>", out)

    # Restore stashed tokens in REVERSE order so nested tokens (e.g. code/img inside links) unroll cleanly
    for idx in range(len(tokens) - 1, -1, -1):
        out = out.replace(f"\x00TOK{idx}\x00", tokens[idx])
    return out


def _split_table_row(line: str) -> list[str]:
    stripped = line.strip()
    if stripped.startswith("|"):
        stripped = stripped[1:]
    if stripped.endswith("|"):
        stripped = stripped[:-1]
    return [cell.strip() for cell in stripped.split("|")]


def _is_table_sep(line: str) -> bool:
    stripped = line.strip()
    if "|" not in stripped:
        return False
    cells = _split_table_row(stripped)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells)


def _strip_indent(line: str, n: int) -> str:
    removed = 0
    idx = 0
    while idx < len(line) and removed < n:
        if line[idx] == " ":
            removed += 1
            idx += 1
        elif line[idx] == "\t":
            removed += 2
            idx += 1
        else:
            break
    return line[idx:]


def _leading_spaces(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def render_markdown(
    md_text: str,
    current_source: str,
    repo_url: str,
    *,
    used_ids: dict[str, int] | None = None,
    headings: list[dict[str, Any]] | None = None,
) -> tuple[str, list[dict[str, Any]]]:
    """Convert Markdown to clean semantic HTML and extract headings for TOC + search."""
    lines = md_text.replace("\r\n", "\n").split("\n")
    out: list[str] = []
    if headings is None:
        headings = []
    if used_ids is None:
        used_ids = {}

    def unique_id(raw_title: str) -> str:
        base = _slugify(raw_title)
        count = used_ids.get(base, 0)
        used_ids[base] = count + 1
        return base if count == 0 else f"{base}-{count}"

    def render_code_block(lang: str, code_lines: list[str]) -> str:
        code_html = html.escape("\n".join(code_lines))
        lang_label = html.escape(lang or "text")
        return (
            '<div class="code-block">'
            f'<div class="code-head"><span class="code-lang">{lang_label}</span>'
            '<button type="button" class="code-copy" data-copy-code>Copy</button></div>'
            f"<pre><code>{code_html}</code></pre>"
            "</div>"
        )

    def parse_list(start_idx: int, ordered: bool) -> tuple[str, int]:
        first_line = lines[start_idx]
        base_indent = _leading_spaces(first_line)
        item_re = (
            re.compile(r"^( *)(\d+)\.\s+(.*)$")
            if ordered
            else re.compile(r"^( *)[-*+]\s+(.*)$")
        )
        first_m = item_re.match(first_line)
        assert first_m is not None
        start_num = int(first_m.group(2)) if ordered else 1

        items_html: list[str] = []
        idx = start_idx
        n_lines = len(lines)

        while idx < n_lines:
            cur = lines[idx]
            m = item_re.match(cur)
            if not m or len(m.group(1)) != base_indent:
                break

            raw_head = m.group(3) if ordered else m.group(2)
            # Determine continuation indent (at least base_indent + 2)
            cont_indent = base_indent + 2
            idx += 1

            # Collect indented continuation lines belonging to this list item
            cont_lines: list[str] = []
            while idx < n_lines:
                nxt = lines[idx]
                if not nxt.strip():
                    # Look ahead: keep blank line only if followed by indented continuation
                    look = idx + 1
                    while look < n_lines and not lines[look].strip():
                        look += 1
                    if look < n_lines and _leading_spaces(lines[look]) >= cont_indent:
                        cont_lines.append("")
                        idx += 1
                        continue
                    break
                if _leading_spaces(nxt) >= cont_indent:
                    cont_lines.append(_strip_indent(nxt, cont_indent))
                    idx += 1
                    continue
                break

            # Trim trailing blank lines from continuation
            while cont_lines and not cont_lines[-1].strip():
                cont_lines.pop()

            # Task checkbox item?
            task_m = re.match(r"^\[(x|X| )\]\s+(.*)$", raw_head.strip()) if not ordered else None
            nested_html = ""
            if cont_lines:
                nested_html, _ = render_markdown(
                    "\n".join(cont_lines),
                    current_source,
                    repo_url,
                    used_ids=used_ids,
                    headings=headings,
                )

            if task_m:
                done = task_m.group(1).lower() == "x"
                mark = (
                    '<span class="task-box is-done" aria-label="Done">Done</span>'
                    if done
                    else '<span class="task-box" aria-label="Pending">Todo</span>'
                )
                body = f"<span>{_render_inline(task_m.group(2), current_source, repo_url)}{nested_html}</span>"
                items_html.append(f'<li class="task-item">{mark}{body}</li>')
            else:
                items_html.append(
                    f"<li>{_render_inline(raw_head.strip(), current_source, repo_url)}{nested_html}</li>"
                )

        if ordered:
            start_attr = f' start="{start_num}"' if start_num != 1 else ""
            return f"<ol{start_attr}>{''.join(items_html)}</ol>", idx
        return f"<ul>{''.join(items_html)}</ul>", idx

    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Fenced code block
        fence_m = re.match(r"^(`{3,}|~{3,})\s*([A-Za-z0-9_+-]*)\s*$", stripped)
        if fence_m:
            fence_char = fence_m.group(1)[0]
            fence_len = len(fence_m.group(1))
            fence_indent = _leading_spaces(line)
            lang = fence_m.group(2) or "text"
            code_lines: list[str] = []
            i += 1
            while i < n:
                if re.match(rf"^{re.escape(fence_char)}{{{fence_len},}}\s*$", lines[i].strip()):
                    i += 1
                    break
                code_lines.append(_strip_indent(lines[i], fence_indent))
                i += 1
            out.append(render_code_block(lang, code_lines))
            continue

        # Horizontal rule
        if re.fullmatch(r"([-*_])(\s*\1){2,}", stripped):
            out.append("<hr>")
            i += 1
            continue

        # Headings (# .. ####)
        head_m = re.match(r"^(#{1,4})\s+(.+?)\s*#*$", stripped)
        if head_m:
            level = len(head_m.group(1))
            raw_title = head_m.group(2).strip()
            hid = unique_id(raw_title)
            rendered = _render_inline(raw_title, current_source, repo_url)
            plain = html.unescape(re.sub(r"<[^>]+>", "", rendered))
            if level in (2, 3):
                headings.append({"level": level, "id": hid, "text": plain})
            anchor = (
                f' <a class="h-anchor" href="#{hid}" aria-label="Link to section">#</a>'
                if level >= 2
                else ""
            )
            out.append(f'<h{level} id="{hid}">{rendered}{anchor}</h{level}>')
            i += 1
            continue

        # Blockquote (supports GitHub [!NOTE]/[!WARNING] callouts & nested headings/lists)
        if stripped.startswith(">"):
            bq_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                bq_lines.append(re.sub(r"^\s*>\s?", "", lines[i]))
                i += 1
            callout_badge = ""
            callout_cls = ""
            if bq_lines:
                alert_m = re.fullmatch(
                    r"\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", bq_lines[0].strip(), re.I
                )
                if alert_m:
                    kind = alert_m.group(1).upper()
                    callout_cls = f" callout callout-{kind.lower()}"
                    callout_badge = f'<div class="callout-label">{html.escape(kind)}</div>'
                    bq_lines = bq_lines[1:]
            inner_html, _ = render_markdown(
                "\n".join(bq_lines),
                current_source,
                repo_url,
                used_ids=used_ids,
                headings=headings,
            )
            out.append(f'<blockquote class="{callout_cls.strip()}">{callout_badge}{inner_html}</blockquote>')
            continue

        # Table
        if "|" in stripped and i + 1 < n and _is_table_sep(lines[i + 1]):
            headers = _split_table_row(lines[i])
            i += 2
            rows: list[list[str]] = []
            while i < n and "|" in lines[i].strip() and lines[i].strip():
                rows.append(_split_table_row(lines[i]))
                i += 1
            thead = "".join(
                f"<th>{_render_inline(c, current_source, repo_url)}</th>" for c in headers
            )
            tbody_rows: list[str] = []
            for row in rows:
                padded = row + [""] * max(0, len(headers) - len(row))
                tds = "".join(
                    f"<td>{_render_inline(c, current_source, repo_url)}</td>"
                    for c in padded[: len(headers)]
                )
                tbody_rows.append(f"<tr>{tds}</tr>")
            out.append(
                '<div class="table-wrap"><table>'
                f"<thead><tr>{thead}</tr></thead>"
                f"<tbody>{''.join(tbody_rows)}</tbody>"
                "</table></div>"
            )
            continue

        # Unordered list
        if re.match(r"^\s*[-*+]\s+", line):
            list_html, i = parse_list(i, ordered=False)
            out.append(list_html)
            continue

        # Ordered list
        if re.match(r"^\s*\d+\.\s+", line):
            list_html, i = parse_list(i, ordered=True)
            out.append(list_html)
            continue

        # Paragraph
        para_lines: list[str] = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if (
                not nxt
                or re.match(r"^(`{3,}|~{3,})", nxt)
                or re.match(r"^#{1,4}\s+", nxt)
                or nxt.startswith(">")
                or re.match(r"^[-*+]\s+", nxt)
                or re.match(r"^\d+\.\s+", nxt)
                or re.fullmatch(r"([-*_])(\s*\1){2,}", nxt)
                or ("|" in nxt and i + 1 < n and _is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(nxt)
            i += 1
        out.append(f"<p>{_render_inline(' '.join(para_lines), current_source, repo_url)}</p>")

    return "\n".join(out), headings


def _plain_search_body(md_text: str) -> str:
    """Produce compact plain text from Markdown for full-text client-side search."""
    url_pat = r"(?:[^()\s]|\([^()\s]*\))+"
    text = re.sub(r"```.*?```", " ", md_text, flags=re.S)
    text = re.sub(rf"!\[[^\]]*\]\({url_pat}\)", " ", text)
    text = re.sub(rf"\[([^\]]+)\]\({url_pat}\)", r"\1", text)
    text = re.sub(r"\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]", " ", text, flags=re.I)
    text = re.sub(r"[#>*`|_~]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text[:2600]


def _build_css() -> str:
    return """
    :root {
      color-scheme: light dark;
      --bg: #fbfbfd;
      --surface: #ffffff;
      --surface-alt: #f5f5f7;
      --fg: #1d1d1f;
      --muted: #6e6e73;
      --line: rgba(29, 29, 31, 0.11);
      --accent: #d70015;
      --accent-hover: #b80012;
      --accent-tint: rgba(215, 0, 21, 0.09);
      --nav-bg: rgba(251, 251, 253, 0.84);
      --code-bg: #161618;
      --code-fg: #f5f5f7;
      --code-muted: #98989d;
      --shadow-card: 0 10px 28px rgba(0, 0, 0, 0.045);
      --r-sm: 8px;
      --r-md: 12px;
      --r-lg: 16px;
      --r-xl: 22px;
      --r-pill: 999px;
      --font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "Segoe UI", system-ui, sans-serif;
      --font-mono: "SF Mono", ui-monospace, "JetBrains Mono", Menlo, Consolas, monospace;
    }
    @media (prefers-color-scheme: dark) {
      :root:not([data-theme="light"]) {
        color-scheme: dark;
        --bg: #000000;
        --surface: #141416;
        --surface-alt: #1c1c1e;
        --fg: #f5f5f7;
        --muted: #98989d;
        --line: rgba(255, 255, 255, 0.12);
        --accent: #ff453a;
        --accent-hover: #ff6961;
        --accent-tint: rgba(255, 69, 58, 0.15);
        --nav-bg: rgba(0, 0, 0, 0.78);
        --code-bg: #111113;
        --shadow-card: 0 12px 32px rgba(0, 0, 0, 0.45);
      }
    }
    :root[data-theme="dark"] {
      color-scheme: dark;
      --bg: #000000;
      --surface: #141416;
      --surface-alt: #1c1c1e;
      --fg: #f5f5f7;
      --muted: #98989d;
      --line: rgba(255, 255, 255, 0.12);
      --accent: #ff453a;
      --accent-hover: #ff6961;
      --accent-tint: rgba(255, 69, 58, 0.15);
      --nav-bg: rgba(0, 0, 0, 0.78);
      --code-bg: #111113;
      --shadow-card: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    :root[data-theme="light"] { color-scheme: light; }
    *, *::before, *::after { box-sizing: border-box; }
    html { scroll-behavior: smooth; -webkit-font-smoothing: antialiased; }
    body {
      margin: 0;
      font-family: var(--font-sans);
      background: var(--bg);
      color: var(--fg);
      line-height: 1.6;
      overflow-x: hidden;
    }
    a { color: var(--accent); text-decoration: none; }
    a:hover { text-decoration: underline; text-underline-offset: 3px; }
    a:focus-visible, button:focus-visible, select:focus-visible, input:focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }

    /* Topbar */
    .topbar {
      position: sticky;
      top: 0;
      z-index: 40;
      height: 52px;
      background: var(--nav-bg);
      -webkit-backdrop-filter: saturate(180%) blur(20px);
      backdrop-filter: saturate(180%) blur(20px);
      border-bottom: 1px solid var(--line);
    }
    .topbar-inner {
      max-width: 1360px;
      margin: 0 auto;
      height: 100%;
      padding: 0 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }
    .brand-group {
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 0;
    }
    .menu-btn {
      display: none;
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--fg);
      font: 500 13px/1 var(--font-sans);
      padding: 7px 11px;
      border-radius: var(--r-pill);
      cursor: pointer;
    }
    .brand {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      color: var(--fg);
      font-weight: 600;
      font-size: 14px;
      letter-spacing: -0.015em;
      white-space: nowrap;
    }
    .brand:hover { text-decoration: none; }
    .brand-mark {
      width: 9px;
      height: 9px;
      border-radius: var(--r-pill);
      background: var(--accent);
      flex: none;
    }
    .brand-sep { color: var(--muted); font-size: 14px; }
    .brand-docs {
      color: var(--muted);
      font-size: 14px;
      font-weight: 500;
      white-space: nowrap;
    }
    .brand-docs:hover { color: var(--fg); text-decoration: none; }

    .nav-tools {
      display: flex;
      align-items: center;
      gap: 10px;
      flex: none;
    }
    .lang-select {
      appearance: none;
      -webkit-appearance: none;
      background: var(--surface-alt);
      color: var(--fg);
      border: 1px solid var(--line);
      border-radius: var(--r-pill);
      padding: 6px 26px 6px 12px;
      font: 500 12px/1.2 var(--font-sans);
      cursor: pointer;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6' viewBox='0 0 10 6'%3E%3Cpath fill='%236e6e73' d='M1 1l4 4 4-4'/%3E%3C/svg%3E");
      background-repeat: no-repeat;
      background-position: right 10px center;
    }
    .theme-btn {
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
    }
    .theme-btn:hover { border-color: var(--accent); }
    .theme-btn svg { width: 13px; height: 13px; flex: none; }
    .nav-cta {
      font-size: 12px;
      font-weight: 500;
      color: var(--bg);
      background: var(--fg);
      padding: 7px 13px;
      border-radius: var(--r-pill);
      white-space: nowrap;
    }
    .nav-cta:hover { text-decoration: none; opacity: 0.88; }

    /* 3-column Krug Shell */
    .shell {
      max-width: 1360px;
      margin: 0 auto;
      display: grid;
      grid-template-columns: 268px minmax(0, 1fr) 216px;
      gap: 32px;
      padding: 0 20px;
      align-items: start;
    }
    .shell.is-home {
      grid-template-columns: 268px minmax(0, 1fr);
    }

    /* Left Sidebar */
    .sidebar {
      position: sticky;
      top: 52px;
      height: calc(100vh - 52px);
      overflow-y: auto;
      padding: 20px 14px 28px 0;
      border-right: 1px solid var(--line);
      display: flex;
      flex-direction: column;
      gap: 18px;
    }
    .search-box { position: relative; }
    .search-input {
      width: 100%;
      padding: 9px 34px 9px 12px;
      border-radius: var(--r-md);
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--fg);
      font: 400 13px/1.3 var(--font-sans);
    }
    .search-input::placeholder { color: var(--muted); }
    .search-kbd {
      position: absolute;
      right: 10px;
      top: 50%;
      transform: translateY(-50%);
      font: 500 11px/1 var(--font-mono);
      color: var(--muted);
      border: 1px solid var(--line);
      border-radius: var(--r-sm);
      padding: 3px 5px;
      pointer-events: none;
    }
    .search-results {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .search-results[hidden] { display: none; }
    .home-search-results {
      margin-top: 10px;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .home-search-results[hidden] { display: none; }
    .search-hit {
      display: block;
      padding: 9px 12px;
      border-radius: var(--r-sm);
      color: var(--fg);
      background: var(--surface);
      border: 1px solid var(--line);
    }
    .search-hit:hover { border-color: var(--accent); text-decoration: none; }
    .search-hit-title {
      display: block;
      font-size: 13px;
      font-weight: 600;
      color: var(--fg);
    }
    .search-hit-sub {
      display: block;
      font-size: 12px;
      color: var(--muted);
      margin-top: 2px;
    }
    .search-empty {
      font-size: 13px;
      color: var(--muted);
      padding: 10px 12px;
      border-radius: var(--r-sm);
      background: var(--surface-alt);
    }

    .nav-groups {
      display: flex;
      flex-direction: column;
      gap: 18px;
    }
    .nav-groups[hidden] { display: none; }
    .nav-group-title {
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin: 0 0 6px 10px;
    }
    .nav-list {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }
    .nav-list a {
      display: block;
      padding: 7px 10px;
      border-radius: var(--r-sm);
      font-size: 13.5px;
      font-weight: 500;
      color: var(--muted);
      transition: background 120ms ease, color 120ms ease;
    }
    .nav-list a:hover {
      color: var(--fg);
      background: var(--surface-alt);
      text-decoration: none;
    }
    .nav-list a[aria-current="page"] {
      color: var(--accent);
      background: var(--accent-tint);
      font-weight: 600;
    }
    .sidebar-foot {
      margin-top: auto;
      padding-top: 14px;
      border-top: 1px solid var(--line);
      display: flex;
      flex-wrap: wrap;
      gap: 8px 12px;
      font-size: 12px;
      color: var(--muted);
      padding-left: 10px;
    }
    .sidebar-foot a { color: var(--muted); font-family: var(--font-mono); font-size: 11.5px; }
    .sidebar-foot a:hover { color: var(--fg); }

    /* Main Content */
    .main {
      min-width: 0;
      padding: 28px 0 64px;
      max-width: 780px;
    }
    .shell.is-home .main { max-width: 920px; }

    /* Breadcrumb (Krug Trunk Test) */
    .crumb {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
      font-size: 12.5px;
      color: var(--muted);
      margin-bottom: 14px;
    }
    .crumb a { color: var(--muted); }
    .crumb a:hover { color: var(--fg); }
    .crumb-cur { color: var(--fg); font-weight: 500; }

    /* Sync & Action Strip */
    .doc-meta {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 10px;
      padding: 10px 14px;
      border-radius: var(--r-md);
      background: var(--surface);
      border: 1px solid var(--line);
      margin-bottom: 18px;
      font-size: 12.5px;
    }
    .doc-meta-left {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
      min-width: 0;
    }
    .source-pill {
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--fg);
      background: var(--surface-alt);
      padding: 3px 8px;
      border-radius: var(--r-sm);
      overflow-wrap: anywhere;
    }
    .sync-tag { color: var(--muted); font-size: 12px; }
    .doc-meta-right {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }
    .doc-lang-pair {
      display: inline-flex;
      background: var(--surface-alt);
      padding: 2px;
      border-radius: var(--r-pill);
      border: 1px solid var(--line);
    }
    .doc-lang-pair a, .doc-lang-pair span {
      font-size: 11.5px;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: var(--r-pill);
      color: var(--muted);
    }
    .doc-lang-pair .is-active {
      background: var(--surface);
      color: var(--fg);
    }
    .doc-lang-pair a:hover { color: var(--fg); text-decoration: none; }
    .meta-link {
      font-size: 12px;
      font-weight: 500;
      color: var(--fg);
      padding: 5px 10px;
      border-radius: var(--r-pill);
      border: 1px solid var(--line);
      background: var(--surface-alt);
      white-space: nowrap;
    }
    .meta-link:hover { border-color: var(--accent); color: var(--accent); text-decoration: none; }

    /* Language availability notice for EN-only technical docs */
    .lang-notice {
      margin-bottom: 20px;
      padding: 10px 14px;
      border-radius: var(--r-md);
      background: var(--surface-alt);
      border: 1px solid var(--line);
      font-size: 13px;
      color: var(--muted);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    .lang-notice[hidden] { display: none; }
    .lang-notice a { font-weight: 500; }

    /* Docs Home */
    .home-head h1 {
      margin: 0;
      font-size: clamp(32px, 4.5vw, 46px);
      line-height: 1.08;
      letter-spacing: -0.035em;
      font-weight: 700;
    }
    .home-head p {
      margin: 12px 0 0;
      font-size: 17px;
      color: var(--muted);
      max-width: 60ch;
    }
    .home-search-wrap {
      margin-top: 22px;
      max-width: 560px;
    }
    .home-search {
      width: 100%;
      padding: 13px 16px;
      font: 400 15px/1.3 var(--font-sans);
      border-radius: var(--r-md);
      border: 1px solid var(--line);
      background: var(--surface);
      color: var(--fg);
      box-shadow: var(--shadow-card);
    }
    .home-search::placeholder { color: var(--muted); }
    .card-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
      margin-top: 28px;
    }
    .doc-card {
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 10px;
      padding: 22px;
      border-radius: var(--r-lg);
      background: var(--surface);
      border: 1px solid var(--line);
      box-shadow: var(--shadow-card);
      color: var(--fg);
      transition: border-color 140ms ease, transform 140ms ease;
    }
    .doc-card:hover {
      border-color: var(--accent);
      transform: translateY(-1px);
      text-decoration: none;
    }
    .doc-card-kicker {
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--accent);
    }
    .doc-card h2 {
      margin: 4px 0 6px;
      font-size: 19px;
      letter-spacing: -0.02em;
      color: var(--fg);
    }
    .doc-card p {
      margin: 0;
      font-size: 14px;
      color: var(--muted);
    }
    .doc-card-path {
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--muted);
    }
    .sync-banner {
      margin-top: 28px;
      padding: 18px 20px;
      border-radius: var(--r-lg);
      background: var(--surface-alt);
      border: 1px solid var(--line);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }
    .sync-banner strong { font-size: 14px; display: block; }
    .sync-banner span { font-size: 13px; color: var(--muted); }

    /* Prose (rendered Markdown) */
    .prose h1 {
      margin: 0 0 18px;
      font-size: clamp(28px, 4vw, 38px);
      line-height: 1.12;
      letter-spacing: -0.03em;
      font-weight: 700;
    }
    .prose h2 {
      margin: 36px 0 12px;
      padding-top: 16px;
      border-top: 1px solid var(--line);
      font-size: 22px;
      line-height: 1.25;
      letter-spacing: -0.02em;
      scroll-margin-top: 72px;
    }
    .prose h3 {
      margin: 24px 0 8px;
      font-size: 17px;
      line-height: 1.3;
      letter-spacing: -0.015em;
      scroll-margin-top: 72px;
    }
    .prose h4 {
      margin: 18px 0 6px;
      font-size: 15px;
      scroll-margin-top: 72px;
    }
    .h-anchor {
      opacity: 0;
      margin-left: 6px;
      color: var(--muted);
      font-weight: 400;
      transition: opacity 120ms ease;
    }
    .prose h2:hover .h-anchor,
    .prose h3:hover .h-anchor,
    .prose h4:hover .h-anchor,
    .h-anchor:focus { opacity: 1; text-decoration: none; }
    .prose p { margin: 0 0 14px; font-size: 15.5px; color: var(--fg); }
    .prose img { max-width: 100%; height: auto; vertical-align: middle; }
    .prose ul, .prose ol { margin: 0 0 16px; padding-left: 22px; font-size: 15.5px; }
    .prose li { margin: 6px 0; }
    .prose li > ul, .prose li > ol { margin: 8px 0 6px; }
    .prose li.task-item {
      list-style: none;
      margin-left: -22px;
      display: flex;
      align-items: baseline;
      gap: 8px;
    }
    .task-box {
      font: 600 10.5px/1 var(--font-mono);
      padding: 3px 6px;
      border-radius: var(--r-sm);
      background: var(--surface-alt);
      color: var(--muted);
      border: 1px solid var(--line);
      flex: none;
    }
    .task-box.is-done {
      background: var(--accent-tint);
      color: var(--accent);
      border-color: transparent;
    }
    .prose blockquote {
      margin: 18px 0;
      padding: 14px 18px;
      border-left: 3px solid var(--accent);
      background: var(--surface-alt);
      border-radius: 0 var(--r-md) var(--r-md) 0;
    }
    .prose blockquote p:last-child { margin-bottom: 0; }
    .prose blockquote h3 { margin-top: 4px; }
    .callout-label {
      font: 600 11px/1 var(--font-mono);
      letter-spacing: 0.05em;
      color: var(--accent);
      margin-bottom: 8px;
    }
    .prose hr { border: 0; border-top: 1px solid var(--line); margin: 28px 0; }
    .prose code {
      font-family: var(--font-mono);
      font-size: 0.87em;
      background: var(--surface-alt);
      padding: 2px 6px;
      border-radius: var(--r-sm);
      overflow-wrap: anywhere;
    }
    .code-block {
      margin: 16px 0;
      border-radius: var(--r-md);
      background: var(--code-bg);
      color: var(--code-fg);
      overflow: hidden;
    }
    .code-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 8px 14px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--code-muted);
    }
    .code-copy {
      border: 1px solid rgba(255, 255, 255, 0.16);
      background: rgba(255, 255, 255, 0.08);
      color: var(--code-fg);
      font: 500 11.5px/1 var(--font-sans);
      padding: 5px 10px;
      border-radius: var(--r-pill);
      cursor: pointer;
    }
    .code-copy:hover { background: rgba(255, 255, 255, 0.16); }
    .code-block pre {
      margin: 0;
      padding: 14px 16px;
      overflow-x: auto;
      font: 400 13px/1.6 var(--font-mono);
    }
    .code-block pre code {
      background: none;
      padding: 0;
      font-size: inherit;
      color: inherit;
      overflow-wrap: normal;
    }
    .table-wrap {
      margin: 18px 0;
      overflow-x: auto;
      border: 1px solid var(--line);
      border-radius: var(--r-md);
      background: var(--surface);
    }
    .prose table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    .prose th, .prose td {
      text-align: left;
      padding: 10px 14px;
      border-bottom: 1px solid var(--line);
      vertical-align: top;
    }
    .prose thead th {
      background: var(--surface-alt);
      font-size: 12px;
      font-weight: 600;
      color: var(--muted);
    }
    .prose tbody tr:last-child td { border-bottom: 0; }

    /* Prev / Next Pagination */
    .pager {
      margin-top: 44px;
      padding-top: 24px;
      border-top: 1px solid var(--line);
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 14px;
    }
    .pager-card {
      display: flex;
      flex-direction: column;
      gap: 4px;
      padding: 16px 18px;
      border-radius: var(--r-md);
      background: var(--surface);
      border: 1px solid var(--line);
      color: var(--fg);
    }
    .pager-card:hover { border-color: var(--accent); text-decoration: none; }
    .pager-card.is-next { text-align: right; grid-column: 2; }
    .pager-dir { font-size: 11.5px; color: var(--muted); font-weight: 500; }
    .pager-title { font-size: 15px; font-weight: 600; color: var(--fg); }

    /* Right TOC */
    .toc {
      position: sticky;
      top: 72px;
      max-height: calc(100vh - 96px);
      overflow-y: auto;
      padding-left: 14px;
      border-left: 1px solid var(--line);
    }
    .toc-title {
      font-size: 11px;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--muted);
      margin: 0 0 10px;
    }
    .toc ul {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .toc a {
      display: block;
      font-size: 12.5px;
      line-height: 1.35;
      color: var(--muted);
    }
    .toc a:hover, .toc a.is-active { color: var(--accent); text-decoration: none; }
    .toc li.is-h3 { padding-left: 12px; }

    /* Mobile Drawer Backdrop (scoped strictly to <= 860px) */
    .drawer-backdrop {
      display: none;
      position: fixed;
      inset: 52px 0 0 0;
      background: rgba(0, 0, 0, 0.45);
      z-index: 30;
    }

    @media (max-width: 1180px) {
      .shell { grid-template-columns: 248px minmax(0, 1fr); }
      .toc { display: none; }
    }
    @media (max-width: 860px) {
      .menu-btn { display: inline-flex; align-items: center; }
      .drawer-backdrop.is-open { display: block; }
      .shell, .shell.is-home { grid-template-columns: minmax(0, 1fr); padding: 0 16px; }
      .sidebar {
        position: fixed;
        top: 52px;
        left: 0;
        bottom: 0;
        width: min(300px, 86vw);
        background: var(--bg);
        padding: 18px 16px 28px;
        z-index: 35;
        transform: translateX(-105%);
        transition: transform 180ms ease;
        border-right: 1px solid var(--line);
      }
      .sidebar.is-open { transform: translateX(0); }
      .card-grid, .pager { grid-template-columns: minmax(0, 1fr); }
      .pager-card.is-next { grid-column: auto; text-align: left; }
      .code-block pre { white-space: pre-wrap; overflow-wrap: anywhere; }
      .topbar-inner { padding: 0 12px; gap: 8px; }
      .brand-sep, .brand-docs { display: none; }
      .lang-select { max-width: 96px; padding: 6px 20px 6px 8px; }
      .theme-btn span { display: none; }
      .theme-btn { padding: 6px 8px; }
      .nav-tools { gap: 6px; }
    }
"""


def _safe_json_for_script(obj: Any) -> str:
    return (
        json.dumps(obj, ensure_ascii=False)
        .replace("<", "\\u003c")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def _build_script(
    search_index: list[dict[str, Any]],
    current_doc: dict[str, Any] | None,
    is_home: bool,
) -> str:
    index_json = _safe_json_for_script(search_index)
    current_json = _safe_json_for_script(current_doc)
    is_home_js = "true" if is_home else "false"
    return f"""
  <script>
    (function () {{
      const INDEX = {index_json};
      const CURRENT = {current_json};
      const IS_HOME = {is_home_js};
      const I18N = {{
        "en": {{
          docs: "Docs", menu: "Menu", search_ph: "Search docs... (/)",
          home_search_ph: "Search guides, hot reload, platform support, CLI...",
          grp_start: "Start Here", grp_arch: "Architecture & Reference",
          grp_project: "Project & Community", grp_ai: "AI & Agents",
          on_page: "On this page", edit_gh: "Edit on GitHub", raw_md: "Raw .md",
          prev: "Previous", next: "Next", synced: "Synced with GitHub main",
          copy: "Copy", copied: "Copied", copy_err: "Failed",
          empty: "No matching docs found.",
          home_h1: "Documentation",
          home_p: "Everything you need to build native Blood desktop apps. Every page syncs automatically from GitHub main.",
          sync_title: "Always in sync with GitHub",
          sync_sub: "Pushing any Markdown update to main rebuilds and publishes this portal automatically.",
          sync_btn: "Browse source on GitHub",
          k_start: "Start Here", k_arch: "Architecture", k_ref: "Reference",
          k_road: "Roadmap", k_ex: "Live Example", k_ai: "For AI Agents",
          en_only: "This technical reference is currently written in English.",
          en_only_cta: "Help translate on GitHub"
        }},
        "pt-BR": {{
          docs: "Docs", menu: "Menu", search_ph: "Buscar na docs... (/)",
          home_search_ph: "Buscar guias, hot reload, plataformas, CLI...",
          grp_start: "Comece Aqui", grp_arch: "Arquitetura e Referência",
          grp_project: "Projeto e Comunidade", grp_ai: "IA e Agentes",
          on_page: "Nesta página", edit_gh: "Editar no GitHub", raw_md: "Markdown puro",
          prev: "Anterior", next: "Próximo", synced: "Sincronizado com GitHub main",
          copy: "Copiar", copied: "Copiado", copy_err: "Erro",
          empty: "Nenhum documento encontrado.",
          home_h1: "Documentação",
          home_p: "Tudo o que você precisa para criar apps desktop nativos em Blood. Cada página atualiza automaticamente com o GitHub.",
          sync_title: "Sempre sincronizado com o GitHub",
          sync_sub: "Qualquer atualização de Markdown na branch main reconstrói e publica este portal automaticamente.",
          sync_btn: "Ver fontes no GitHub",
          k_start: "Comece Aqui", k_arch: "Arquitetura", k_ref: "Referência",
          k_road: "Roadmap", k_ex: "Exemplo ao Vivo", k_ai: "Para Agentes de IA",
          en_only: "Esta referência técnica ainda está disponível apenas em inglês no repositório.",
          en_only_cta: "Traduzir no GitHub"
        }},
        "es": {{
          docs: "Docs", menu: "Menú", search_ph: "Buscar docs... (/)",
          home_search_ph: "Buscar guías, hot reload, plataformas, CLI...",
          grp_start: "Empieza Aquí", grp_arch: "Arquitectura y Referencia",
          grp_project: "Proyecto y Comunidad", grp_ai: "IA y Agentes",
          on_page: "En esta página", edit_gh: "Editar en GitHub", raw_md: "Markdown",
          prev: "Anterior", next: "Siguiente", synced: "Sincronizado con GitHub main",
          copy: "Copiar", copied: "Copiado", copy_err: "Error",
          empty: "No se encontraron documentos.",
          home_h1: "Documentación",
          home_p: "Todo lo necesario para crear apps nativas en Blood. Cada página se sincroniza automáticamente con GitHub main.",
          sync_title: "Siempre sincronizado con GitHub",
          sync_sub: "Cada actualización de Markdown en main reconstruye y publica este portal automáticamente.",
          sync_btn: "Ver fuentes en GitHub",
          k_start: "Empieza Aquí", k_arch: "Arquitectura", k_ref: "Referencia",
          k_road: "Roadmap", k_ex: "Ejemplo", k_ai: "Para Agentes IA",
          en_only: "Esta página técnica actualmente está escrita en inglés.",
          en_only_cta: "Ayudar a traducir en GitHub"
        }},
        "zh": {{
          docs: "文档", menu: "菜单", search_ph: "搜索文档... (/)",
          home_search_ph: "搜索指南、热重载、平台支持、CLI...",
          grp_start: "快速开始", grp_arch: "架构与参考",
          grp_project: "项目与社区", grp_ai: "AI 与代理",
          on_page: "本页目录", edit_gh: "在 GitHub 编辑", raw_md: "原始 .md",
          prev: "上一页", next: "下一页", synced: "已与 GitHub main 同步",
          copy: "复制", copied: "已复制", copy_err: "失败",
          empty: "未找到匹配的文档。",
          home_h1: "文档中心",
          home_p: "构建原生 Blood 桌面应用所需的一切。每次推送到 GitHub main 都会自动更新文档。",
          sync_title: "始终与 GitHub 同步",
          sync_sub: "向 main 分支推送任何 Markdown 更新都会自动重新构建并发布此文档站点。",
          sync_btn: "在 GitHub 查看源码",
          k_start: "快速开始", k_arch: "架构", k_ref: "参考",
          k_road: "路线图", k_ex: "实时示例", k_ai: "AI 代理",
          en_only: "此技术参考目前仅提供英文版本。",
          en_only_cta: "在 GitHub 参与翻译"
        }},
        "ja": {{
          docs: "ドキュメント", menu: "メニュー", search_ph: "ドキュメント検索... (/)",
          home_search_ph: "ガイド、ホットリロード、対応OS、CLIを検索...",
          grp_start: "はじめに", grp_arch: "アーキテクチャとリファレンス",
          grp_project: "プロジェクトとコミュニティ", grp_ai: "AI とエージェント",
          on_page: "このページの内容", edit_gh: "GitHub で編集", raw_md: "Raw .md",
          prev: "前へ", next: "次へ", synced: "GitHub main と自動同期",
          copy: "コピー", copied: "コピー済み", copy_err: "失敗",
          empty: "一致するドキュメントがありません。",
          home_h1: "ドキュメント",
          home_p: "Blood でネイティブデスクトップアプリを作るための全ガイド。GitHub main の更新が自動で反映されます。",
          sync_title: "GitHub と常に同期",
          sync_sub: "main ブランチの Markdown 更新ごとにこのドキュメントサイトが自動ビルドされます。",
          sync_btn: "GitHub でソースを見る",
          k_start: "はじめに", k_arch: "アーキテクチャ", k_ref: "リファレンス",
          k_road: "ロードマップ", k_ex: "サンプル", k_ai: "AI エージェント",
          en_only: "この技術ドキュメントは現在英語で提供されています。",
          en_only_cta: "GitHub で翻訳に貢献"
        }},
        "fr": {{
          docs: "Docs", menu: "Menu", search_ph: "Rechercher... (/)",
          home_search_ph: "Rechercher guides, hot reload, plateformes, CLI...",
          grp_start: "Démarrer", grp_arch: "Architecture et Référence",
          grp_project: "Projet et Communauté", grp_ai: "IA et Agents",
          on_page: "Sur cette page", edit_gh: "Modifier sur GitHub", raw_md: "Markdown brut",
          prev: "Précédent", next: "Suivant", synced: "Synchronisé avec GitHub main",
          copy: "Copier", copied: "Copié", copy_err: "Échec",
          empty: "Aucun document trouvé.",
          home_h1: "Documentation",
          home_p: "Tout pour créer des apps desktop natives en Blood. Chaque page se synchronise automatiquement depuis GitHub main.",
          sync_title: "Toujours synchronisé avec GitHub",
          sync_sub: "Chaque mise à jour Markdown sur main reconstruit et publie ce portail automatiquement.",
          sync_btn: "Voir les sources sur GitHub",
          k_start: "Démarrer", k_arch: "Architecture", k_ref: "Référence",
          k_road: "Feuille de route", k_ex: "Exemple", k_ai: "Agents IA",
          en_only: "Cette référence technique est actuellement disponible en anglais.",
          en_only_cta: "Traduire sur GitHub"
        }},
        "de": {{
          docs: "Doku", menu: "Menü", search_ph: "Doku durchsuchen... (/)",
          home_search_ph: "Guides, Hot Reload, Plattformen, CLI suchen...",
          grp_start: "Erste Schritte", grp_arch: "Architektur & Referenz",
          grp_project: "Projekt & Community", grp_ai: "KI & Agenten",
          on_page: "Auf dieser Seite", edit_gh: "Auf GitHub bearbeiten", raw_md: "Raw .md",
          prev: "Zurück", next: "Weiter", synced: "Mit GitHub main synchronisiert",
          copy: "Kopieren", copied: "Kopiert", copy_err: "Fehler",
          empty: "Keine passenden Dokumente gefunden.",
          home_h1: "Dokumentation",
          home_p: "Alles für native Blood-Desktop-Apps. Jede Seite wird automatisch mit GitHub main synchronisiert.",
          sync_title: "Immer synchron mit GitHub",
          sync_sub: "Jedes Markdown-Update auf main baut und veröffentlicht dieses Portal automatisch neu.",
          sync_btn: "Quellen auf GitHub ansehen",
          k_start: "Erste Schritte", k_arch: "Architektur", k_ref: "Referenz",
          k_road: "Roadmap", k_ex: "Beispiel", k_ai: "KI-Agenten",
          en_only: "Diese technische Referenz liegt derzeit auf Englisch vor.",
          en_only_cta: "Auf GitHub übersetzen"
        }}
      }};

      let lang = "en";
      const langSelect = document.getElementById("lang-select");
      const searchInput = document.getElementById("doc-search");
      const homeSearch = document.getElementById("home-search");
      const resultsBox = document.getElementById("search-results");
      const homeResultsBox = document.getElementById("home-search-results");
      const navGroups = document.getElementById("nav-groups");
      const sidebar = document.getElementById("sidebar");
      const backdrop = document.getElementById("drawer-backdrop");
      const menuBtn = document.getElementById("menu-btn");
      const langNotice = document.getElementById("lang-notice");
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

      function escHtml(s) {{
        return String(s)
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;")
          .replace(/"/g, "&quot;")
          .replace(/'/g, "&#39;");
      }}

      function detectLang() {{
        try {{
          const saved = localStorage.getItem("auro_lang");
          if (saved && I18N[saved]) return saved;
        }} catch (_) {{}}
        if (CURRENT && CURRENT.lang === "pt-BR") return "pt-BR";
        const nav = (navigator.language || "en").toLowerCase();
        if (nav.startsWith("pt")) return "pt-BR";
        if (nav.startsWith("es")) return "es";
        if (nav.startsWith("zh")) return "zh";
        if (nav.startsWith("ja")) return "ja";
        if (nav.startsWith("fr")) return "fr";
        if (nav.startsWith("de")) return "de";
        return "en";
      }}

      function syncLocaleTargets(isPt) {{
        document.querySelectorAll("[data-href-en]").forEach(function (el) {{
          const href = isPt ? (el.getAttribute("data-href-pt") || el.getAttribute("data-href-en")) : el.getAttribute("data-href-en");
          if (href) el.setAttribute("href", href);
        }});
        document.querySelectorAll("[data-label-en]").forEach(function (el) {{
          const txt = isPt ? (el.getAttribute("data-label-pt") || el.getAttribute("data-label-en")) : el.getAttribute("data-label-en");
          if (txt) el.textContent = txt;
        }});
      }}

      function applyLang(next, allowRedirect) {{
        lang = I18N[next] ? next : "en";
        const isPt = lang === "pt-BR";
        const d = I18N[lang];
        if (langSelect) langSelect.value = lang;
        try {{ localStorage.setItem("auro_lang", lang); }} catch (_) {{}}

        // Auto-route bilingual docs when site language and doc language diverge
        if (allowRedirect && CURRENT && CURRENT.pair) {{
          if (isPt && CURRENT.lang !== "pt-BR") {{
            window.location.replace(CURRENT.pair + ".html" + window.location.hash);
            return;
          }}
          if (!isPt && CURRENT.lang === "pt-BR") {{
            window.location.replace(CURRENT.pair + ".html" + window.location.hash);
            return;
          }}
        }}

        document.documentElement.lang = (CURRENT && CURRENT.lang) ? CURRENT.lang : lang;
        document.querySelectorAll("[data-i18n]").forEach(function (el) {{
          const k = el.getAttribute("data-i18n");
          if (d[k]) el.textContent = d[k];
        }});
        syncLocaleTargets(isPt);
        if (searchInput) searchInput.placeholder = d.search_ph;
        if (homeSearch) homeSearch.placeholder = d.home_search_ph;
        document.querySelectorAll("[data-copy-code]").forEach(function (btn) {{
          btn.textContent = d.copy;
        }});
        if (langNotice && CURRENT) {{
          const showNotice = !CURRENT.pair && lang !== CURRENT.lang;
          langNotice.hidden = !showNotice;
        }}
        applyTheme(themeMode);
      }}

      if (langSelect) {{
        langSelect.addEventListener("change", function () {{ applyLang(langSelect.value, true); }});
      }}

      // Sync localStorage when user clicks explicit EN | PT-BR pill
      document.querySelectorAll("[data-switch-lang]").forEach(function (link) {{
        link.addEventListener("click", function () {{
          const target = link.getAttribute("data-switch-lang");
          if (target) {{
            try {{ localStorage.setItem("auro_lang", target); }} catch (_) {{}}
          }}
        }});
      }});

      // Mobile drawer
      function setDrawer(open) {{
        if (!sidebar || !backdrop || !menuBtn) return;
        sidebar.classList.toggle("is-open", open);
        backdrop.classList.toggle("is-open", open);
        menuBtn.setAttribute("aria-expanded", String(open));
      }}
      if (menuBtn) menuBtn.addEventListener("click", function () {{ setDrawer(!sidebar.classList.contains("is-open")); }});
      if (backdrop) backdrop.addEventListener("click", function () {{ setDrawer(false); }});

      // Instant full-text client-side search across titles, headings, and body
      function findHits(q) {{
        const preferPt = lang === "pt-BR";
        const scored = [];
        for (let i = 0; i < INDEX.length; i++) {{
          const doc = INDEX[i];
          // Skip alternate-language duplicate when preferred language pair exists
          if (doc.pair) {{
            if (preferPt && doc.lang !== "pt-BR") continue;
            if (!preferPt && doc.lang === "pt-BR") continue;
          }}
          const title = preferPt ? (doc.title_pt || doc.title) : doc.title;
          const summary = preferPt ? (doc.summary_pt || doc.summary) : doc.summary;
          const tLow = (title + " " + doc.source).toLowerCase();
          const sLow = summary.toLowerCase();
          if (tLow.indexOf(q) !== -1) {{
            scored.push({{ score: 300, href: doc.slug + ".html", title: title, sub: summary }});
          }} else if (sLow.indexOf(q) !== -1) {{
            scored.push({{ score: 220, href: doc.slug + ".html", title: title, sub: summary }});
          }}
          for (let j = 0; j < doc.headings.length; j++) {{
            const h = doc.headings[j];
            if (h.text.toLowerCase().indexOf(q) !== -1) {{
              scored.push({{ score: 200, href: doc.slug + ".html#" + h.id, title: h.text, sub: title + " · " + doc.source }});
            }}
          }}
          const bLow = (doc.body || "").toLowerCase();
          const pos = bLow.indexOf(q);
          if (pos !== -1) {{
            const start = Math.max(0, pos - 36);
            const end = Math.min(doc.body.length, pos + q.length + 72);
            const snip = (start > 0 ? "…" : "") + doc.body.slice(start, end).trim() + (end < doc.body.length ? "…" : "");
            scored.push({{ score: 100, href: doc.slug + ".html", title: title, sub: snip }});
          }}
        }}
        scored.sort(function (a, b) {{ return b.score - a.score; }});
        const seen = new Set();
        const dedup = [];
        for (let i = 0; i < scored.length && dedup.length < 10; i++) {{
          if (!seen.has(scored[i].href)) {{
            seen.add(scored[i].href);
            dedup.push(scored[i]);
          }}
        }}
        return dedup;
      }}

      function renderHits(container, hits) {{
        if (!container) return;
        if (!hits.length) {{
          container.innerHTML = '<div class="search-empty">' + escHtml(I18N[lang].empty) + '</div>';
          return;
        }}
        container.innerHTML = hits.map(function (h) {{
          return '<a class="search-hit" href="' + escHtml(h.href) + '">' +
            '<span class="search-hit-title">' + escHtml(h.title) + '</span>' +
            '<span class="search-hit-sub">' + escHtml(h.sub) + '</span></a>';
        }}).join("");
      }}

      function runSearch(raw) {{
        const q = raw.trim().toLowerCase();
        if (!q) {{
          if (resultsBox) {{ resultsBox.hidden = true; resultsBox.innerHTML = ""; }}
          if (homeResultsBox) {{ homeResultsBox.hidden = true; homeResultsBox.innerHTML = ""; }}
          if (navGroups) navGroups.hidden = false;
          return;
        }}
        const hits = findHits(q);
        if (navGroups) navGroups.hidden = true;
        if (resultsBox) {{
          resultsBox.hidden = false;
          renderHits(resultsBox, hits);
        }}
        if (homeResultsBox) {{
          homeResultsBox.hidden = false;
          renderHits(homeResultsBox, hits);
        }}
      }}

      function bindSearchInput(inp) {{
        if (!inp) return;
        inp.addEventListener("input", function () {{
          if (searchInput && inp !== searchInput) searchInput.value = inp.value;
          if (homeSearch && inp !== homeSearch) homeSearch.value = inp.value;
          runSearch(inp.value);
        }});
        inp.addEventListener("keydown", function (e) {{
          if (e.key === "Escape") {{
            if (searchInput) searchInput.value = "";
            if (homeSearch) homeSearch.value = "";
            runSearch("");
            inp.blur();
          }} else if (e.key === "Enter") {{
            const box = (inp === homeSearch && homeResultsBox) ? homeResultsBox : resultsBox;
            const first = box && box.querySelector("a.search-hit");
            if (first) window.location.href = first.getAttribute("href");
          }}
        }});
      }}
      bindSearchInput(searchInput);
      bindSearchInput(homeSearch);

      document.addEventListener("keydown", function (e) {{
        const active = document.activeElement;
        const inField = active && (
          active.tagName === "INPUT" ||
          active.tagName === "TEXTAREA" ||
          active.tagName === "SELECT" ||
          active.isContentEditable
        );
        const isSlash = e.key === "/" && !e.ctrlKey && !e.metaKey && !e.altKey;
        const isCmdK = (e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k";
        if ((isSlash && !inField) || isCmdK) {{
          e.preventDefault();
          const target = (IS_HOME && homeSearch) ? homeSearch : searchInput;
          if (target) {{
            if (window.innerWidth <= 860 && target === searchInput) setDrawer(true);
            target.focus();
            target.select();
          }}
        }} else if (e.key === "Escape") {{
          setDrawer(false);
        }}
      }});

      // Copy buttons on all code blocks
      document.querySelectorAll("[data-copy-code]").forEach(function (btn) {{
        btn.addEventListener("click", function () {{
          const block = btn.closest(".code-block");
          const code = block ? block.querySelector("pre code") : null;
          if (!code) return;
          const txt = code.textContent || "";
          const d = I18N[lang];
          if (navigator.clipboard && navigator.clipboard.writeText) {{
            navigator.clipboard.writeText(txt).then(function () {{
              btn.textContent = d.copied;
              setTimeout(function () {{ btn.textContent = I18N[lang].copy; }}, 1600);
            }}, function () {{
              btn.textContent = d.copy_err;
              setTimeout(function () {{ btn.textContent = I18N[lang].copy; }}, 1600);
            }});
          }} else {{
            btn.textContent = d.copy_err;
            setTimeout(function () {{ btn.textContent = I18N[lang].copy; }}, 1600);
          }}
        }});
      }});

      // Active TOC highlight on scroll
      const tocLinks = Array.from(document.querySelectorAll(".toc a"));
      if (tocLinks.length && "IntersectionObserver" in window) {{
        const map = new Map();
        tocLinks.forEach(function (a) {{
          const id = (a.getAttribute("href") || "").slice(1);
          const el = document.getElementById(id);
          if (el) map.set(el, a);
        }});
        const io = new IntersectionObserver(function (entries) {{
          entries.forEach(function (entry) {{
            if (entry.isIntersecting) {{
              tocLinks.forEach(function (a) {{ a.classList.remove("is-active"); }});
              const link = map.get(entry.target);
              if (link) link.classList.add("is-active");
            }}
          }});
        }}, {{ rootMargin: "-72px 0px -70% 0px" }});
        map.forEach(function (_, el) {{ io.observe(el); }});
      }}

      applyLang(detectLang(), true);
    }})();
  </script>
"""


def _build_sidebar(active_slug: str | None) -> str:
    highlight_slug = active_slug
    if active_slug and active_slug in SLUG_TO_SPEC and not SLUG_TO_SPEC[active_slug].in_sidebar:
        highlight_slug = SLUG_TO_SPEC[active_slug].pair_slug

    group_blocks: list[str] = []
    for gid, gtitle in GROUPS:
        items = [d for d in DOC_SPECS if d.group == gid and d.in_sidebar]
        lis: list[str] = []
        for d in items:
            cur = ' aria-current="page"' if d.slug == highlight_slug else ""
            href_en = f"{d.slug}.html"
            href_pt = f"{d.pair_slug}.html" if d.pair_slug else href_en
            lbl_en = html.escape(d.title, quote=True)
            lbl_pt = html.escape(d.title_pt or d.title, quote=True)
            lis.append(
                f'<li><a href="{href_en}" data-href-en="{href_en}" data-href-pt="{href_pt}" '
                f'data-label-en="{lbl_en}" data-label-pt="{lbl_pt}"{cur}>{html.escape(d.title)}</a></li>'
            )
        group_blocks.append(
            f'<div class="nav-group">'
            f'<div class="nav-group-title" data-i18n="grp_{gid}">{html.escape(gtitle)}</div>'
            f'<ul class="nav-list">{"".join(lis)}</ul>'
            f"</div>"
        )

    return f"""
    <aside class="sidebar" id="sidebar" aria-label="Documentation navigation">
      <div class="search-box">
        <input id="doc-search" class="search-input" type="search" placeholder="Search docs... (/)" autocomplete="off" aria-label="Search documentation">
        <span class="search-kbd" aria-hidden="true">/</span>
      </div>
      <div id="search-results" class="search-results" hidden aria-live="polite"></div>
      <nav id="nav-groups" class="nav-groups" aria-label="Documentation sections">
        {"".join(group_blocks)}
      </nav>
      <div class="sidebar-foot">
        <a href="../llms.txt">/llms.txt</a>
        <a href="../llms-full.txt">/llms-full.txt</a>
      </div>
    </aside>
"""


def _build_shell(
    *,
    title: str,
    description: str,
    canonical: str,
    repo_url: str,
    active_slug: str | None,
    page_lang: str,
    main_html: str,
    toc_html: str,
    search_index: list[dict[str, Any]],
    current_doc: dict[str, Any] | None,
    is_home: bool = False,
) -> str:
    shell_cls = "shell is-home" if is_home else "shell"
    return f"""<!doctype html>
<html lang="{html.escape(page_lang, quote=True)}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} &mdash; Auro-Blood Docs</title>
  <meta name="description" content="{html.escape(description)}">
  <meta name="theme-color" content="#fbfbfd" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#000000" media="(prefers-color-scheme: dark)">
  <link rel="canonical" href="{html.escape(canonical, quote=True)}">
  <script>try{{var t=localStorage.getItem("auro_theme");if(t==="light"||t==="dark")document.documentElement.setAttribute("data-theme",t);}}catch(_){{}}</script>
  <style>{_build_css()}</style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand-group">
        <button type="button" id="menu-btn" class="menu-btn" aria-expanded="false" aria-controls="sidebar" data-i18n="menu">Menu</button>
        <a class="brand" href="../index.html">
          <span class="brand-mark" aria-hidden="true"></span>
          <span>Auro-Blood</span>
        </a>
        <span class="brand-sep" aria-hidden="true">/</span>
        <a class="brand-docs" href="index.html" data-i18n="docs">Docs</a>
      </div>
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
        <a class="nav-cta" href="{html.escape(repo_url, quote=True)}">GitHub</a>
      </div>
    </div>
  </header>

  <div id="drawer-backdrop" class="drawer-backdrop"></div>

  <div class="{shell_cls}">
    {_build_sidebar(active_slug)}
    <main class="main">
      {main_html}
    </main>
    {toc_html}
  </div>
  {_build_script(search_index, current_doc, is_home=is_home)}
</body>
</html>
"""


def build_docs_portal(
    root: pathlib.Path, out_dir: pathlib.Path, site_url: str, repo_url: str
) -> list[str]:
    """Generate `_site/docs/index.html` and `_site/docs/<slug>.html` for all repo docs."""
    docs_out = out_dir / "docs"
    docs_out.mkdir(parents=True, exist_ok=True)

    head_sha = _git_output(root, ["rev-parse", "--short", "HEAD"]) or "main"

    rendered_pages: dict[str, tuple[str, list[dict[str, Any]], str]] = {}
    search_index: list[dict[str, Any]] = []

    for spec in DOC_SPECS:
        src_path = root / spec.source
        if not src_path.exists():
            continue
        md_text = src_path.read_text(encoding="utf-8")
        body_html, headings = render_markdown(md_text, spec.source, repo_url)
        updated = _git_output(root, ["log", "-1", "--format=%cs", "--", spec.source])
        rendered_pages[spec.slug] = (body_html, headings, updated)
        search_index.append(
            {
                "slug": spec.slug,
                "lang": spec.lang,
                "pair": spec.pair_slug,
                "title": spec.title,
                "title_pt": spec.title_pt or spec.title,
                "summary": spec.summary,
                "summary_pt": spec.summary_pt or spec.summary,
                "source": spec.source,
                "headings": headings[:28],
                "body": _plain_search_body(md_text),
            }
        )

    sidebar_order = [d for d in DOC_SPECS if d.in_sidebar and d.slug in rendered_pages]
    group_labels = dict(GROUPS)
    generated_urls: list[str] = ["docs/"]

    # 1. Docs Home (`_site/docs/index.html`)
    quick_cards = [
        ("k_start", "Start Here", SLUG_TO_SPEC["overview"]),
        ("k_arch", "Architecture", SLUG_TO_SPEC["hot-reload"]),
        ("k_ref", "Reference", SLUG_TO_SPEC["platform-support"]),
        ("k_road", "Roadmap", SLUG_TO_SPEC["roadmap"]),
        ("k_ex", "Live Example", SLUG_TO_SPEC["example-hot-ui"]),
        ("k_ai", "For AI Agents", SLUG_TO_SPEC["agents"]),
    ]
    cards_parts: list[str] = []
    for k_i18n, kicker, spec in quick_cards:
        if spec.slug not in rendered_pages:
            continue
        pair = SLUG_TO_SPEC.get(spec.pair_slug) if spec.pair_slug else None
        href_en = f"{spec.slug}.html"
        href_pt = f"{pair.slug}.html" if pair and pair.slug in rendered_pages else href_en
        path_pt = pair.source if pair and pair.slug in rendered_pages else spec.source
        cards_parts.append(
            f'<a class="doc-card" href="{href_en}" data-href-en="{href_en}" data-href-pt="{href_pt}">'
            f'<div><span class="doc-card-kicker" data-i18n="{k_i18n}">{html.escape(kicker)}</span>'
            f'<h2 data-label-en="{html.escape(spec.title, quote=True)}" data-label-pt="{html.escape(spec.title_pt or spec.title, quote=True)}">{html.escape(spec.title)}</h2>'
            f'<p data-label-en="{html.escape(spec.summary, quote=True)}" data-label-pt="{html.escape(spec.summary_pt or spec.summary, quote=True)}">{html.escape(spec.summary)}</p></div>'
            f'<span class="doc-card-path" data-label-en="{html.escape(spec.source, quote=True)}" data-label-pt="{html.escape(path_pt, quote=True)}">{html.escape(spec.source)}</span>'
            f"</a>"
        )

    home_main = f"""
      <div class="home-head">
        <h1 data-i18n="home_h1">Documentation</h1>
        <p data-i18n="home_p">Everything you need to build native Blood desktop apps. Every page syncs automatically from GitHub main.</p>
        <div class="home-search-wrap">
          <input id="home-search" class="home-search" type="search" placeholder="Search guides, hot reload, platform support, CLI..." autocomplete="off" aria-label="Search documentation">
          <div id="home-search-results" class="home-search-results" hidden aria-live="polite"></div>
        </div>
      </div>
      <div class="card-grid">
        {"".join(cards_parts)}
      </div>
      <div class="sync-banner">
        <div>
          <strong data-i18n="sync_title">Always in sync with GitHub</strong>
          <span data-i18n="sync_sub">Pushing any Markdown update to main rebuilds and publishes this portal automatically.</span>
        </div>
        <a class="meta-link" href="{html.escape(repo_url, quote=True)}/tree/main" target="_blank" rel="noopener">
          <span data-i18n="sync_btn">Browse source on GitHub</span> &middot; {html.escape(head_sha)}
        </a>
      </div>
    """
    (docs_out / "index.html").write_text(
        _build_shell(
            title="Documentation",
            description="Auro-Blood documentation portal — synced automatically from GitHub main.",
            canonical=f"{site_url}/docs/",
            repo_url=repo_url,
            active_slug=None,
            page_lang="en",
            main_html=home_main,
            toc_html="",
            search_index=search_index,
            current_doc=None,
            is_home=True,
        ),
        encoding="utf-8",
    )

    # 2. Individual Doc Pages (`_site/docs/<slug>.html`)
    for spec in DOC_SPECS:
        if spec.slug not in rendered_pages:
            continue
        body_html, headings, updated = rendered_pages[spec.slug]
        generated_urls.append(f"docs/{spec.slug}.html")
        is_pt_page = spec.lang == "pt-BR"

        # Bilingual EN | PT-BR pill when a pair exists
        pair_html = ""
        if spec.pair_slug and spec.pair_slug in rendered_pages:
            if spec.lang == "en":
                pair_html = (
                    '<div class="doc-lang-pair" role="group" aria-label="Document language">'
                    '<span class="is-active">EN</span>'
                    f'<a href="{spec.pair_slug}.html" data-switch-lang="pt-BR">PT-BR</a>'
                    "</div>"
                )
            else:
                pair_html = (
                    '<div class="doc-lang-pair" role="group" aria-label="Document language">'
                    f'<a href="{spec.pair_slug}.html" data-switch-lang="en">EN</a>'
                    '<span class="is-active">PT-BR</span>'
                    "</div>"
                )

        # Previous / Next in sidebar order (resolved to PT-BR pair when on PT-BR page)
        canonical_slug = spec.slug if spec.in_sidebar else spec.pair_slug
        prev_spec = next_spec = None
        for idx, item in enumerate(sidebar_order):
            if item.slug == canonical_slug:
                if idx > 0:
                    prev_spec = sidebar_order[idx - 1]
                if idx + 1 < len(sidebar_order):
                    next_spec = sidebar_order[idx + 1]
                break

        def render_pager_card(target: DocSpec, direction: str, is_next: bool) -> str:
            href_en = f"{target.slug}.html"
            href_pt = (
                f"{target.pair_slug}.html"
                if target.pair_slug and target.pair_slug in rendered_pages
                else href_en
            )
            href = href_pt if is_pt_page else href_en
            lbl_en = target.title
            lbl_pt = target.title_pt or target.title
            lbl = lbl_pt if is_pt_page else lbl_en
            cls = "pager-card is-next" if is_next else "pager-card"
            dir_text = "Next" if is_next else "Previous"
            return (
                f'<a class="{cls}" href="{href}" data-href-en="{href_en}" data-href-pt="{href_pt}">'
                f'<span class="pager-dir" data-i18n="{direction}">{dir_text}</span>'
                f'<span class="pager-title" data-label-en="{html.escape(lbl_en, quote=True)}" data-label-pt="{html.escape(lbl_pt, quote=True)}">{html.escape(lbl)}</span>'
                "</a>"
            )

        pager_parts: list[str] = []
        if prev_spec:
            pager_parts.append(render_pager_card(prev_spec, "prev", False))
        if next_spec:
            pager_parts.append(render_pager_card(next_spec, "next", True))
        pager_html = f'<nav class="pager" aria-label="Pagination">{"".join(pager_parts)}</nav>' if pager_parts else ""

        sync_suffix = f" &middot; {html.escape(head_sha)}" + (f" &middot; {html.escape(updated)}" if updated else "")
        edit_url = f"{repo_url}/edit/main/{spec.source}"
        raw_href = f"../{spec.source}"
        group_name = group_labels.get(spec.group, "Docs")
        en_only_notice = ""
        if not spec.pair_slug:
            en_only_notice = (
                '<div id="lang-notice" class="lang-notice" hidden>'
                '<span data-i18n="en_only">This technical reference is currently written in English.</span>'
                f'<a href="{html.escape(edit_url, quote=True)}" target="_blank" rel="noopener" data-i18n="en_only_cta">Help translate on GitHub</a>'
                "</div>"
            )

        main_html = f"""
      <nav class="crumb" aria-label="Breadcrumb">
        <a href="index.html" data-i18n="docs">Docs</a>
        <span aria-hidden="true">/</span>
        <span data-i18n="grp_{spec.group}">{html.escape(group_name)}</span>
        <span aria-hidden="true">/</span>
        <span class="crumb-cur" data-label-en="{html.escape(spec.title, quote=True)}" data-label-pt="{html.escape(spec.title_pt or spec.title, quote=True)}">{html.escape(spec.title)}</span>
      </nav>
      <div class="doc-meta">
        <div class="doc-meta-left">
          <span class="source-pill">{html.escape(spec.source)}</span>
          <span class="sync-tag"><span data-i18n="synced">Synced with GitHub main</span>{sync_suffix}</span>
        </div>
        <div class="doc-meta-right">
          {pair_html}
          <a class="meta-link" href="{html.escape(edit_url, quote=True)}" target="_blank" rel="noopener" data-i18n="edit_gh">Edit on GitHub</a>
          <a class="meta-link" href="{html.escape(raw_href, quote=True)}" data-i18n="raw_md">Raw .md</a>
        </div>
      </div>
      {en_only_notice}
      <article class="prose" lang="{html.escape(spec.lang, quote=True)}">
        {body_html}
      </article>
      {pager_html}
        """

        if headings:
            toc_items = "".join(
                f'<li class="{"is-h3" if h["level"] == 3 else "is-h2"}">'
                f'<a href="#{h["id"]}">{html.escape(h["text"])}</a></li>'
                for h in headings
            )
            toc_html = (
                '<aside class="toc" aria-label="On this page">'
                '<div class="toc-title" data-i18n="on_page">On this page</div>'
                f"<ul>{toc_items}</ul>"
                "</aside>"
            )
        else:
            toc_html = '<aside class="toc" aria-hidden="true"></aside>'

        (docs_out / f"{spec.slug}.html").write_text(
            _build_shell(
                title=spec.title,
                description=spec.summary,
                canonical=f"{site_url}/docs/{spec.slug}.html",
                repo_url=repo_url,
                active_slug=spec.slug,
                page_lang=spec.lang,
                main_html=main_html,
                toc_html=toc_html,
                search_index=search_index,
                current_doc={
                    "slug": spec.slug,
                    "lang": spec.lang,
                    "pair": spec.pair_slug if (spec.pair_slug and spec.pair_slug in rendered_pages) else None,
                },
                is_home=False,
            ),
            encoding="utf-8",
        )

    return generated_urls
