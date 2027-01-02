#!/usr/bin/env python3
"""Lightweight no-dependency link and asset smoke test for the static portfolio."""
from __future__ import annotations
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
# Include every active case study. The old prototype gallery (explore.html) is not linked.
PAGES = [ROOT / "index.html"] + sorted(
    page for page in (ROOT / "projects").glob("*.html")
    if page.name != "explore.html"
)
CSS_FILES = [
    ROOT / "assets/site-v3.css",
    ROOT / "assets/site-refinement.css",
    ROOT / "assets/hero-arc.css",
    ROOT / "assets/hero-motion.css",
    ROOT / "assets/category-pages.css",
    ROOT / "assets/portfolio-polish.css",
    ROOT / "assets/awards-compact.css",
    ROOT / "assets/evidence-pages.css",
    ROOT / "assets/coverflow-work.css",
    ROOT / "assets/beyond-spin.css",
    ROOT / "assets/editorial.css",
]
JS = ROOT / "assets/site-v3.js"
ISSUES = []

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []
        self.anchors = set()
    def handle_starttag(self, tag, attrs):
        props = dict(attrs)
        if props.get("id"): self.anchors.add(props["id"])
        for key in ("href", "src"):
            if props.get(key): self.references.append(props[key])

def resolve(page, raw):
    parsed = urlsplit(raw)
    if parsed.scheme or parsed.netloc or raw.startswith(("//", "mailto:", "tel:", "data:")):
        return None
    pathname = unquote(parsed.path)
    target = ROOT / pathname.lstrip("/") if pathname.startswith("/") else page.parent / pathname
    if not pathname:
        target = page
    if not target.suffix and target.is_dir():
        target = target / "index.html"
    return target.resolve(), parsed.fragment

for page in PAGES:
    if not page.exists():
        ISSUES.append(f"Missing HTML: {page.relative_to(ROOT)}")
        continue
    source = page.read_text("utf-8")
    parser = Links()
    parser.feed(source)
    for raw in parser.references:
        dest = resolve(page, raw)
        if not dest:
            continue
        path, fragment = dest
        try:
            path.relative_to(ROOT)
        except ValueError:
            ISSUES.append(f"Unsafe external relative path in {page.name}: {raw}")
            continue
        if not path.exists():
            ISSUES.append(f"Broken link in {page.relative_to(ROOT)}: {raw}")
            continue
        if fragment and path.suffix == ".html":
            target = Links()
            target.feed(path.read_text("utf-8"))
            if fragment not in target.anchors:
                ISSUES.append(f"Unknown anchor in {page.relative_to(ROOT)}: {raw}")

# New editorial home: preserve original artwork in accessible Lab links,
# while the central portrait is used for the professional introduction.
home = (ROOT / "index.html").read_text("utf-8")
for required in [
    "assets/hero/portrait.webp",
    "assets/hero/robot-dog.webp",
    "assets/hero/medical-monitor.webp",
    "assets/hero/camera-trap.webp",
    "assets/hero/deer.webp",
    "assets/portraits/reshma-mountains.jpg",
]:
    if required not in home:
        ISSUES.append(f"Missing home artwork reference: {required}")
    target = ROOT / required
    if not target.exists() or target.stat().st_size < 1000:
        ISSUES.append(f"Home artwork missing or unexpectedly small: {required}")
for topic in ["robotics", "vision", "health", "conservation"]:
    if f'href="projects/{topic}.html"' not in home:
        ISSUES.append(f"Missing Lab navigation to {topic} area")
    if not (ROOT / "projects" / f"{topic}.html").exists():
        ISSUES.append(f"Missing category page for {topic}")
for anchor in ["home", "selected-work", "approach", "experience", "about", "skills",
               "lab", "fieldnotes", "beyond", "contact", "monark-health", "wayfair-externship"]:
    if f'id="{anchor}"' not in home:
        ISSUES.append(f"Missing portfolio section or legacy anchor: {anchor}")
