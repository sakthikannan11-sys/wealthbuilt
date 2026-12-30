"""Wealthbuilt site.

  content/   guides, one Markdown file each
  static/    CSS, JavaScript, and images
  templates/ blank guide

  python serve.py         local preview at http://127.0.0.1:4173
  python serve.py build   write the public site to dist/
"""

from __future__ import annotations

import html
import json
import os
import re
import shutil
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
STATIC = ROOT / "static"
DIST = ROOT / "dist"
HOST = "127.0.0.1"
PORT = 4173
SITE_NAME = "Wealthbuilt"
TAGLINE = "Money rules, shown in rupees."
PROMISE = (
    "Short playbooks on budgeting, debt, insurance, investing, retirement, and tax. "
    "One worked rupee example in each guide."
)
HOME_QUOTES = [
    "Insurance is more important than Investing...",
    "Build your Emergency Fund in parallel - it comes first when life hits today...",
    "Consistent Investing turns ordinary months in to Lasting Freedom...",
    "Start today while the goal feels distant - quiet decades turn small habits into real options...",
]
PUBLIC_ORIGIN = "https://wealthbuilt.vercel.app"

WRAP = "mx-auto w-[min(1080px,calc(100%-2rem))]"
CARD = "block rounded-xl border border-zinc-200 bg-white px-[1.05rem] py-4 text-inherit no-underline shadow-sm hover:border-indigo-200"
META = "m-0 text-[0.86rem] text-zinc-500"
CARD_TITLE = "my-1 font-serif text-xl leading-tight tracking-tight text-zinc-950"
CARD_TEXT = "m-0 text-zinc-500"
EYEBROW = "mb-2 text-[0.78rem] font-semibold tracking-[0.16em] text-indigo-700 uppercase"
HERO_EYEBROW = "mb-2 text-[0.78rem] font-semibold tracking-[0.16em] text-amber-100 uppercase"
NAV = "rounded-lg px-2 py-1 text-[0.9rem] font-semibold no-underline"
NAV_TOP = NAV + " text-white/95 hover:bg-white/15 hover:text-white aria-[current=page]:bg-white/15 aria-[current=page]:text-white"
NAV_PANEL = NAV + " text-zinc-900 hover:bg-indigo-50 hover:text-indigo-700 aria-[current=page]:bg-indigo-50 aria-[current=page]:text-indigo-700"
SUMMARY = "cursor-pointer list-none rounded-lg px-2 py-1 text-[0.9rem] font-semibold text-white/95 after:ml-0.5 after:text-xs after:content-['▾'] open:bg-white/15 open:text-white group-[.current]:bg-white/15 group-[.current]:text-white [&::-webkit-details-marker]:hidden"
PANEL = "nav-drop-panel absolute top-[calc(100%+0.35rem)] left-0 z-30 grid min-w-52 rounded-xl bg-white p-1.5 shadow-[0_12px_30px_rgba(9,9,11,0.16)]"
SECTION = WRAP + " py-3.5"
SECTION_TITLE = "mb-4 font-serif text-[1.8rem] leading-tight tracking-tight text-zinc-950"
ARTICLE = "prose prose-zinc mx-auto w-[min(740px,calc(100%-2rem))] max-w-none py-9 prose-headings:font-serif prose-headings:tracking-tight prose-a:text-indigo-700"
ARTICLE_WIDE = "prose prose-zinc mx-auto w-[min(1080px,calc(100%-2rem))] max-w-none py-9 prose-headings:font-serif prose-headings:tracking-tight prose-a:text-indigo-700"
QUESTION = "my-5 rounded-xl border border-zinc-200 border-l-4 border-l-violet-600 bg-white px-4 py-3.5"
VERIFY = "my-5 rounded-xl border border-zinc-200 bg-amber-50 px-4 py-3.5"
CHIP = "cursor-pointer rounded-full border border-indigo-200 bg-white px-3 py-1 text-[0.85rem] text-indigo-800 hover:border-violet-600 hover:text-violet-800 aria-pressed:border-indigo-700 aria-pressed:bg-indigo-700 aria-pressed:text-white"
FIELD = "m-0 rounded-xl border border-indigo-100 bg-violet-50 px-3 pt-2 pb-3"
NOTE = "my-1 text-[0.82rem] text-zinc-600"

CATEGORIES = [
    ("budgeting", "Budgeting"),
    ("debt-management", "Debt Management"),
    ("insurance", "Insurance"),
    ("investments", "Investments"),
    ("emergency-fund", "Emergency Fund"),
    ("post-office", "Post Office Schemes"),
    ("bond-investing", "Bond Investing"),
    ("mutual-funds", "Mutual Funds"),
    ("stock-investing", "Stock Investing"),
    ("passive-vs-active", "Passive Income vs Active Income"),
    ("retirement", "Retirement"),
    ("tax-planning", "Tax Planning"),
]
CATEGORY_NAMES = dict(CATEGORIES)
CATEGORY_BLURBS = {
    "budgeting": "From a CTC to the rupees left to assign.",
    "debt-management": "Interest and GST when a card balance stays unpaid.",
    "insurance": "Life cover, health cover, and an endowment plan on the same premium.",
    "investments": "An emergency fund, post office schemes, bonds, mutual funds, a share trade, and passive income versus active income.",
    "emergency-fund": "Three and six months of the same household bills, as money you can reach.",
    "passive-vs-active": "One month of salary beside the interest on ₹10 lakh.",
    "mutual-funds": "Directory labels, debt funds, equity funds, and the size-band rule.",
    "stock-investing": "What a delivery trade costs when the price does not move.",
    "post-office": "India Post schemes, and what ₹1 lakh earns.",
    "bond-investing": "Bond types, what ₹1 lakh earns, and a sample filter.",
    "retirement": "Today's spending grown forward, then turned into a corpus.",
    "tax-planning": "One salary, one tax year, from gross pay to cess.",
}
NESTED_GUIDES = {
    "investments": ("emergency-fund", "post-office", "bond-investing", "mutual-funds", "stock-investing", "passive-vs-active"),
}
MENU_CHILDREN = {
    "investments": [
        ("/investments", "Overview"),
        ("/emergency-fund", "Emergency Fund"),
        ("/post-office", "Post Office Schemes"),
        ("/bond-investing", "Bond Investing"),
        ("/mutual-funds", "Mutual Funds"),
        ("/stock-investing", "Stock Investing"),
        ("/passive-vs-active", "Passive Income vs Active Income"),
    ],
    "insurance": [
        ("/insurance", "Overview"),
        ("/insurance/why-pure-term-insurance-matters", "Pure term insurance"),
        ("/insurance/why-pure-health-insurance-matters", "Health insurance"),
        ("/insurance/why-avoid-endowment-plans", "Avoid endowment plans"),
    ],
}
TOP_NAV = [
    item
    for item in CATEGORIES
    if item[0] not in ("emergency-fund", "passive-vs-active", "mutual-funds", "stock-investing", "post-office", "bond-investing")
]
START_HERE = [
    ("from-ctc-to-the-money-you-can-assign", "budgeting"),
    ("credit-card-interest-one-month", "debt-management"),
    ("life-and-general-insurance-india", "insurance"),
    ("term-health-endowment-same-premium", "insurance"),
    ("why-pure-term-insurance-matters", "insurance"),
    ("why-pure-health-insurance-matters", "insurance"),
    ("why-avoid-endowment-plans", "insurance"),
    ("six-months-of-bills", "emergency-fund"),
    ("post-office-savings-schemes", "post-office"),
    ("types-of-bonds-in-india", "bond-investing"),
    ("what-one-lakh-earns-in-three-bonds", "bond-investing"),
    ("expense-ratio-10-year-sip", "mutual-funds"),
    ("mutual-fund-category-list", "mutual-funds"),
    ("types-of-mutual-funds", "mutual-funds"),
    ("types-of-debt-mutual-funds", "mutual-funds"),
    ("types-of-equity-mutual-funds", "mutual-funds"),
    ("large-mid-small-flexi-multicap", "mutual-funds"),
    ("delivery-trade-charges", "stock-investing"),
    ("salary-beside-interest", "passive-vs-active"),
    ("fire-number-from-annual-expenses", "retirement"),
    ("salary-tax-tax-year-2026-27", "tax-planning"),
]
GUIDE_GROUP_FOR = {
    "budgeting": "Budgeting",
    "debt-management": "Debt Management",
    "insurance": "Insurance",
    "investments": "Investments",
    "emergency-fund": "Emergency Fund",
    "passive-vs-active": "Passive Income vs Active Income",
    "mutual-funds": "Mutual Funds",
    "stock-investing": "Stock Investing",
    "post-office": "Post Office Schemes",
    "bond-investing": "Bond Investing",
    "retirement": "Retirement",
    "tax-planning": "Tax Planning",
}

DISCLAIMER = (
    "Educational content only. Not a SEBI-registered investment advisor, "
    "tax practitioner, or insurance broker. Consult a qualified professional "
    "before making financial decisions."
)

