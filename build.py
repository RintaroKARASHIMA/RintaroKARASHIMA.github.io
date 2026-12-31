"""Static site generator for rintarokarashima.github.io.

    python build.py            # build into _site/
    python build.py --serve    # build, then preview at http://localhost:8000

Content lives in data/*.yml, markup in templates/, assets in static/.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fnmatch
import functools
import http.server
import re
import shutil
from itertools import groupby
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markupsafe import Markup

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
TEMPLATE_DIR = ROOT / "templates"
ICON_DIR = ROOT / "icons"
STATIC_DIR = ROOT / "static"
OUT_DIR = ROOT / "_site"

SITE = {
    "title": "Rintaro KARASHIMA | 辛嶋凜太郎",
    "description": "Discover everything about Rintaro Karashima right here.",
    "url": "https://rintarokarashima.github.io",
    "lang": "ja",
    "google_analytics": "G-DBHFT68FTQ",
    # Footer copyright end year. The build year is used once it is later than this.
    "copyright_until": 2027,
}

# url: the page's path on the site; template: file under templates/pages/
PAGES = [
    {"url": "/", "template": "index.html"},
    {
        "url": "/publications/",
        "template": "publications.html",
        "title": "Publications",
        "title_ja": "研究実績",
        "description": "Journal articles and conference presentations by Rintaro Karashima.",
        "lead": "Journal articles and conference presentations. / 論文および学会発表の一覧です。",
    },
    {
        "url": "/experience/",
        "template": "experience.html",
        "title": "Experience",
        "title_ja": "経歴",
        "description": "Career, education, skills, awards, and languages of Rintaro Karashima.",
    },
]

NAV = [
    ("Home", "/"),
    ("Publications", "/publications/"),
    ("Experience", "/experience/"),
    ("Contact", "/#contact"),
]

# Files in static/ that must never be published (personal documents etc.)
STATIC_EXCLUDE = ["*履歴書*", "desktop.ini", ".DS_Store"]

PUB_TYPES = {
    # type: (badge label, filter group)
    "journal": ("Journal Article", "paper"),
    "preprint": ("Preprint", "paper"),
    "oral": ("Oral", "oral"),
    "poster": ("Poster", "poster"),
    "thesis": ("Master's Thesis", "thesis"),
}

# Publication link keys in display order -> button label
LINK_TYPES = [
    ("arxiv", "arXiv"),
    ("paper", "Paper"),
    ("abstract", "Abstract"),
    ("poster", "Poster"),
    ("slides", "Slides"),
    ("code", "Code"),
    ("url", "Website"),
]

EXPERIENCE_TYPES = {
    "work": "Work",
    "research": "Research Project",
    "internship": "Internship",
    "extracurricular": "Extracurricular",
    "part-time": "Part-time",
}


def load_data() -> dict:
    data = {}
    for path in sorted(DATA_DIR.glob("*.yml")):
        data[path.stem] = yaml.safe_load(path.read_text(encoding="utf-8")) or []
    return data


def build_context(data: dict) -> dict:
    """Derive sorted / grouped / counted views from the raw data."""
    pubs = sorted(data["publications"], key=lambda p: p["date"], reverse=True)
    for p in pubs:
        p["badge"], p["group"] = PUB_TYPES[p["type"]]

    jobs = sorted(data["experience"], key=lambda j: j["start"], reverse=True)
    for j in jobs:
        j["type_label"] = EXPERIENCE_TYPES.get(j["type"], j["type"])

    is_talk = lambda p: p["type"] in ("oral", "poster")
    stats = {
        "papers": sum(p["group"] == "paper" for p in pubs),
        "talks": sum(is_talk(p) for p in pubs),
        "international": sum(is_talk(p) and p.get("lang") == "en" for p in pubs),
    }

    return {
        **data,
        "publications": pubs,
        "pubs_by_year": [(year, list(items)) for year, items in groupby(pubs, key=lambda p: p["date"].year)],
        "experience": jobs,
        "current_job": jobs[0] if jobs else None,
        "stats": stats,
    }


def relative_url(target: str, page_url: str) -> str:
    """Turn a site path ("/experience/", "/#contact") into a path relative to page_url,
    so the generated site works on any host path, including a local preview server."""
    if target.startswith(("http://", "https://", "mailto:")):
        return target
    depth = page_url.strip("/").count("/") + 1 if page_url.strip("/") else 0
    prefix = "../" * depth
    path = target.lstrip("/")
    return (prefix + path) or "./"


def format_date(value, fmt: str = "%b %Y") -> str:
    return value.strftime(fmt) if isinstance(value, (dt.date, dt.datetime)) else ""


@functools.lru_cache(maxsize=None)
def _load_icon(name: str) -> tuple[str, str]:
    """Return (viewBox, inner markup) of icons/<name>.svg, e.g. name="brands/github"."""
    svg = (ICON_DIR / f"{name}.svg").read_text(encoding="utf-8")
    view_box = re.search(r'viewBox="([^"]+)"', svg).group(1)
    inner = re.sub(r"<!--.*?-->", "", svg.split(">", 1)[1].rsplit("</svg>", 1)[0])
    return view_box, inner


def icon(name: str, css_class: str = "") -> Markup:
    """Inline SVG icon (Font Awesome Free, CC BY 4.0) sized to 1em height, colored by currentColor."""
    view_box, inner = _load_icon(name)
    _, _, w, h = (float(v) for v in view_box.split())
    classes = " ".join(filter(None, ["c-icon", css_class]))
    return Markup(
        f'<svg class="{classes}" viewBox="{view_box}" style="width:{w / h:.3f}em" '
        f'aria-hidden="true" focusable="false">{inner}</svg>'
    )


def clean_output() -> None:
    """Empty _site/ but keep the directory itself, so a preview server running
    inside it (e.g. Live Server on Windows) does not block the rebuild."""
    OUT_DIR.mkdir(exist_ok=True)
    for child in OUT_DIR.iterdir():
        shutil.rmtree(child) if child.is_dir() else child.unlink()


def build() -> None:
    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        autoescape=True,
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["date"] = format_date
    env.globals["icon"] = icon

    context = build_context(load_data())

    clean_output()
    shutil.copytree(STATIC_DIR, OUT_DIR, ignore=shutil.ignore_patterns(*STATIC_EXCLUDE), dirs_exist_ok=True)

    for page in PAGES:
        template = env.get_template(f"pages/{page['template']}")
        html = template.render(
            site=SITE,
            page=page,
            nav=NAV,
            link_types=LINK_TYPES,
            show_summary=False,
            url=functools.partial(relative_url, page_url=page["url"]),
            year=max(dt.date.today().year, SITE["copyright_until"]),
            **context,
        )
        dest = OUT_DIR / page["url"].strip("/") / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html, encoding="utf-8")
        print(f"  {page['url']:<16} -> {dest.relative_to(ROOT)}")

    write_sitemap()
    leaked = [p for p in OUT_DIR.rglob("*") if any(fnmatch.fnmatch(p.name, pat) for pat in STATIC_EXCLUDE)]
    if leaked:
        raise SystemExit(f"Excluded files found in output: {leaked}")
    print(f"Built {len(PAGES)} pages into {OUT_DIR.relative_to(ROOT)}/")


def write_sitemap() -> None:
    today = dt.date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{SITE['url']}{p['url']}</loc><lastmod>{today}</lastmod></url>" for p in PAGES
    )
    (OUT_DIR / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
        encoding="utf-8",
    )


def serve(port: int) -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT_DIR))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as httpd:
        print(f"Serving {OUT_DIR.name}/ at http://localhost:{port}  (Ctrl+C to stop)")
        httpd.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--serve", action="store_true", help="preview the built site locally")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    build()
    if args.serve:
        serve(args.port)