for featured in ["hecos-health", "asu-research", "wayfair-agents", "camera-trap-location-shift"]:
    if f'href="projects/{featured}.html"' not in home:
        ISSUES.append(f"Missing featured case study: {featured}")
if "People first." not in home or 'id="hero-title"' not in home:
    ISSUES.append("Missing editorial introduction")
if "Deployed on clinic domain" not in home or "not patient adoption or clinical validation" not in home:
    ISSUES.append("HECOS status or benchmark qualification missing")

for css in CSS_FILES:
    if not css.exists():
        ISSUES.append(f"Missing CSS: {css.relative_to(ROOT)}")
        continue
    for reference in re.findall(r"url\(\s*['\"]?([^)'\"]+)", css.read_text("utf-8")):
        if reference.startswith(("http", "data:")):
            continue
        resource = (css.parent / reference).resolve()
        if not resource.exists():
            ISSUES.append(f"Broken CSS asset URL in {css.name}: {reference}")

if JS.exists():
    proc = subprocess.run(["node", "--check", str(JS)], capture_output=True, text=True)
    if proc.returncode:
        ISSUES.append("JavaScript syntax failed: " + proc.stderr.strip())
else:
    ISSUES.append("Missing JavaScript")

# Role identity: Health Tracker is the Monark Health freelance project,
# not a second job, and TOM remains a community milestone.
if home.count("<h3>Monark Health</h3>") != 1:
    ISSUES.append("Expected exactly one Monark Health professional timeline entry")
if "<h3>Health Tracker</h3>" in home:
    ISSUES.append("Health Tracker incorrectly duplicated as its own role")
if "<h3>Arizona State University</h3>" not in home:
    ISSUES.append("Missing unified ASU research role")
if "editorial-timeline" not in home:
    ISSUES.append("Missing professional journey timeline")

# Navigation and original personal artifacts.
if 'href="projects/index.html">Work</a>' not in home:
    ISSUES.append("Work must navigate directly to the case-study index")
if 'Reshma Panibhate <em>(Ray)</em>' not in home:
    ISSUES.append("Preferred navigation name missing")
for link, placement in [("wastewise", "1st place"), ("glacious", "2nd place"), ("recoveryiq", "2nd place")]:
    if not re.search(fr'<a href="projects/{link}\.html"><span>{placement}', home):
        ISSUES.append(f"Award placement missing or changed: {link}")
six_sources = [
    "assets/evidence/personal/foster-puppies.jpg",
    "assets/evidence/personal/animal-facts-journal.png",
    "assets/evidence/personal/my-paintings.png",
    "assets/evidence/volunteer/shelter.jpg",
    "assets/evidence/volunteer/farm.jpg",
    "assets/evidence/volunteer/fire-safety.jpg",
]
for source in six_sources:
    if f'src="{source}"' not in home or not (ROOT / source).is_file():
        ISSUES.append(f"Original photo missing or not displayed: {source}")
if 'class="photo-journal"' not in home:
    ISSUES.append("Personal photo journal is missing")

for file in [ROOT / "assets/beyond-spin.js", ROOT / "assets/coverflow-work.js"]:
    if file.is_file():
        jscheck = subprocess.run(["node", "--check", str(file)], capture_output=True, text=True)
        if jscheck.returncode:
            ISSUES.append(f"Invalid JavaScript syntax: {file.name}: {jscheck.stderr.strip()}")
    else:
        ISSUES.append(f"JavaScript file missing: {file.name}")

# Externship case study: source PDFs must exist and be linked locally.
extern_case = ROOT / "projects" / "wayfair-agents.html"
if not extern_case.is_file():
    ISSUES.append("Missing Externship case-study page")
else:
    extern_html = extern_case.read_text("utf-8")
    for source in ["trend-report.pdf", "content-strategy.pdf"]:
        location = ROOT / "assets/evidence/wayfair" / source
        if not location.is_file() or f"../assets/evidence/wayfair/{source}" not in extern_html:
            ISSUES.append(f"Externship report asset missing or unlinked: {source}")
    if "not a production Wayfair deployment" not in extern_html:
        ISSUES.append("Externship scope caveat is missing")