LINK = re.compile(r"\*\*(.+?)\*\*|`([^`]+)`|\[([^\]]+)\]\(([^)]+)\)", re.S)


def unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_frontmatter(text: str) -> tuple[dict, str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    raw = text[3:end]
    body = text[end + 4 :].lstrip("\n")
    data: dict = {}
    key = None
    for line in raw.splitlines():
        if not line.strip():
            continue
        if line.startswith("  - ") and key:
            data.setdefault(key, [])
            if not isinstance(data[key], list):
                data[key] = []
            data[key].append(unquote(line[4:]))
            continue
        if ":" not in line:
            continue
        name, value = line.split(":", 1)
        key = name.strip()
        value = value.strip()
        if value == "[]":
            data[key] = []
        elif value == "true":
            data[key] = True
        elif value == "false":
            data[key] = False
        else:
            data[key] = unquote(value)
    return data, body


def rewrite_href(url: str) -> str:
    if url.startswith(("http://", "https://", "mailto:", "#")):
        return url
    path, _, anchor = url.partition("#")
    parts = [part for part in path.split("/") if part not in ("", ".")]
    while parts and parts[0] == "..":
        parts.pop(0)
    if parts and parts[-1].endswith(".md"):
        parts[-1] = parts[-1][:-3]
    if parts in (["start-here", "index"], ["index"]):
        target = "/start-here"
    elif not parts:
        target = "/"
    else:
        target = "/" + "/".join(parts)
    return target + (f"#{anchor}" if anchor else "")


def inline(raw: str) -> str:
    pieces = []
    position = 0
    for match in LINK.finditer(raw):
        pieces.append(html.escape(raw[position : match.start()]))
        if match.group(1) is not None:
            pieces.append(f"<strong>{html.escape(match.group(1))}</strong>")
        elif match.group(2) is not None:
            pieces.append(f"<code>{html.escape(match.group(2))}</code>")
        else:
            href = html.escape(rewrite_href(match.group(4)), quote=True)
            pieces.append(f'<a href="{href}">{html.escape(match.group(3))}</a>')
        position = match.end()
    pieces.append(html.escape(raw[position:]))
    return "".join(pieces)


def render_markdown(text: str) -> str:
    lines = text.replace("\r\n", "\n").split("\n")
    html_parts: list[str] = []
    index = 0

    def paragraph(block: list[str]) -> None:
        if block:
            html_parts.append(f"<p>{inline(' '.join(block))}</p>")

    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        if not stripped:
            index += 1
            continue
        if stripped == "---":
            html_parts.append("<hr>")
            index += 1
            continue
        if stripped.startswith("|"):
            rows = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                cells = [cell.strip() for cell in lines[index].strip().strip("|").split("|")]
                if not all(set(cell) <= set("-: ") for cell in cells):
                    rows.append(cells)
                index += 1
            if rows:
                head, *body = rows
                rendered = ["<table><thead><tr>"]
                rendered.extend(f"<th>{inline(cell)}</th>" for cell in head)
                rendered.append("</tr></thead><tbody>")
                for row in body:
                    rendered.append("<tr>")
                    rendered.extend(f"<td>{inline(cell)}</td>" for cell in row)
                    rendered.append("</tr>")
                rendered.append("</tbody></table>")
                html_parts.append("".join(rendered))
            continue
        if stripped.startswith("#"):
            level = len(stripped) - len(stripped.lstrip("#"))
            level = min(max(level, 1), 3)
            html_parts.append(f"<h{level}>{inline(stripped[level:].strip())}</h{level}>")
            index += 1
            continue
        if re.match(r"[-*] ", stripped):
            items = []
            while index < len(lines) and re.match(r"\s*[-*] ", lines[index]):
                items.append(re.sub(r"^\s*[-*] ", "", lines[index]))
                index += 1
            html_parts.append("<ul>" + "".join(f"<li>{inline(item)}</li>" for item in items) + "</ul>")
            continue
        if re.match(r"\d+\. ", stripped):
            items = []
            while index < len(lines) and re.match(r"\s*\d+\. ", lines[index]):
                items.append(re.sub(r"^\s*\d+\. ", "", lines[index]))
                index += 1
            html_parts.append("<ol>" + "".join(f"<li>{inline(item)}</li>" for item in items) + "</ol>")
            continue
        block = []
        while index < len(lines) and lines[index].strip() and not lines[index].strip().startswith(("#", "|", "- ", "* ")) and lines[index].strip() != "---" and not re.match(r"\d+\. ", lines[index].strip()):
            block.append(lines[index].strip())
            index += 1
        paragraph(block)
    return "\n".join(html_parts)


def load_posts() -> list[dict]:
    posts = []
    for slug, name in CATEGORIES:
        folder = CONTENT / slug
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.md")):
            meta, body = parse_frontmatter(path.read_text(encoding="utf-8"))
            posts.append(
                {
                    "slug": path.stem,
                    "category_slug": slug,
                    "category": meta.get("category") or name,
                    "title": meta.get("title") or path.stem,
                    "series": meta.get("series") or "",
                    "published": meta.get("published") or "",
                    "last_updated": meta.get("last_updated") or "",
                    "read_time": meta.get("read_time") or "",
                    "description": meta.get("description") or "",
                    "reader_question": meta.get("reader_question") or "",
                    "sources": meta.get("sources") or [],
                    "verify": meta.get("verify_before_publish") or [],
                    "draft": bool(meta.get("draft")),
                    "body": body,
                    "url": f"/{slug}/{path.stem}",
                }
            )
    return posts


def load_page(relative: str) -> tuple[dict, str]:
    meta, body = parse_frontmatter((CONTENT / relative).read_text(encoding="utf-8"))
    return meta, body


def path_is_current(path: str, current: str) -> bool:
    return current == path or current.startswith(path + "/")


def nav_link(href: str, name: str, current: str, panel: bool = False) -> str:
    path = href.strip("/")
    current_attr = ' aria-current="page"' if current == path else ""
    test_id = "nav-" + path.replace("/", "-")
    classes = NAV_PANEL if panel else NAV_TOP
    return f'<a class="{classes}" href="{href}" data-testid="{test_id}"{current_attr}>{html.escape(name)}</a>'


def navigation(current: str) -> str:
    items = [f'<a class="{NAV_TOP}" href="/start-here" data-testid="nav-start-here">Start Here</a>']
    for slug, name in TOP_NAV:
        children = MENU_CHILDREN.get(slug)
        if not children:
            items.append(nav_link(f"/{slug}", name, current))
            continue
        child_paths = [href.strip("/") for href, _label in children]
        parent_on = path_is_current(slug, current) or any(path_is_current(path, current) for path in child_paths)
        open_class = " current" if parent_on else ""
        links = "".join(nav_link(href, label, current, panel=True) for href, label in children)
        items.append(
            f'<details class="nav-drop group relative{open_class}">'
            f'<summary class="{SUMMARY}" data-testid="nav-{slug}-menu">{html.escape(name)}</summary>'
            f'<div class="{PANEL}">{links}</div>'
            f"</details>"
        )
    items.append(nav_link("/roadmap", "Roadmap", current))
    return "".join(items)


def page(title: str, body: str, posts: list[dict], current: str = "") -> str:
    nav = navigation(current)
    index = [
        {
            "title": post["title"],
            "url": post["url"],
            "category": post["category"],
            "series": post["series"],
            "description": post["description"],
        }
        for post in posts
    ]
    index.append(
        {
            "title": "Filter a sample bond list",
            "url": "/bond-investing/filter-a-bond-list",
            "category": "Bond Investing",
            "series": "Practice screen",
            "description": "Yield, time left, payment frequency, security, rating, and redemption, on sample rows.",
        }
    )
    index.append(
        {
            "title": "Finance roadmap",
            "url": "/roadmap",
            "category": "Start Here",
            "series": "Path",
            "description": "Four phases and eleven steps, with a gate before the next phase.",
        }
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)} · {SITE_NAME}</title>
  <meta name="description" content="{html.escape(TAGLINE + " " + PROMISE)}">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&amp;family=Newsreader:opsz,wght@6..72,500;6..72,650;6..72,700&amp;display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/style.css?v=roadmap5">
