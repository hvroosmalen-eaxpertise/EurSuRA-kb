"""
MkDocs hooks for the EurSuRA Knowledge Base.

Resolves ``[[wikilinks]]`` to relative Markdown links using an index that is
built automatically from page titles and glossary headings — there is no
hand-maintained link table to keep in sync.

Behaviour:

* A link that matches a page title, a title abbreviation, or a glossary term
  resolves to the correct relative path, **including the heading anchor** for
  glossary terms (e.g. ``[[Double Materiality]]`` → ``glossary.md#double-materiality``).
* A link that cannot be resolved and is *not* in ``KNOWN_EXTERNAL`` renders as
  plain text **and emits a build warning**. Under ``mkdocs build --strict`` this
  fails the build, so a broken cross-reference can never silently disappear again.
* ``KNOWN_EXTERNAL`` lists concepts that are deliberately referenced but do not
  (yet) have a page or glossary entry. They render as plain text without a
  warning. To turn one into a real link, add a glossary entry (or page) and
  remove it from this set.
"""

import os
import re
import sys
import logging
from pathlib import Path, PurePosixPath

from markdown.extensions.toc import slugify
from mkdocs.structure.files import File

# Shared kb-framework code. Optional: the site also builds without kb-framework,
# or with a version that has no chat_autostart yet.
_FRAMEWORK_PIPELINE = Path(__file__).resolve().parent.parent / "kb-framework" / "pipeline"
if str(_FRAMEWORK_PIPELINE) not in sys.path:
    sys.path.append(str(_FRAMEWORK_PIPELINE))
try:
    import chat_autostart
except ImportError:
    chat_autostart = None
try:
    import upload_autostart
except ImportError:
    upload_autostart = None

log = logging.getLogger("mkdocs.plugins.eursura.wikilinks")

WIKILINK_RE = re.compile(r"\[\[([^\]|]+?)(?:\|([^\]]+))?\]\]")
HEADING_RE = re.compile(r"^#{2,3}\s+(.+?)\s*#*$", re.MULTILINE)
PAREN_RE = re.compile(r"^(.*?)\s*\(([^)]+)\)\s*$")

# Concepts intentionally referenced without a local target (no page / glossary
# entry yet). These render as plain text and do NOT raise a warning. Add a
# glossary entry and remove the term here to turn it into a live link.
KNOWN_EXTERNAL = {
    "ai continent action plan",
    "artificial intelligence",
    "carbon border adjustment mechanism",
    "carbon disclosure project",
    "carbon leakage",
    "climate change",
    "corporate social responsibility",
    "corporate sustainability due diligence directive",
    "esg (environmental, social, and governance)",
    "ifrs foundation",
    "digital decade policy programme",
    "digital skills indicator",
    "european strategy for a better internet for kids",
    "greenhouse gas",
    "greenwashing",
    "grievance mechanisms in business and human rights",
    "integrated reporting",
    "joint research centre",
    "oecd guidelines for multinational enterprises",
    "paris agreement",
    "principles for responsible investment",
    "renewable energy",
    "science-based targets",
    "science-based targets initiative (sbti)",
    "sustainability accounting standards board",
    "sustainable finance disclosure regulation",
    "un global compact",
    "un guiding principles on business and human rights",
    "union of skills",
    "united nations guiding principles on business and human rights",
    "value chain due diligence",
    # From known_external.txt - auto-recorded external concepts
    "affected communities",
    "ai environmental impact",
    "anti-corruption policy",
    "biodiversity and ecosystems",
    "biodiversity loss",
    "carbon border adjustment mechanism (cbam)",
    "carbon offsets",
    "climate change mitigation",
    "climate-related financial risk",
    "corporate law",
    "corporate sustainability reporting",
    "digital competence",
    "digital decade policy programme",
    "digital skills indicator",
    "dma",
    "double materiality assessment (dma)",
    "due diligence in responsible business conduct",
    "ecodesign for sustainable products regulation",
    "embodied carbon",
    "eu corporate sustainability reporting directive",
    "european strategy for a better internet for kids",
    "expected lifespan",
    "global and national accounts",
    "green software foundation",
    "greenhouse gas emissions reporting",
    "grievance mechanisms in business and human rights",
    "ifrs",
    "ifrs sustainability standards",
    "impact assessment",
    "joint research centre",
    "life-cycle assessment",
    "lifecycle assessment",
    "material",
    "multinational enterprises",
    "multiple capitals framework",
    "national contact points (oecd)",
    "national contact points for responsible business conduct",
    "oecd due diligence guidance for responsible business conduct",
    "own workforce",
    "pollution",
    "renewable energy",
    "science based targets initiative (sbti)",
    "sfdr",
    "stakeholder theory",
    "supply chain transparency",
    "sustainability transformation",
    "sustainable finance disclosure regulation (sfdr)",
    "sustainable resource use",
    "time reserved",
    "union of skills",
    "water and marine resources",
    "whistleblowers",
    "workers in the value chain",
    "working conditions",
    "atmospheric physics",
    "carbon stock",
    "climate models",
    "climate sensitivity",
    "collaborative networks",
    "cyber-physical sensing networks",
    "cyber-physical systems",
    "digital transformation",
    "disaster governance",
    "financial inclusion",
    "greenhouse gas study",
    "industry 4.0",
    "industry 5.0",
    "international human rights law",
    "internet of things",
    "klettner et al., 2014",
    "land use change",
    "marine environment protection committee",
    "multi-agent autonomous fleets",
    "real-time source attribution",
    "refugee law",
    "spatiotemporal graph neural networks",
    "thermodynamics",
    "wced, 1987",
    "bristol green capital partnership",
    "bristol city council",
    "passivhaus",
}