vision_file = ROOT / "projects/vision.html"
if vision_file.is_file() and 'href="wayfair-agents.html"' not in vision_file.read_text("utf-8"):
    ISSUES.append("Applied AI category does not link the externship case study")
if 'href="projects/wayfair-agents.html"' not in home:
    ISSUES.append("Journey does not link the externship case study")

# Case-study-first Work explorer: filters and full Lab directory.
work_index = ROOT / "projects" / "index.html"
if work_index.is_file():
    work = work_index.read_text("utf-8")
    if 'id="selected-projects"' not in work or 'work-page-cases' not in work:
        ISSUES.append("Case-study explorer missing")
    for feature in ["hecos-health", "asu-research", "wayfair-agents", "camera-trap-location-shift"]:
        if f'href="{feature}.html"' not in work:
            ISSUES.append(f"Missing Work case study: {feature}")
    for category in ["robotics", "vision", "health", "conservation"]:
        if f'href="{category}.html"' not in work:
            ISSUES.append(f"Missing Work Lab destination: {category}")
    for key in ["all", "product", "ai", "research"]:
        if f'data-filter-button="{key}"' not in work:
            ISSUES.append(f"Missing Work filter: {key}")
    if work.count('data-work-category=') != 4:
        ISSUES.append("Work explorer should offer four filterable case studies")

work_js = ROOT / "assets/coverflow-work.js"
if work_js.exists():
    check = subprocess.run(["node", "--check", str(work_js)], capture_output=True, text=True)
    if check.returncode != 0:
        ISSUES.append("Work coverflow JavaScript syntax failed: " + check.stderr.strip())
else:
    ISSUES.append("Missing Work coverflow JavaScript")

for page in PAGES:
    if page.name == "index.html" and page.parent == ROOT:
        continue
    if not page.is_file():
        continue
    content = page.read_text("utf-8")
    if 'Reshma Panibhate <em>(Ray)</em>' not in content:
        ISSUES.append(f"Outdated masthead in {page.relative_to(ROOT)}")
    if "assets/editorial.css?v=1" not in content:
        ISSUES.append(f"Missing shared editorial theme in {page.relative_to(ROOT)}")
    if "https://ray021207.github.io/" in content:
        ISSUES.append(f"Legacy portfolio link in {page.relative_to(ROOT)}")

for category in ["robotics", "vision", "health", "conservation"]:
    file = ROOT / "projects" / f"{category}.html"
    if not file.is_file():
        continue
    content = file.read_text("utf-8")
    if "Selected work,<br>" in content:
        ISSUES.append(f"Unwanted intro reintroduced in {category} category")
    cards = re.findall(r'<article class="category-project reveal">.*?<h3>(.*?)</h3>',
                       content, flags=re.S)
    if not cards:
        ISSUES.append(f"No projects in {category} category")
    if category == "vision" and (not cards or cards[0] != "CV-based fruit grading system"
                                 or cards[-1] != "Clarity"):
        ISSUES.append("Vision project ordering changed; research goes first, hackathons last")
    if category == "conservation" and (not cards or
        cards[0] != "Do camera-trap species classifiers survive a new camera?" or
        cards[-1] != "Glacious"):
        ISSUES.append("Conservation paper should be first, hackathons last")
    if category == "health" and (not cards or cards[0] !=
        "Chest X-ray computer-aided diagnosis" or cards[-1] != "RecoveryIQ"):
        ISSUES.append("Healthcare research should precede hackathons")
    if category == "robotics" and (not cards or cards[0] != "GraphEQA"):
        ISSUES.append("GraphEQA should lead the robotics area")

if ISSUES:
    print("FAILED:")
    for issue in ISSUES:
        print(" -", issue)
    sys.exit(1)
print(f"PASS: {len(PAGES)} active pages, internal links, case-study navigation, and original assets checked.")