</head>
<body class="bg-gradient-to-br from-amber-50 via-rose-50 to-sky-100 bg-fixed font-sans text-[1.05rem] leading-relaxed text-zinc-700">
  <header class="sticky top-0 z-20 border-b border-indigo-900 bg-gradient-to-r from-indigo-700 via-violet-600 to-fuchsia-700 shadow-[0_1px_3px_rgba(49,46,129,0.25)]">
    <div class="{WRAP} flex flex-wrap items-center gap-x-3.5 gap-y-1.5 py-2 min-[1100px]:flex-nowrap min-[1100px]:py-1.5">
      <a class="mr-auto text-[1.2rem] font-semibold tracking-tight text-white no-underline min-[1100px]:order-1 min-[1100px]:mr-1.5" href="/" data-testid="logo">Wealth<span class="text-amber-300">built</span></a>
      <button class="cursor-pointer rounded-lg border-0 bg-amber-300 px-3 py-1.5 text-[0.9rem] font-semibold text-amber-950 hover:bg-amber-200 min-[1100px]:order-3" id="search-open" data-testid="search-open" type="button">Search <kbd class="rounded border border-amber-500 bg-amber-200 px-1 text-xs">Ctrl</kbd> <kbd class="rounded border border-amber-500 bg-amber-200 px-1 text-xs">K</kbd></button>
      <nav class="flex w-full flex-wrap items-center gap-x-0.5 min-[1100px]:order-2 min-[1100px]:w-auto min-[1100px]:flex-1">{"".join(nav)}</nav>
    </div>
  </header>
  <main>{body}</main>
  <footer class="bg-gradient-to-r from-indigo-700 via-violet-600 to-fuchsia-700 py-4 text-[0.92rem] text-indigo-50">
    <div class="{WRAP}">
      <ul class="m-0 mb-2 flex list-none gap-4 p-0">
        <li><a class="font-semibold text-indigo-50 no-underline hover:text-amber-200" href="/" data-testid="footer-home">Home</a></li>
        <li><a class="font-semibold text-indigo-50 no-underline hover:text-amber-200" href="/tags" data-testid="footer-tags">Tags</a></li>
        <li><a class="font-semibold text-indigo-50 no-underline hover:text-amber-200" href="/sitemap" data-testid="footer-sitemap">Sitemap</a></li>
      </ul>
      <p class="m-0 text-indigo-50">{html.escape(DISCLAIMER)}</p>
      <div class="mt-3 flex flex-wrap gap-x-6 gap-y-1 border-t border-white/25 pt-2.5 text-[0.82rem] text-indigo-50">
        <p class="m-0">© 2026 {SITE_NAME}.</p>
        <p class="m-0">Developed by <span class="font-semibold text-amber-300">Sakthi kannan Annan Babu</span></p>
      </div>
    </div>
  </footer>
  <dialog id="search-dialog" class="w-[min(560px,calc(100%-2rem))] rounded-xl border border-zinc-200 p-0 shadow-[0_20px_50px_rgba(20,23,26,0.16)] backdrop:bg-zinc-900/35">
    <form class="flex gap-2 border-b border-zinc-200 px-3.5 py-3" method="dialog">
      <input id="search-input" class="min-w-0 flex-1 border-0 bg-transparent font-sans text-base outline-none" data-testid="search-input" type="search" placeholder="Search guides" aria-label="Search guides">
      <button class="cursor-pointer rounded-lg border-0 bg-amber-300 px-3 py-1.5 text-[0.9rem] font-semibold text-amber-950 hover:bg-amber-200" value="cancel">Close</button>
    </form>
    <div class="px-3.5 py-3"><ul id="search-results" class="m-0 max-h-[50vh] list-none overflow-auto p-1.5" data-testid="search-results"></ul></div>
  </dialog>
  <script id="search-index" type="application/json">{json.dumps(index)}</script>
  <script src="/site.js?v=ecg"></script>