# Short synonyms that do not appear literally in any title or heading.
# Normalised link text → docs-relative target (optionally with #anchor).
MANUAL_ALIASES = {
    "sme": "standards/vsme/index.md",
    "smes": "standards/vsme/index.md",
    "small and medium-sized enterprises": "standards/vsme/index.md",
    "un sdgs": "frameworks/un-sdgs/index.md",
    "sdgs": "frameworks/un-sdgs/index.md",
    "sustainable development goals": "frameworks/un-sdgs/index.md",
    "eu taxonomy": "standards/eu-taxonomy/index.md",
    "ghg protocol": "standards/ghg-protocol/index.md",
    "greenhouse gas protocol": "standards/ghg-protocol/index.md",
    "greenhouse gas protocol (ghg protocol)": "standards/ghg-protocol/index.md",
    "greenhouse gas emissions": "standards/ghg-protocol/index.md",
    "ghg emissions": "standards/ghg-protocol/index.md",
    "corporate sustainability reporting directive": "standards/csrd/index.md",
    "corporate sustainability reporting directive (csrd)": "standards/csrd/index.md",
    "european sustainability reporting standards": "standards/esrs/index.md",
    "european sustainability reporting standards (esrs)": "standards/esrs/index.md",
    "voluntary sustainability reporting standard for smes": "standards/vsme/index.md",
    "voluntary sustainability reporting standard for smes (vsme)": "standards/vsme/index.md",
    "vsme (voluntary sustainability reporting standard for smes)": "standards/vsme/index.md",
    "vsme standard": "standards/vsme/index.md",
    "task force on climate-related financial disclosures": "frameworks/tcfd/index.md",
    "task force on climate-related financial disclosures (tcfd)": "frameworks/tcfd/index.md",
    "global reporting initiative (gri)": "frameworks/gri/index.md",
    "esrs 1": "standards/esrs/index.md",
    "esrs e1": "standards/esrs/index.md",
    "efrag": "glossary.md#european-financial-reporting-advisory-group",
    "european financial reporting advisory group": "glossary.md#european-financial-reporting-advisory-group",
    "european financial reporting advisory group (efrag)": "glossary.md#european-financial-reporting-advisory-group",
    "issb": "standards/issb/index.md",
    "international sustainability standards board": "standards/issb/index.md",
    "ifrs s1": "standards/issb/index.md",
    "ifrs s2": "standards/issb/index.md",
    "ifrs s2 climate-related disclosures": "standards/issb/index.md",
    "csddd": "standards/csddd/index.md",
    "corporate sustainability due diligence directive": "standards/csddd/index.md",
    "corporate sustainability due diligence directive (csddd)": "standards/csddd/index.md",
    "sfdr": "standards/sfdr/index.md",
    "sustainable finance disclosure regulation": "standards/sfdr/index.md",
    "sustainable finance disclosure regulation (sfdr)": "standards/sfdr/index.md",
    "scope 1": "glossary.md#scope-1-emissions",
    "scope 2": "glossary.md#scope-2-emissions",
    "scope 3": "glossary.md#scope-3-emissions",
    "scope 1, 2, and 3": "glossary.md#scope-1-emissions",
    "scope 1, 2, and 3 emissions": "glossary.md#scope-1-emissions",
    "materiality assessment": "glossary.md#double-materiality",
    "double materiality assessment": "glossary.md#double-materiality",
}