</body>
</html>"""


def start_here_posts(posts: list[dict]) -> list[dict]:
    ordered = []
    for slug, folder in START_HERE:
        match = next((post for post in posts if post["slug"] == slug and post["category_slug"] == folder), None)
        if match:
            ordered.append(match)
    return ordered


def start_here_groups(posts: list[dict]) -> list[tuple[str, list[dict]]]:
    groups: list[tuple[str, list[dict]]] = []
    for post in start_here_posts(posts):
        name = GUIDE_GROUP_FOR[post["category_slug"]]
        if groups and groups[-1][0] == name:
            groups[-1][1].append(post)
        else:
            groups.append((name, [post]))
    bond_filter = {
        "slug": "filter-a-bond-list",
        "url": "/bond-investing/filter-a-bond-list",
        "category": "Bond Investing",
        "category_slug": "bond-investing",
        "title": "Filter a sample bond list",
        "description": "Yield, time left, payment frequency, security, rating, and redemption, on sample rows.",
        "read_time": "Practice screen",
    }
    for name, group in groups:
        if name == "Bond Investing":
            group.append(bond_filter)
    return groups


def card(post: dict, number: int | None = None) -> str:
    badge = f'<span class="mb-2 inline-grid size-6 place-items-center rounded-full bg-indigo-50 text-[0.85rem] font-bold text-indigo-700">{number}</span>' if number else ""
    meta = " · ".join(part for part in (post["category"], post["read_time"]) if part)
    return (
        f'<a class="{CARD}" href="{post["url"]}" data-testid="guide-card-{post["slug"]}">{badge}'
        f'<p class="{META}">{html.escape(meta)}</p>'
        f'<h3 class="{CARD_TITLE}">{html.escape(post["title"])}</h3>'
        f'<p class="{CARD_TEXT}">{html.escape(post["description"])}</p></a>'
    )


def home(posts: list[dict]) -> str:
    blocks = []
    for name, group in start_here_groups(posts):
        cards = "".join(card(post) for post in group)
        slug = name.lower().replace(" ", "-")
        blocks.append(
            f'<section class="m-0" data-testid="start-group-{slug}">'
            f'<h3 class="mb-3 font-serif text-xl">{html.escape(name)}</h3>'
            f'<div class="grid grid-cols-[repeat(auto-fill,minmax(240px,1fr))] gap-3.5">{cards}</div></section>'
        )
    start = "".join(blocks)
    counts = []
    for slug, name in CATEGORIES:
        folders = NESTED_GUIDES.get(slug, (slug,))
        count = sum(1 for post in posts if post["category_slug"] in folders)
        label = "1 guide" if count == 1 else f"{count} guides"
        blurb = CATEGORY_BLURBS.get(slug, "")
        counts.append(
            f'<a class="{CARD}" href="/{slug}" data-testid="category-card-{slug}">'
            f'<p class="{META}">{label}</p><h3 class="{CARD_TITLE}">{html.escape(name)}</h3>'
            f'<p class="{CARD_TEXT}">{html.escape(blurb)}</p></a>'
        )
    pillars = f"""
      <a class="{CARD} border-t-4 border-t-violet-600" href="/budgeting" data-testid="pillar-budgeting"><p class="{META}">Budgeting</p><h3 class="{CARD_TITLE}">Where the salary actually goes</h3><p class="{CARD_TEXT}">From a CTC to the rupees left to assign.</p></a>
      <a class="{CARD} border-t-4 border-t-fuchsia-700" href="/debt-management" data-testid="pillar-debt"><p class="{META}">Debt Management</p><h3 class="{CARD_TITLE}">What a month on a card adds</h3><p class="{CARD_TEXT}">Interest and GST when a balance stays unpaid.</p></a>
      <a class="{CARD} border-t-4 border-t-indigo-700" href="/insurance" data-testid="pillar-insurance"><p class="{META}">Insurance</p><h3 class="{CARD_TITLE}">What each policy pays</h3><p class="{CARD_TEXT}">Life cover, health cover, and an endowment plan on the same premium.</p></a>
      <a class="{CARD} border-t-4 border-t-amber-500" href="/investments" data-testid="pillar-investments"><p class="{META}">Investments</p><h3 class="{CARD_TITLE}">Labels, charges, and what ₹1 lakh earns</h3><p class="{CARD_TEXT}">An emergency fund, post office schemes, bonds, mutual funds, a share trade, and passive income versus active income.</p></a>
      <a class="{CARD} border-t-4 border-t-violet-600" href="/retirement" data-testid="pillar-retirement"><p class="{META}">Retirement</p><h3 class="{CARD_TITLE}">A corpus from one year of spending</h3><p class="{CARD_TEXT}">Today's expenses, grown forward, then multiplied.</p></a>
      <a class="{CARD} border-t-4 border-t-fuchsia-700" href="/tax-planning" data-testid="pillar-tax"><p class="{META}">Tax Planning</p><h3 class="{CARD_TITLE}">From gross pay to cess</h3><p class="{CARD_TEXT}">One salary, one tax year, shown as a sum.</p></a>
    """
    body = f"""
    <section class="{WRAP} mt-4 rounded-2xl bg-gradient-to-br from-indigo-700 via-fuchsia-700 to-amber-700 px-6 py-5 text-white shadow-[0_10px_24px_rgba(67,56,202,0.22)]" data-testid="hero">
      <p class="{HERO_EYEBROW}">{SITE_NAME}</p>
      <h1 class="mb-2 font-serif text-[clamp(1.85rem,2.8vw,2.55rem)] leading-tight tracking-tight text-white">{html.escape(TAGLINE)}</h1>
      <p class="m-0 max-w-2xl text-lg text-white">{html.escape(PROMISE)}</p>
    </section>
    <section class="{SECTION}">
      <div class="quote-box relative overflow-hidden rounded-2xl bg-gradient-to-r from-amber-300 via-amber-200 to-fuchsia-200 px-6 py-5 shadow-[0_10px_24px_rgba(67,56,202,0.18)]" data-testid="home-quote">
        <p class="mb-2 text-[0.7rem] font-bold tracking-[0.18em] text-amber-950 uppercase">Wealthbuilt</p>
        <blockquote class="m-0">
          <p class="m-0 font-serif text-[clamp(1.45rem,2.4vw,2.05rem)] leading-snug text-zinc-950" id="home-quote-text">{html.escape(HOME_QUOTES[0])}</p>
        </blockquote>
        <svg id="quote-meter" class="mt-3 block w-full" width="100%" height="36" viewBox="0 0 1260 40" preserveAspectRatio="none" aria-hidden="true">
          <path fill="none" stroke="#4338ca" stroke-opacity="0.35" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke" d="M0 22 L36 22 L42 16 L48 22 L54 22 L58 26 L64 2 L72 38 L80 22 L92 17 L104 22 L140 22 L176 22 L182 16 L188 22 L194 22 L198 26 L204 2 L212 38 L220 22 L232 17 L244 22 L280 22 L316 22 L322 16 L328 22 L334 22 L338 26 L344 2 L352 38 L360 22 L372 17 L384 22 L420 22 L456 22 L462 16 L468 22 L474 22 L478 26 L484 2 L492 38 L500 22 L512 17 L524 22 L560 22 L596 22 L602 16 L608 22 L614 22 L618 26 L624 2 L632 38 L640 22 L652 17 L664 22 L700 22 L736 22 L742 16 L748 22 L754 22 L758 26 L764 2 L772 38 L780 22 L792 17 L804 22 L840 22 L876 22 L882 16 L888 22 L894 22 L898 26 L904 2 L912 38 L920 22 L932 17 L944 22 L980 22 L1016 22 L1022 16 L1028 22 L1034 22 L1038 26 L1044 2 L1052 38 L1060 22 L1072 17 L1084 22 L1120 22 L1156 22 L1162 16 L1168 22 L1174 22 L1178 26 L1184 2 L1192 38 L1200 22 L1212 17 L1224 22 L1260 22"></path>
          <path id="quote-bar" fill="none" stroke="#4338ca" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" vector-effect="non-scaling-stroke" stroke-dasharray="2000" stroke-dashoffset="2000" d="M0 22 L36 22 L42 16 L48 22 L54 22 L58 26 L64 2 L72 38 L80 22 L92 17 L104 22 L140 22 L176 22 L182 16 L188 22 L194 22 L198 26 L204 2 L212 38 L220 22 L232 17 L244 22 L280 22 L316 22 L322 16 L328 22 L334 22 L338 26 L344 2 L352 38 L360 22 L372 17 L384 22 L420 22 L456 22 L462 16 L468 22 L474 22 L478 26 L484 2 L492 38 L500 22 L512 17 L524 22 L560 22 L596 22 L602 16 L608 22 L614 22 L618 26 L624 2 L632 38 L640 22 L652 17 L664 22 L700 22 L736 22 L742 16 L748 22 L754 22 L758 26 L764 2 L772 38 L780 22 L792 17 L804 22 L840 22 L876 22 L882 16 L888 22 L894 22 L898 26 L904 2 L912 38 L920 22 L932 17 L944 22 L980 22 L1016 22 L1022 16 L1028 22 L1034 22 L1038 26 L1044 2 L1052 38 L1060 22 L1072 17 L1084 22 L1120 22 L1156 22 L1162 16 L1168 22 L1174 22 L1178 26 L1184 2 L1192 38 L1200 22 L1212 17 L1224 22 L1260 22"></path>
        </svg>
      </div>
      <script id="home-quotes" type="application/json">{json.dumps(HOME_QUOTES)}</script>
    </section>
    <section class="{SECTION}">
      <h2 class="{SECTION_TITLE}">The sections</h2>
      <div class="grid grid-cols-[repeat(auto-fill,minmax(220px,1fr))] gap-3.5 min-[900px]:grid-cols-3">{pillars}</div>
    </section>
    <section class="{SECTION}">
      <h2 class="{SECTION_TITLE}">Start Here: Essential Guides</h2>
      <div class="grid gap-5">{start}</div>
    </section>
    <section class="{SECTION}">
      <h2 class="{SECTION_TITLE}">Categories</h2>
      <div class="grid grid-cols-[repeat(auto-fill,minmax(200px,1fr))] gap-3.5 min-[900px]:grid-cols-4">{"".join(counts)}</div>
    </section>"""
    return page(TAGLINE.rstrip("."), body, posts)


SAMPLE_BONDS = [
    {"name": "Sample 91-day treasury bill", "isin": "SAMPLE-TBILL-91", "yield": 5.95, "years": 0.25, "frequency": "cumulative", "security": "unsecured", "rating": "Sovereign", "redemption": "maturity"},
    {"name": "Sample 10-year government bond", "isin": "SAMPLE-GSEC-10", "yield": 7.28, "years": 10, "frequency": "semi", "security": "unsecured", "rating": "Sovereign", "redemption": "maturity"},
    {"name": "Sample state development loan", "isin": "SAMPLE-SDL-8", "yield": 7.45, "years": 8, "frequency": "semi", "security": "unsecured", "rating": "Sovereign", "redemption": "maturity"},
    {"name": "Sample RBI floating-rate bond", "isin": "SAMPLE-FRSB-7", "yield": 8.05, "years": 7, "frequency": "semi", "security": "unsecured", "rating": "Sovereign", "redemption": "maturity"},
    {"name": "Sample AAA PSU bond", "isin": "SAMPLE-PSU-AAA", "yield": 8.6, "years": 3, "frequency": "annual", "security": "secured", "rating": "AAA", "redemption": "maturity"},
    {"name": "Sample AA company bond", "isin": "SAMPLE-CORP-AA", "yield": 9.2, "years": 2, "frequency": "quarterly", "security": "secured", "rating": "AA", "redemption": "maturity"},
    {"name": "Sample municipal bond", "isin": "SAMPLE-MUNI-6", "yield": 8.15, "years": 6, "frequency": "semi", "security": "secured", "rating": "AA", "redemption": "staggered"},
    {"name": "Sample A-rated NBFC bond", "isin": "SAMPLE-NBFC-A", "yield": 11.0, "years": 2.5, "frequency": "monthly", "security": "secured", "rating": "A", "redemption": "staggered"},
    {"name": "Sample BBB company bond", "isin": "SAMPLE-CORP-BBB", "yield": 12.5, "years": 4, "frequency": "annual", "security": "unsecured", "rating": "BBB", "redemption": "maturity"},
    {"name": "Sample 54EC capital-gains bond", "isin": "SAMPLE-54EC-5", "yield": 5.25, "years": 5, "frequency": "annual", "security": "secured", "rating": "AAA", "redemption": "maturity"},
]


def bond_filter_page(posts: list[dict]) -> str:
    body = f"""
    <article class="{ARTICLE_WIDE}">
      <p class="{EYEBROW}">Bond Investing</p>
      <h1>Filter a bond list</h1>
      <p class="m-0 max-w-2xl text-lg">These are sample rows, not live offers and not bonds to buy. Yields are the late-December 2026 teaching figures from the other bond guides. <strong>Verify before publish.</strong></p>
      <p>Within one group, a selected chip keeps rows that match any selected chip. Groups combine, so a row must pass every group you have touched. A yield under 6 percent stays visible only when no yield chip is on.</p>
      <div class="mt-5 grid gap-4" data-testid="bond-filter">
        <form class="rounded-2xl border border-indigo-100 border-t-4 border-t-indigo-700 bg-white p-4 shadow-sm" id="bond-filters">
          <div class="flex flex-wrap items-end justify-between gap-4">
            <label class="min-w-64 flex-1 font-bold text-indigo-950">Search sample rows
              <input id="bond-query" class="mt-1.5 block w-full rounded-lg border border-indigo-200 bg-slate-50 px-3 py-2 font-sans text-zinc-950 outline-indigo-700" data-testid="bond-query" type="search" placeholder="Issuer name or sample code">
            </label>
            <button type="button" id="bond-clear" class="cursor-pointer rounded-full border border-indigo-200 bg-indigo-50 px-4 py-2 font-bold text-indigo-700 hover:bg-indigo-100">Clear filters</button>
          </div>
          <div class="mt-4 grid gap-3 min-[700px]:grid-cols-2 min-[1000px]:grid-cols-3">
          <fieldset class="{FIELD}">
            <legend class="px-1 font-bold text-indigo-950">Yield (% return)</legend>
            <p class="{NOTE}">The indicated yield on the row.</p>
            <div class="chip-row flex flex-wrap gap-1.5" data-filter="yield">
              <button type="button" class="{CHIP}" data-value="6-8">6–8%</button>
              <button type="button" class="{CHIP}" data-value="8-10">8–10%</button>
              <button type="button" class="{CHIP}" data-value="10plus">&gt;10%</button>
            </div>
          </fieldset>
          <fieldset class="{FIELD}">
            <legend class="px-1 font-bold text-indigo-950">Balance tenure</legend>
            <p class="{NOTE}">Time left until the face value is due.</p>
            <div class="chip-row flex flex-wrap gap-1.5" data-filter="tenure">
              <button type="button" class="{CHIP}" data-value="0-1">0–1 year</button>
              <button type="button" class="{CHIP}" data-value="1-3">1–3 years</button>
              <button type="button" class="{CHIP}" data-value="3-5">3–5 years</button>
              <button type="button" class="{CHIP}" data-value="5plus">&gt;5 years</button>
            </div>
          </fieldset>
          <fieldset class="{FIELD}">
            <legend class="px-1 font-bold text-indigo-950">Interest payment frequency</legend>
            <div class="chip-row flex flex-wrap gap-1.5" data-filter="frequency">
              <button type="button" class="{CHIP}" data-value="monthly">Monthly</button>
              <button type="button" class="{CHIP}" data-value="quarterly">Quarterly</button>
              <button type="button" class="{CHIP}" data-value="semi">Semi-annually</button>
              <button type="button" class="{CHIP}" data-value="annual">Annually</button>
              <button type="button" class="{CHIP}" data-value="cumulative">Cumulative at maturity</button>
            </div>
          </fieldset>
          <fieldset class="{FIELD}">
            <legend class="px-1 font-bold text-indigo-950">Security type</legend>
            <div class="chip-row flex flex-wrap gap-1.5" data-filter="security">
              <button type="button" class="{CHIP}" data-value="secured">Secured</button>
              <button type="button" class="{CHIP}" data-value="unsecured">Unsecured</button>
            </div>
          </fieldset>
          <fieldset class="{FIELD}">
            <legend class="px-1 font-bold text-indigo-950">Credit rating</legend>
            <p class="{NOTE}">A higher rating is the safer borrower. Sovereign is the government.</p>
            <div class="chip-row flex flex-wrap gap-1.5" data-filter="rating">
              <button type="button" class="{CHIP}" data-value="AAA">AAA</button>
              <button type="button" class="{CHIP}" data-value="AA">AA</button>
              <button type="button" class="{CHIP}" data-value="A">A</button>
              <button type="button" class="{CHIP}" data-value="BBB">BBB</button>
              <button type="button" class="{CHIP}" data-value="Sovereign">Sovereign</button>
            </div>
          </fieldset>
          <fieldset class="{FIELD}">
            <legend class="px-1 font-bold text-indigo-950">Redemption type</legend>
            <p class="{NOTE}">Whether the principal comes back on one date or in parts.</p>
            <div class="chip-row flex flex-wrap gap-1.5" data-filter="redemption">
              <button type="button" class="{CHIP}" data-value="maturity">On maturity</button>
              <button type="button" class="{CHIP}" data-value="staggered">Staggered / partial</button>
            </div>
          </fieldset>
          </div>
        </form>
        <div>
          <p id="bond-count" class="{META}" data-testid="bond-count"></p>
          <ul id="bond-results" class="m-0 mt-2 grid list-none gap-2.5 p-0" data-testid="bond-results"></ul>
        </div>
      </div>
      <script id="bond-samples" type="application/json">{json.dumps(SAMPLE_BONDS)}</script>
      <script src="/bond-filter.js?v=tailwind"></script>
    </article>"""
    return page("Filter a bond list", body, posts, current="bond-investing")


def category_page(slug: str, posts: list[dict]) -> str | None:
    name = CATEGORY_NAMES.get(slug)
    if not name:
        return None
    found = [post for post in posts if post["category_slug"] == slug]
    if slug == "insurance":
        insurance_order = [
            "life-and-general-insurance-india",
            "term-health-endowment-same-premium",
            "why-pure-term-insurance-matters",
            "why-pure-health-insurance-matters",
            "why-avoid-endowment-plans",
        ]
        rank = {guide: index for index, guide in enumerate(insurance_order)}
        found.sort(key=lambda post: rank.get(post["slug"], len(insurance_order)))
    if found:
        items = "".join(
            f'<a class="{CARD}" href="{post["url"]}"><p class="{META}">{html.escape(post["read_time"])}</p>'
            f'<h3 class="{CARD_TITLE}">{html.escape(post["title"])}</h3><p class="{CARD_TEXT}">{html.escape(post["description"])}</p></a>'
            for post in found
        )
        listing = f'<div class="grid gap-3">{items}</div>'
        if slug == "insurance":
            listing = (
                "<p>Life insurance pays if the insured person dies, or if a savings-style policy reaches its end date. "
                "General insurance pays for a loss while that person is alive: a hospital bill, a vehicle, a house, or a trip. "
                "Read the event that triggers the payout. That line tells you which kind of cover you are looking at.</p>"
                "<p>The first guide is the map. The next one puts pure term, health, and endowment on the same ₹50,000 premium. "
                "The last three are the menu notes: why pure term matters, why pure health matters, and why an endowment plan is a poor way to buy protection.</p>"
                + listing
                + f'<div class="{QUESTION}" data-testid="term-importance">'
                "<strong>Why pure term insurance matters.</strong> "
                "If the earning person dies, the salary stops and the household bills do not. "
                "A pure term plan pays a lump sum for that event and nothing if the person lives to the end. "
                "A savings-style life policy spends most of the premium on a maturity cheque, so the death cover is much smaller for the same money. "
                '<a href="/insurance/why-pure-term-insurance-matters">See the rupee comparison.</a>'
                "</div>"
                f'<div class="{QUESTION}" data-testid="health-importance">'
                "<strong>Why pure health insurance matters.</strong> "
                "A hospital bill arrives while you are alive. A term plan pays nothing for that bill, because nobody has died. "
                "A pure health policy pays covered treatment up to the sum insured and pays nothing back if the year passes with no claim. "
                '<a href="/insurance/why-pure-health-insurance-matters">See one hospital bill in rupees.</a>'
                "</div>"
                f'<div class="{QUESTION}" data-testid="endowment-avoid">'
                "<strong>Why an endowment plan is a poor way to buy protection.</strong> "
                "The same premium buys a small death cover because most of it is locked into a maturity cheque. "
                "If the earning person dies, the family receives that small cover, not the large lump sum a pure term plan prices. "
                "If they leave early, they receive a surrender value, not the premiums back in full. "
                '<a href="/insurance/why-avoid-endowment-plans">See ₹50,000 a year beside a ₹1 crore term sketch.</a>'
                "</div>"
            )
        if slug == "bond-investing":
            listing += (
                f'<div class="grid gap-3"><a class="{CARD}" href="/bond-investing/filter-a-bond-list" data-testid="bond-filter-link">'
                f'<p class="{META}">Practice screen</p>'
                f'<h3 class="{CARD_TITLE}">Filter a sample bond list</h3>'
                f'<p class="{CARD_TEXT}">Yield, time left, payment frequency, security, rating, and redemption.</p></a></div>'
            )
    else:
        listing = '<p class="rounded-xl border border-zinc-200 bg-white px-4 py-3 text-zinc-500" data-testid="category-empty">No guide is filed here yet. The Start Here set is the place to begin.</p>'
        if slug == "investments":
            links = "".join(
                f'<a class="{CARD}" href="{href}"><p class="{META}">Section</p><h3 class="{CARD_TITLE}">{html.escape(label)}</h3></a>'
                for href, label in MENU_CHILDREN["investments"]
                if href != "/investments"
            )
            listing += f'<div class="mt-3 grid gap-3">{links}</div>'
    body = f'<article class="{ARTICLE}"><p class="{EYEBROW}">{html.escape(name)}</p><h1>{html.escape(name)}</h1>{listing}</article>'
    return page(name, body, posts, current=slug)


def post_page(category_slug: str, slug: str, posts: list[dict]) -> str | None:
    post = next((item for item in posts if item["category_slug"] == category_slug and item["slug"] == slug), None)
    if not post:
        return None
    question = ""
    if post["reader_question"]:
        question = f'<div class="{QUESTION}" data-testid="reader-question"><strong>Reader question.</strong> {html.escape(post["reader_question"])}</div>'
    verify = ""
    if post["verify"]:
        items = "".join(f"<li>{html.escape(item)}</li>" for item in post["verify"])
        verify = f'<div class="{VERIFY}"><strong class="text-zinc-950">Verify before publish.</strong><ul class="mt-1.5">{items}</ul></div>'
    updated = f' Last updated: {html.escape(post["last_updated"])}.' if post["last_updated"] else ""
    meta = " · ".join(part for part in (post["series"], post["read_time"]) if part)
    body = f"""<article class="{ARTICLE}">
      <p class="{META}"><a href="/{html.escape(category_slug)}">{html.escape(post["category"])}</a> · {html.escape(meta)}.{updated}</p>
      <h1 data-testid="guide-title">{html.escape(post["title"])}</h1>
      <p class="m-0 max-w-2xl text-lg">{html.escape(post["description"])}</p>
      {question}
      {verify}
      {render_markdown(post["body"])}
    </article>"""
    return page(post["title"], body, posts, current=post["url"].strip("/"))


def start_here(posts: list[dict]) -> str:
    sections = []
    for name, group in start_here_groups(posts):
        items = "".join(
            f'<li><a href="{post["url"]}">{html.escape(post["title"])}</a>'
            f" — {html.escape(post['category'])}</li>"
            for post in group
        )
        slug = name.lower().replace(" ", "-")
        sections.append(
            f'<section class="m-0" data-testid="start-group-{slug}">'
            f'<h2 class="mb-3 font-serif text-2xl">{html.escape(name)}</h2><ul>{items}</ul></section>'
        )
    article = (
        f'<article class="{ARTICLE}">'
        "<h1>Start Here: Essential Guides</h1>"
        "<p>Read these in menu order. Budgeting and debt come first. "
        "Insurance covers life and general cover, the same premium used three ways, pure term, health, and endowment. "
        "Emergency fund prices three and six months of the same household bills. "
        "Post office schemes and bond investing follow, including the sample bond filter. "
        "Mutual funds cover the directory, the asset-structure-goal map, the debt labels, the equity labels, and the size-band rule. "
        "Stock investing follows. "
        "Passive Income vs Active Income puts one month of salary beside the interest on ₹10 lakh. "
        "Retirement and tax planning close the list. Each guide has a worked rupee example.</p>"
        f"{''.join(sections)}"
        "</article>"
    )
    return page("Start Here: Essential Guides", article, posts)


def tags_page(posts: list[dict]) -> str:
    groups = []
    for label, key in (("Category", "category"), ("Series", "series")):
        values = sorted({post[key] for post in posts if post[key]})
        chips = "".join(
            f'<a class="rounded-full border border-zinc-200 bg-white px-3 py-1 text-[0.92rem] text-zinc-950 no-underline" href="/{next(slug for slug, name in CATEGORIES if name == value)}">{html.escape(value)}</a>'
            if key == "category"
            else f'<a class="rounded-full border border-zinc-200 bg-white px-3 py-1 text-[0.92rem] text-zinc-950 no-underline" href="/tags#{html.escape(value.lower().replace(" ", "-"))}">{html.escape(value)}</a>'
            for value in values
        )
        groups.append(f'<div class="mb-6"><h2 class="font-serif text-2xl">{label}</h2><div class="flex flex-wrap gap-2">{chips}</div></div>')
    series_blocks = []
    for series in sorted({post["series"] for post in posts if post["series"]}):
        links = "".join(
            f'<a class="rounded-full border border-zinc-200 bg-white px-3 py-1 text-[0.92rem] text-zinc-950 no-underline" href="{post["url"]}">{html.escape(post["title"])}</a>'
            for post in posts
            if post["series"] == series
        )
        series_blocks.append(
            f'<div class="mb-6" id="{html.escape(series.lower().replace(" ", "-"))}"><h2 class="font-serif text-2xl">{html.escape(series)}</h2><div class="flex flex-wrap gap-2">{links}</div></div>'
        )
    body = f'<article class="{ARTICLE}"><h1>Tags</h1>{"".join(groups)}{"".join(series_blocks)}</article>'
    return page("Tags", body, posts)


ROADMAP_GLANCE = [
    {
        "name": "Phase 1 · Protect",
        "aside": "So one bad event cannot wreck the family",
        "steps": [
            {"n": 1, "title": "Emergency fund", "detail": "6 months of expenses", "start": True},
            {"n": 2, "title": "Health cover", "detail": "Floater + super top-up"},
            {"n": 3, "title": "Term insurance", "detail": "10 to 15x income"},
        ],
        "gate": "Fund is full and both covers are active",
    },
    {
        "name": "Phase 2 · Clean up",
        "aside": "Stop paying 10 to 42% a year in interest",
        "compact": True,
        "steps": [
            {"n": 4, "title": "Clear debt", "detail": "Cards first, then loans"},
        ],
        "gate": "No loan above about 10% is left",
    },
    {
        "name": "Phase 3 · Grow",
        "aside": "Money compounds towards named goals",
        "steps": [
            {"n": 5, "title": "Start SIPs", "detail": "Small, never stop"},
            {"n": 6, "title": "Annual step-up", "detail": "+10% every year"},
            {"n": 7, "title": "Goal buckets", "detail": "Short, medium, long"},
        ],
        "gate": "Every goal has its own SIP",
    },
    {
        "name": "Phase 4 · Maintain and preserve",
        "aside": "Keep more of it and pass it on cleanly",
        "steps": [
            {"n": 8, "title": "Taxes and fees", "detail": "Regime, direct plans"},
            {"n": 9, "title": "Rebalance", "detail": "Once a year"},
            {"n": 10, "title": "Write a will", "detail": "Plus nominees"},
            {"n": 11, "title": "Withdrawals", "detail": "3 to 3.5% a year"},
        ],
    },
]


ROADMAP_GROUPS = [
    {
        "name": "Phase 1 · Protect",
        "klass": "border-indigo-200",
        "label_klass": "text-indigo-700",
        "gate": "Fund is full and both covers are active",
        "steps": [
            {
                "title": "Build an emergency fund",
                "text": "Cash you can reach. The notes use six months of essential bills, and nine to twelve months when income is irregular or one person earns. On the ₹33,500 bills, three months is ₹1,00,500, six months is ₹2,01,000, nine months is ₹3,01,500, and twelve months is ₹4,02,000. About one month stays in a separate savings account. The rest sits where it can be broken in about a day. A locked certificate does not pay the next month's rent.",
                "done": "The full amount sits apart from spending money.",
                "href": "/emergency-fund/six-months-of-bills",
                "label": "Emergency Fund",
            },
            {
                "title": "Health insurance",
                "text": "A hospital bill arrives while you are alive. One guide prices a ₹4.8 lakh bill next to a term plan that pays ₹0. The notes aim at a family cover of at least ₹10 lakh in a metro, or ₹5 lakh to ₹10 lakh elsewhere, plus a top-up of ₹25 lakh to ₹50 lakh for a large bill. They look for no room-rent cap, little or no share of the bill left to you, and a short wait on an illness already present. Cover that comes with a job ends when the job ends, so the notes treat it as extra. Verify before publish.",
                "done": "A policy in your own name is active, and each dependent is on it.",
                "href": "/insurance/why-pure-health-insurance-matters",
                "label": "Why pure health insurance matters",
            },
            {
                "title": "Pure term insurance",
                "text": "If the earning person dies, the salary stops. The same ₹50,000 a year buys a much larger death cover as pure term than as an endowment. The notes use 10 to 15 times yearly income, plus loans still owed, running until about age 60 or until dependents stand on their own. On this ₹10 lakh CTC, 10 times is ₹1 crore and 15 times is ₹1.5 crore. They skip a return of premium, and they skip endowment, money-back, and ULIP mixes. Skip the cover when nobody depends on the income. Verify before publish.",
                "done": "The policy is issued, and the family knows where the papers are.",
                "href": "/insurance/why-pure-term-insurance-matters",
                "label": "Why pure term insurance matters",
            },
        ],
    },
    {
        "name": "Phase 2 · Clean up",
        "klass": "border-amber-200",
        "label_klass": "text-amber-800",
        "gate": "No loan above about 10% is left",
        "steps": [
            {
                "title": "Clear high-interest debt",
                "text": "One month with ₹40,000 left on a card adds interest and GST. The notes clear a rate above about 10% a year first: a card near 36% to 42%, an app or pay-later balance, then a personal loan near 11% to 24%. The minimum is paid on every loan, and spare rupees go to the highest rate. A home loan near 8% to 9%, or an education loan, can keep its schedule. Verify before publish.",
                "done": "No card balance is carried past the due date, and no loan above about 10% a year remains.",
                "href": "/debt-management/credit-card-interest-one-month",
                "label": "Debt Management",
            },
        ],
    },
    {
        "name": "Phase 3 · Grow",
        "klass": "border-emerald-200",
        "label_klass": "text-emerald-700",
        "gate": "Every goal has its own SIP",
        "steps": [
            {
                "title": "Start with a small regular amount",
                "text": "The fee guide uses a ₹10,000 monthly SIP for 10 years, which is ₹12,00,000 put in. The notes start smaller, even ₹1,000 to ₹5,000 a month, and work toward 20% or more of take-home pay. Twenty percent of this household's in-hand ₹8,77,600 is ₹1,75,520 a year. A month of that is ₹14,626.67, and twelve of those months is four paise over the year. The notes keep that first shelf to one broad equity index fund or a flexi-cap fund, plus EPF or PPF, in a direct plan. This page does not name the scheme. A small separate amount for experiences stays out of that transfer. Post office, bonds, mutual funds, and a share trade are the shelves already on this site.",
                "done": "The transfer has run for six months without a pause.",
                "links": [
                    ("/mutual-funds/expense-ratio-10-year-sip", "The ₹10,000 SIP"),
                    ("/post-office", "Post Office"),
                    ("/bond-investing", "Bonds"),
                    ("/mutual-funds", "Mutual Funds"),
                    ("/stock-investing", "Shares"),
                ],
            },
            {
                "title": "A yearly step-up",
                "text": "The notes raise the transfer by 10% a year, or by at least half of a pay rise, and switch that on when the transfer is set up. On the ₹10,000 example, 10% is ₹1,000 more a month. This page shows the sum. It does not say to raise yours.",
                "done": "The yearly rise is switched on.",
            },
            {
                "title": "Split the money by when it is needed",
                "text": "The notes match the money to how far away the goal is. Under 3 years: a deposit, or a liquid or short-duration debt fund, for a vehicle, a trip, or a wedding. From 3 to 7 years: a hybrid fund, or about 40% to 60% equity, for a house down payment. Over 7 years: about 70% to 100% in an equity index fund, plus PPF or NPS, for retirement or a child's education. Money for a bill this year stays reachable. This page does not name the fund.",
                "done": "Each goal has an amount, a date, and its own transfer.",
                "links": [
                    ("/emergency-fund/six-months-of-bills", "Money you can reach"),
                    ("/retirement/fire-number-from-annual-expenses", "A far corpus"),
                ],
            },
        ],
    },
    {
        "name": "Phase 4 · Maintain and preserve",
        "klass": "border-violet-200",
        "label_klass": "text-violet-700",
        "steps": [
            {
                "title": "Taxes and fees",
                "text": "One salary walks from gross pay to cess. A one-percentage-point fee gap is priced on the ₹10,000 SIP. The notes compare the new regime, which is the default, with the old one, and keep the old one only when the deductions are large. They note equity long-term gains up to ₹1.25 lakh a year at a nil rate, then 12.5% after 12 months, and debt-fund gains from April 2023 at the slab rate. An index fund in the notes stays in a direct plan, with an expense ratio under about 0.5%. Verify before publish. The tax guide does not choose a regime.",
                "done": "The two regimes are compared for this year, and each fund held is a direct plan.",
                "links": [
                    ("/tax-planning/salary-tax-tax-year-2026-27", "Tax Planning"),
                    ("/mutual-funds/expense-ratio-10-year-sip", "The fee gap"),
                ],
            },
            {
                "title": "Look once a year",
                "text": "The notes move a bucket back when it has drifted more than 5 percentage points from the mix that was written down. New monthly money is used first. A sale comes only if that is not enough. In the two to three years before a goal, that goal's money shifts toward assets that move less. The check loops to the tax and the fee, then the path continues.",
                "done": "The yearly review is on the calendar, and it was done this year.",
            },
            {
                "title": "Write who receives what",
                "text": "A will names who receives the assets and, if needed, a guardian for a child. The notes also put a nominee on every bank account, demat account, mutual fund, EPF, PPF, and policy, and keep one list the family can find. Update it after a marriage, a child, a property purchase, or every three years. This page does not draft the will.",
                "done": "The will is signed with two witnesses, and every account shows a nominee.",
            },
            {
                "title": "Plan the withdrawals",
                "text": "₹50,000 a month today becomes about ₹14.38 lakh a year after 15 years at 6 percent. Twenty-five times that year is ₹3,59,48,373. Thirty times is ₹4,31,38,047.60. The notes use the 30-times pile, because they treat Indian inflation as higher than the 25-times figure. A first-year withdrawal of 3% to 3.5% on ₹4,31,38,047.60 is ₹12,94,141.43 to ₹15,09,831.67. They keep two to three years of expenses within reach, five to seven years in a hybrid mix, and the rest in equity, and refill the near bucket from equity in a good year. Verify before publish.",
                "done": "The withdrawal rule is written down about five years before work stops.",
                "href": "/retirement/fire-number-from-annual-expenses",
                "label": "Retirement",
                "last": True,
            },
        ],
    },
]


def roadmap_glance() -> str:
    phases = []
    for phase in ROADMAP_GLANCE:
        cards = []
        for index, step in enumerate(phase["steps"]):
            if index:
                cards.append(
                    '<span class="grid place-items-center text-lg leading-none text-zinc-400 min-[760px]:hidden" aria-hidden="true">↓</span>'
                    '<span class="hidden place-items-center text-lg leading-none text-zinc-400 min-[760px]:grid" aria-hidden="true">→</span>'
                )
            if step.get("start"):
                shell = "border-indigo-700 bg-indigo-700 text-white hover:bg-indigo-800"
                detail = "text-indigo-100"
            else:
                shell = "border-zinc-200 bg-white text-zinc-950 hover:border-indigo-300"
                detail = "text-zinc-500"
            width = "min-[760px]:max-w-64 min-[760px]:flex-none" if phase.get("compact") else "flex-1"
            cards.append(
                f'<a class="min-w-0 {width} rounded-xl border px-3 py-2.5 no-underline {shell}" href="#step-{step["n"]}">'
                f'<p class="m-0 text-sm font-semibold">{step["n"]}. {html.escape(step["title"])}</p>'
                f'<p class="m-0 mt-0.5 text-sm {detail}">{html.escape(step["detail"])}</p>'
                "</a>"
            )
        gate = ""
        if phase.get("gate"):
            gate = (
                '<div class="flex flex-col items-center gap-1 py-3 text-center">'
                '<span class="text-lg leading-none text-zinc-400" aria-hidden="true">↓</span>'
                f'<p class="m-0 text-sm font-semibold text-indigo-800">Gate: {html.escape(phase["gate"])}</p>'
                "</div>"
            )
        phases.append(
            '<section class="rounded-2xl border border-zinc-200 bg-zinc-50 px-3 py-3 sm:px-4">'
            '<div class="mb-3 flex flex-wrap items-baseline justify-between gap-x-4 gap-y-1">'
            f'<h3 class="m-0 text-sm font-bold uppercase tracking-[0.12em] text-indigo-800">{html.escape(phase["name"])}</h3>'
            f'<p class="m-0 text-sm text-zinc-500">{html.escape(phase["aside"])}</p>'
            "</div>"
            f'<div class="flex flex-col gap-2 min-[760px]:flex-row min-[760px]:items-stretch">{"".join(cards)}</div>'
            "</section>"
            f"{gate}"
        )
    return (
        '<section class="not-prose mb-10 rounded-3xl border border-indigo-100 bg-white p-4 shadow-sm sm:p-5">'
        '<h2 class="m-0 font-serif text-2xl text-zinc-950">The plan at a glance</h2>'
        '<p class="mb-1 mt-3 text-base font-semibold text-zinc-950">Protect first, clear debt, then grow and keep your wealth</p>'
        '<p class="mb-4 mt-0 text-sm text-zinc-500">Start at step 1 and clear each gate before moving down to the next phase.</p>'
        f'{"".join(phases)}'
        "</section>"
    )


def roadmap_page(posts: list[dict]) -> str:
    number = 0
    groups = []
    for group in ROADMAP_GROUPS:
        items = []
        for step in group["steps"]:
            number += 1
            if "links" in step:
                links = "".join(
                    f'<a class="rounded-full border border-indigo-200 bg-white px-3 py-1 text-sm font-semibold text-indigo-800 no-underline hover:bg-indigo-50" href="{href}">{html.escape(label)}</a>'
                    for href, label in step["links"]
                )
                action = f'<div class="mt-3 flex flex-wrap gap-2">{links}</div>'
            elif "href" in step:
                action = (
                    f'<a class="mt-3 inline-block text-sm font-semibold text-indigo-700 no-underline hover:text-indigo-900" href="{step["href"]}">'
                    f'{html.escape(step["label"])}</a>'
                )
            else:
                action = ""
            done = ""
            if step.get("done"):
                done = (
                    '<p class="mb-0 mt-2 text-sm text-indigo-800">'
                    '<span class="font-semibold">Done when.</span> '
                    f'{html.escape(step["done"])}</p>'
                )
            card = "border-emerald-300 bg-emerald-50" if step.get("last") else "border-indigo-100 bg-white"
            items.append(
                f'<li id="step-{number}" class="relative scroll-mt-40 pb-4 last:pb-0">'
                f'<span class="absolute -left-[2.4rem] top-3 grid size-7 place-items-center rounded-full bg-indigo-700 text-sm font-bold text-white">{number}</span>'
                f'<div class="rounded-2xl border {card} px-4 py-3 shadow-sm">'
                f'<h3 class="m-0 font-serif text-xl leading-tight text-zinc-950">{html.escape(step["title"])}</h3>'
                f'<p class="mb-0 mt-1 text-zinc-700">{html.escape(step["text"])}</p>'
                f"{done}{action}</div></li>"
            )
        note = ""
        if group.get("gate"):
            note = f'<p class="mb-0 mt-3 text-center text-sm font-semibold text-indigo-800">Gate: {html.escape(group["gate"])}</p>'
        heading = ""
        shell = "mb-8"
        if group["name"]:
            heading = f'<h2 class="m-0 mb-4 text-sm font-bold uppercase tracking-[0.14em] {group["label_klass"]}">{html.escape(group["name"])}</h2>'
            shell = f'mb-8 rounded-3xl border border-dashed {group["klass"]} bg-white/40 p-4 sm:p-5'
        groups.append(
            f'<section class="{shell}">{heading}'
            f'<ol class="m-0 list-none border-l-2 border-indigo-200 p-0 pl-6">{"".join(items)}</ol>'
            f"{note}</section>"
        )
    body = (
        f'<article class="{ARTICLE_WIDE}">'
        f'<p class="{EYEBROW}">Wealthbuilt</p>'
        "<h1>Finance roadmap</h1>"
        "<p>Four phases. Clear each gate before the next one. "
        "The rupee lines belong to one ₹10 lakh salary. "
        "Each step under the map has the sum and a done-when check. "
        "This page does not name a fund, a policy, or a deposit.</p>"
        '<section class="mb-8 rounded-2xl border border-indigo-100 bg-white px-4 py-3 shadow-sm">'
        '<h2 class="m-0 font-serif text-xl">The household on this page</h2>'
        "<p class=\"mb-0 mt-1\">A ₹10 lakh CTC leaves ₹27,633.33 a month that can be assigned. The later figures use that household.</p>"
        '<p class="mb-0 mt-2 text-sm text-indigo-800"><span class="font-semibold">Done when.</span> The month\'s bills and the assignable ₹27,633.33 are written down.</p>'
        '<a class="mt-3 inline-block text-sm font-semibold no-underline" href="/budgeting/from-ctc-to-the-money-you-can-assign">Budgeting</a>'
        "</section>"
        f"{roadmap_glance()}"
        '<h2 class="m-0 mb-4 font-serif text-2xl">Each step</h2>'
        f'{"".join(groups)}'
        '<section class="mb-8 rounded-3xl border border-dashed border-indigo-200 bg-white/40 p-4 sm:p-5">'
        '<h2 class="m-0 mb-4 text-sm font-bold uppercase tracking-[0.14em] text-indigo-700">Yearly review</h2>'
        '<ul class="m-0 grid gap-2 p-0">'
        '<li class="rounded-2xl border border-indigo-100 bg-white px-4 py-3 text-zinc-700">The emergency fund still covers six months of the current bills.</li>'
        '<li class="rounded-2xl border border-indigo-100 bg-white px-4 py-3 text-zinc-700">Health and term cover still match income, family, and loans.</li>'
        '<li class="rounded-2xl border border-indigo-100 bg-white px-4 py-3 text-zinc-700">No high-interest debt has come back.</li>'
        '<li class="rounded-2xl border border-indigo-100 bg-white px-4 py-3 text-zinc-700">The regular transfer has risen by about 10%.</li>'
        '<li class="rounded-2xl border border-indigo-100 bg-white px-4 py-3 text-zinc-700">The tax regime is compared, and equity gains are checked against the ₹1.25 lakh line.</li>'
        '<li class="rounded-2xl border border-indigo-100 bg-white px-4 py-3 text-zinc-700">The mix is back to the written split.</li>'
        '<li class="rounded-2xl border border-indigo-100 bg-white px-4 py-3 text-zinc-700">Nominees and the will are up to date.</li>'
        "</ul></section>"
        '<section class="rounded-3xl border border-indigo-100 bg-white px-4 py-4 shadow-sm sm:px-5">'
        '<h2 class="m-0 font-serif text-2xl text-zinc-950">The notes</h2>'
        '<p class="text-zinc-700">The PDF is the same checklist, with blank lines for a household\'s own figures. Cover sizes, interest bands, and tax lines in it are rules of thumb. Verify before publish.</p>'
        '<a class="not-prose inline-block rounded-full bg-indigo-700 px-4 py-2 text-sm font-semibold text-white no-underline hover:bg-indigo-800" href="/my-personal-finance-roadmap.pdf" download>Download the roadmap notes (PDF)</a>'
        "</section>"
        "</article>"
    )
    return page("Finance roadmap", body, posts, current="roadmap")


def sitemap_page(posts: list[dict]) -> str:
    links = ['<li><a href="/">Home</a></li>', '<li><a href="/start-here">Start Here</a></li>', '<li><a href="/roadmap">Roadmap</a></li>', '<li><a href="/tags">Tags</a></li>']
    links.extend(f'<li><a href="/{slug}">{html.escape(name)}</a></li>' for slug, name in CATEGORIES)
    links.extend(f'<li><a href="{post["url"]}">{html.escape(post["title"])}</a></li>' for post in posts)
    body = f'<article class="{ARTICLE}"><h1>Sitemap</h1><ul>{"".join(links)}</ul></article>'
    return page("Sitemap", body, posts)


def rss(posts: list[dict], origin: str | None = None) -> str:
    root = (origin or f"http://{HOST}:{PORT}").rstrip("/")
    items = []
    for post in posts:
        items.append(
            "<item>"
            f"<title>{html.escape(post['title'])}</title>"
            f"<link>{root}{post['url']}</link>"
            f"<description>{html.escape(post['description'])}</description>"
            "</item>"
        )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<rss version="2.0"><channel>'
        f"<title>{SITE_NAME}</title>"
        f"<link>{root}/</link>"
        f"<description>{html.escape(TAGLINE + ' ' + PROMISE)}</description>"
        f"{''.join(items)}</channel></rss>"
    )


def build_site(dest: Path = DIST, origin: str = PUBLIC_ORIGIN) -> None:
    posts = load_posts()
    routes = {
        "/": home(posts),
        "/start-here": start_here(posts),
        "/roadmap": roadmap_page(posts),
        "/tags": tags_page(posts),
        "/sitemap": sitemap_page(posts),
        "/bond-investing/filter-a-bond-list": bond_filter_page(posts),
    }
    for slug, _name in CATEGORIES:
        document = category_page(slug, posts)
        if document:
            routes[f"/{slug}"] = document
    for post in posts:
        document = post_page(post["category_slug"], post["slug"], posts)
        if document:
            routes[post["url"]] = document
    missing = page(
        "Not found",
        f'<article class="{ARTICLE}"><h1>That page is not on the site.</h1><p><a href="/">Back home</a></p></article>',
        posts,
    )
    if dest.exists():
        shutil.rmtree(dest)
    dest.mkdir(parents=True)
    for route, document in routes.items():
        relative = "index.html" if route == "/" else route.strip("/") + "/index.html"
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(document, encoding="utf-8")
    (dest / "404.html").write_text(missing, encoding="utf-8")
    (dest / "rss.xml").write_text(rss(posts, origin), encoding="utf-8")
    if STATIC.exists():
        shutil.copytree(STATIC, dest, dirs_exist_ok=True)
    print(f"Built {len(routes)} pages in {dest}")


def lookup(path: str, posts: list[dict]) -> tuple[str, int]:
    if path == "/":
        return home(posts), 200
    if path == "/start-here":
        return start_here(posts), 200
    if path == "/roadmap":
        return roadmap_page(posts), 200
    if path == "/tags":
        return tags_page(posts), 200
    if path == "/sitemap":
        return sitemap_page(posts), 200
    if path == "/bond-investing/filter-a-bond-list":
        return bond_filter_page(posts), 200
    parts = [part for part in path.split("/") if part]
    document = None
    if len(parts) == 1:
        document = category_page(parts[0], posts)
    elif len(parts) == 2:
        document = post_page(parts[0], parts[1], posts)
    if document:
        return document, 200
    return page(
        "Not found",
        f'<article class="{ARTICLE}"><h1>That page is not on the site.</h1><p><a href="/">Back home</a></p></article>',
        posts,
    ), 404


TYPES = {
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
    ".xml": "application/rss+xml; charset=utf-8",
    ".pdf": "application/pdf",
}


def static_file(path: str) -> Path | None:
    relative = path.lstrip("/")
    if not relative or relative.endswith("/"):
        return None
    candidate = (STATIC / relative).resolve()
    if STATIC.resolve() not in candidate.parents or not candidate.is_file():
        return None
    return candidate


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        path = urlparse(self.path).path
        asset = static_file(path)
        if asset:
            kind = TYPES.get(asset.suffix.lower(), "application/octet-stream")
            payload = asset.read_bytes()
            self.respond(payload, kind)
            return
        posts = load_posts()
        route = path.rstrip("/") or "/"
        if route == "/rss.xml":
            self.respond(rss(posts).encode("utf-8"), TYPES[".xml"])
            return
        document, status = lookup(route, posts)
        self.respond(document.encode("utf-8"), "text/html; charset=utf-8", status)

    def respond(self, payload: bytes, content_type: str, status: int = 200) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt: str, *args) -> None:
        print(f"[{self.log_date_time_string()}] {fmt % args}")


def public_origin() -> str:
    configured = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL", "").strip()
    if configured:
        return configured if configured.startswith("http") else f"https://{configured}"
    return PUBLIC_ORIGIN


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        build_site(origin=public_origin())
    else:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
        print(f"{SITE_NAME} is running at http://{HOST}:{PORT}/")
        server.serve_forever()