# Populated by on_config(); normalised link text → docs-relative target.
LINK_INDEX = {}

# Populated by on_config(): KNOWN_EXTERNAL plus any terms listed in
# config/known_external.txt (one per line). Terms here render as plain text without
# a warning. bootstrap.py appends auto-generated external concepts to that file so a
# from-scratch build passes --strict. Edit the file to promote a term to a real link.
RUNTIME_EXTERNAL = set(KNOWN_EXTERNAL)


def _norm(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def _register(index, key, target):
    # First registration wins; callers add higher-priority tiers first.
    index.setdefault(_norm(key), target)


def _read_title(md_text):
    if not md_text.startswith("---"):
        return None
    end = md_text.find("\n---", 3)
    if end == -1:
        return None
    for line in md_text[3:end].splitlines():
        if line.strip().lower().startswith("title:"):
            return line.split(":", 1)[1].strip().strip("\"'")
    return None


def _index_titles(index, docs_dir):
    for md in sorted(Path(docs_dir).rglob("*.md")):
        rel = md.relative_to(docs_dir).as_posix()
        title = _read_title(md.read_text(encoding="utf-8"))
        if not title:
            continue
        _register(index, title, rel)
        if "—" in title:  # "ABBR — Full Name" → register both sides
            abbr, _, full = title.partition("—")
            _register(index, abbr, rel)
            _register(index, full, rel)
        paren = PAREN_RE.match(title)  # "Name (ABBR)" → register name and abbr
        if paren:
            _register(index, paren.group(1), rel)
            _register(index, paren.group(2), rel)


def _index_glossary(index, docs_dir):
    glossary = Path(docs_dir) / "glossary.md"
    if not glossary.exists():
        return
    for heading in HEADING_RE.findall(glossary.read_text(encoding="utf-8")):
        if heading.strip().lower() == "glossary":
            continue
        anchor = "glossary.md#" + slugify(heading, "-")
        _register(index, heading, anchor)
        paren = PAREN_RE.match(heading)
        if paren:
            _register(index, paren.group(1), anchor)  # name without abbr
            _register(index, paren.group(2), anchor)  # abbr alone
        if "/" in heading:  # "IFRS S1 / IFRS S2" → each side
            for part in heading.split("/"):
                _register(index, part, anchor)


def _index_slugs(index, docs_dir):
    """Register each page's slug (folder name for index.md, else file stem) as a
    lowest-priority link target, so e.g. ``[[eu-taxonomy]]`` resolves to that page."""
    for md in sorted(Path(docs_dir).rglob("*.md")):
        rel = md.relative_to(docs_dir).as_posix()
        slug = md.parent.name if md.name == "index.md" else md.stem
        if slug:
            _register(index, slug, rel)


def _load_known_external(docs_dir):
    """KNOWN_EXTERNAL plus normalised terms from config/known_external.txt, if present."""
    ext = set(KNOWN_EXTERNAL)
    kx = Path(docs_dir).parent / "config" / "known_external.txt"
    if kx.exists():
        for line in kx.read_text(encoding="utf-8").splitlines():
            term = _norm(line)
            if term and not term.startswith("#"):
                ext.add(term)
    return ext


def _build_reports_index(docs_dir):
    """Walk docs/reports/**/*.md and bucket each page by its ``domain:`` tags.
    Entries are (display_title, rel_path, report_type) tuples. Used by
    `on_page_markdown` to inject a per-domain "Sources & further reading"
    section on each canonical standards/frameworks page."""
    import yaml as _yaml
    REPORTS_BY_DOMAIN.clear()
    reports_dir = Path(docs_dir) / "reports"
    if not reports_dir.is_dir():
        return
    for md in sorted(reports_dir.rglob("*.md")):
        if md.name == "index.md":
            continue
        text = md.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---", text, re.DOTALL)
        if not m:
            continue
        try:
            fm = _yaml.safe_load(m.group(1)) or {}
        except Exception:
            continue
        domains = fm.get("domain") or []
        if isinstance(domains, str):
            domains = [domains]
        if not domains:
            continue
        title = fm.get("nav_title") or fm.get("title") or md.stem
        rtype = str(fm.get("report_type", "")).lower() or "other"
        rel = md.relative_to(Path(docs_dir)).as_posix()
        for d in domains:
            REPORTS_BY_DOMAIN.setdefault(str(d).upper(), []).append(
                (str(title), rel, rtype))


def on_startup(command, dirty, **kwargs):
    """Start the "Ask the KB" chat server and the "Add a source" upload server
    together with ``mkdocs serve`` (not for ``build``; see
    kb-framework/pipeline/server_autostart.py)."""
    for server in (chat_autostart, upload_autostart):
        if server:
            server.start(Path(__file__).parent, command, log=log.info)


def on_shutdown(**kwargs):
    """Stop the servers again, if on_startup started them."""
    for server in (chat_autostart, upload_autostart):
        if server:
            server.stop()


def on_files(files, config, **kwargs):
    """Expose every ingested source in ``pipeline/processed/`` (PDF or Markdown)
    under ``assets/sources/`` so report pages can link back to the original
    (issue #15). The folder is gitignored, so files only ship via the published
    site — nothing is committed to the docs tree."""
    processed = Path(config["docs_dir"]).parent / "pipeline" / "processed"
    if not processed.is_dir():
        return files
    # Markdown sources are handled via a .md.txt rename so mkdocs treats them
    # as static assets rather than pages (avoids a nav/plugin round-trip).
    for src in list(processed.glob("*.pdf")) + list(processed.glob("*.md")):
        published_name = src.name + ".txt" if src.suffix.lower() == ".md" else src.name
        f = File(
            path=f"assets/sources/{published_name}",
            src_dir=str(processed.parent.parent),
            dest_dir=config["site_dir"],
            use_directory_urls=False,
        )
        # ``File`` resolves ``src_uri`` from ``src_dir`` + ``path`` — but our source
        # lives at ``pipeline/processed/<name>`` while we publish it at
        # ``assets/sources/<name>``. Point abs_src_path directly instead.
        f.abs_src_path = str(src)
        files.append(f)
    return files


def on_config(config, **kwargs):
    """Build the wikilink index once, before any page is rendered."""
    docs_dir = config["docs_dir"]

    # Copy shared assets from kb-framework so they are available at build time.
    # Only write when the content differs: under `mkdocs serve` the docs dir is
    # watched, so an unconditional rewrite touches the file on every build and
    # triggers an endless rebuild loop.
    fw_dir = Path(docs_dir).parent / ".." / "kb-framework"
    for name in ("mermaid-toolbar.js", "kb-chat.js", "kb-upload.js"):
        local = Path(docs_dir) / "assets" / "javascripts" / name
        source = fw_dir / "assets" / "javascripts" / name
        if source.exists():
            content = source.read_bytes()
            if not local.exists() or local.read_bytes() != content:
                local.parent.mkdir(parents=True, exist_ok=True)
                local.write_bytes(content)
    LINK_INDEX.clear()
    # Priority order (first wins): manual aliases, page titles, glossary terms, slugs.
    for key, target in MANUAL_ALIASES.items():
        _register(LINK_INDEX, key, target)
    _index_titles(LINK_INDEX, docs_dir)
    _index_glossary(LINK_INDEX, docs_dir)
    _index_slugs(LINK_INDEX, docs_dir)
    RUNTIME_EXTERNAL.clear()
    RUNTIME_EXTERNAL.update(_load_known_external(docs_dir))
    _build_reports_index(docs_dir)
    log.info("wikilinks: indexed %d link targets", len(LINK_INDEX))
    return config


def _domain_tags_for(meta):
    """Normalise frontmatter ``domain:`` into an upper-case list for lookup."""
    doms = (meta or {}).get("domain") or []
    if isinstance(doms, str):
        doms = [doms]
    return [str(d).upper() for d in doms]


def _render_sources_section(meta, current_dir):
    """Build a Markdown 'Sources & further reading' section for the canonical
    page described by ``meta``, listing every report whose ``domain:`` tag
    overlaps, grouped by ``report_type:`` and alphabetised within each group.
    Returns an empty string if there are no matching reports."""
    tags = _domain_tags_for(meta)
    collected: dict[str, list[tuple[str, str]]] = {}
    seen_paths: set[str] = set()
    for tag in tags:
        for title, rel, rtype in REPORTS_BY_DOMAIN.get(tag, []):
            if rel in seen_paths:
                continue
            seen_paths.add(rel)
            collected.setdefault(rtype, []).append((title, rel))
    if not collected:
        return ""
    lines = ["", "## Sources & further reading", ""]
    order = [k for k, _ in REPORT_TYPE_GROUPS] + sorted(
        k for k in collected if k not in {g[0] for g in REPORT_TYPE_GROUPS}
    )
    labels = dict(REPORT_TYPE_GROUPS)
    for key in order:
        items = collected.get(key)
        if not items:
            continue
        lines.append(f"**{labels.get(key, key.title())}**")
        lines.append("")
        for title, rel in sorted(items, key=lambda t: t[0].lower()):
            href = os.path.relpath(rel, str(current_dir)).replace("\\", "/")
            lines.append(f"- [{title}]({href})")
        lines.append("")
    return "\n".join(lines)


def _meta_line(meta):
    """Render selected frontmatter as a visible metadata line, or '' if none."""
    parts = []
    if meta.get("content_type"):
        parts.append(f"**Type:** `{meta['content_type']}`")
    domain = meta.get("domain")
    if domain:
        if isinstance(domain, list):
            domain = ", ".join(str(d) for d in domain)
        parts.append(f"**Domain:** `{domain}`")
    if meta.get("status"):
        parts.append(f"**Status:** `{meta['status']}`")
    return " · ".join(parts)


def _inject_meta(markdown, meta):
    """Insert a metadata line (and a banner for generated pages) below the H1."""
    block = []
    if meta.get("generated"):
        block += [
            '!!! warning "Generated page"',
            "    This page is generated from its source articles and is "
            "regenerated automatically. Edits made here are overwritten — "
            "change the source pages or the synthesis configuration instead.",
            "",
        ]
    line = _meta_line(meta)
    if line:
        block.append(line)
    if not block:
        return markdown
    out, injected = [], False
    for row in markdown.splitlines():
        out.append(row)
        if not injected and row.startswith("# "):
            out.append("")
            out.extend(block)
            injected = True
    return "\n".join(out) if injected else markdown


def _inject_source_link(markdown, meta, current_dir, docs_dir):
    """Append a 'Source document' footer link to the ingested source file, if
    any (issue #15). The file itself is published by on_files() under
    ``assets/sources/``; this just adds the visible link. Silent no-op if the
    page has no ``source_file`` or the file is missing from ``pipeline/processed/``.
    A source that came from the web also gets a link to its address; a saved
    web page (``.html``) is not published, so it gets only that link."""
    source_file = (meta or {}).get("source_file")
    source_url = str((meta or {}).get("source_url") or "")
    if re.match(r"https?://[^\s<>]+$", source_url):
        markdown = markdown.rstrip() + f"\n\n---\n\n**Web source:** <{source_url}>"
    if not source_file or source_file.lower().endswith(".html"):
        return markdown
    src_path = Path(docs_dir).parent / "pipeline" / "processed" / source_file
    if not src_path.is_file():
        return markdown
    published_name = (
        source_file + ".txt" if source_file.lower().endswith(".md") else source_file
    )
    rel = os.path.relpath(f"assets/sources/{published_name}",
                          str(current_dir)).replace("\\", "/")
    footer = (
        "\n\n---\n\n"
        f"**Source document:** [{source_file}]({rel})"
    )
    return markdown.rstrip() + footer


# Index populated by on_files(): domain_tag → list of (title, rel_path, report_type).
REPORTS_BY_DOMAIN: dict[str, list[tuple[str, str, str]]] = {}


REPORT_TYPE_GROUPS = [
    ("standards-guidance", "Standards guidance"),
    ("template",           "Templates"),
    ("handbook",           "Handbooks"),
    ("policy",             "Policy"),
    ("webinar",            "Webinars"),
    ("academic",           "Academic papers"),
]


def _regroup_reports_section(section):
    """Given the ``2026`` reports Section, rebuild its children as:
    [Overview page, <Section per report_type with its Pages inside>].
    Pages within each sub-group are sorted alphabetically by display label."""
    from mkdocs.structure.nav import Section
    overview = None
    buckets: dict[str, list] = {}
    for item in section.children:
        if not hasattr(item, "file") or item.file is None:
            continue
        if item.file.src_path.replace("\\", "/").endswith("reports/2026/index.md"):
            overview = item
            continue
        page = item.file.page
        if page is None:
            continue
        rtype = str((page.meta or {}).get("report_type", "")).lower() or "other"
        buckets.setdefault(rtype, []).append(item)

    new_children = []
    if overview is not None:
        new_children.append(overview)
    seen = set()
    for key, title in REPORT_TYPE_GROUPS:
        items = sorted(buckets.get(key, []), key=lambda it: (it.title or "").lower())
        if not items:
            continue
        sub = Section(title=title, children=items)
        for it in items:
            it.parent = sub
        new_children.append(sub)
        seen.add(key)
    # Anything with an unknown report_type lands in a catch-all so it does not
    # vanish from the nav; drives a UNTAGGED_REPORT_TYPE lint finding next build.
    leftover = [it for k, lst in buckets.items() if k not in seen for it in lst]
    if leftover:
        sub = Section(title="Other", children=sorted(leftover, key=lambda it: (it.title or "").lower()))
        for it in leftover:
            it.parent = sub
        new_children.append(sub)

    section.children = new_children


def on_nav(nav, config, files, **kwargs):
    """Three jobs:

    1. Replace the flat ``Reports / 2026`` list with sub-sections grouped by
       each page's ``report_type:`` frontmatter.
    2. Honour ``nav_title:`` as the sidebar label, falling back to ``title:``
       (MkDocs' own default). Keeps long H1s legible on the page while giving
       the nav a tidier short label.
    3. Prepend a non-English language badge (``[NL]`` today; add further codes
       to ``LANG_BADGES`` as the corpus grows)."""
    LANG_BADGES = {"nl": "[NL] "}

    def find_year_section(items, year="2026"):
        for item in items:
            if hasattr(item, "children") and item.children:
                if item.title == year:
                    return item
                found = find_year_section(item.children, year)
                if found is not None:
                    return found
        return None

    def walk(items):
        for item in items:
            if hasattr(item, "children") and item.children:
                walk(item.children)
            elif hasattr(item, "file") and item.file is not None:
                page = item.file.page
                if page is None:
                    continue
                meta = page.meta or {}
                nav_title = meta.get("nav_title")
                if nav_title:
                    item.title = str(nav_title)
                lang = str(meta.get("language", "")).lower()
                badge = LANG_BADGES.get(lang)
                if badge:
                    item.title = (badge + (item.title or ""))
    walk(nav.items)

    year_section = find_year_section(nav.items)
    if year_section is not None:
        _regroup_reports_section(year_section)
    return nav


def _inject_sources_section(markdown, meta, current_dir):
    """Append a 'Sources & further reading' section to canonical domain pages
    (standards / frameworks index pages) listing all report pages that share
    one of this page's ``domain:`` tags. No-op on anything else."""
    ct = str((meta or {}).get("content_type", "")).lower()
    if ct not in ("standard", "framework"):
        return markdown
    section = _render_sources_section(meta, current_dir)
    if not section:
        return markdown
    return markdown.rstrip() + "\n" + section


def on_page_markdown(markdown, page, config, **kwargs):
    src = page.file.src_path.replace("\\", "/")
    current_dir = PurePosixPath(src).parent
    markdown = _inject_meta(markdown, page.meta or {})
    markdown = _inject_sources_section(markdown, page.meta or {}, current_dir)
    markdown = _inject_source_link(markdown, page.meta or {}, current_dir,
                                   config["docs_dir"])

    def replace(match):
        # Inside Markdown tables the alias pipe is escaped as ``\|``; strip a
        # trailing backslash so ``[[Target\|Alias]]`` resolves like ``[[Target|Alias]]``.
        link_key = match.group(1).strip().rstrip("\\")
        display = (match.group(2) or link_key).strip()
        target = LINK_INDEX.get(_norm(link_key))
        if not target:
            if _norm(link_key) not in RUNTIME_EXTERNAL:
                log.warning("wikilinks: unresolved [[%s]] in %s", link_key, src)
            return display  # plain text, no broken anchor
        path, _, anchor = target.partition("#")
        rel = os.path.relpath(path, str(current_dir)).replace("\\", "/")
        return f"[{display}]({rel}#{anchor})" if anchor else f"[{display}]({rel})"

    return WIKILINK_RE.sub(replace, markdown)
