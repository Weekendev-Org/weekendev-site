#!/usr/bin/env python3
"""Make a relative-path copy of the built site for hosted previews (e.g. a claude.ai Artifact link).

The real site uses root paths (/assets/..., /services/) which need a domain root.
This copy rewrites every internal link to a relative file path (services/index.html),
so it works when served from any sub-folder. Usage:
    python3 preview_export.py <output-folder>
"""
import os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(ROOT), "weekendev")
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(ROOT, "preview-export")
SKIP = {"README.md", ".DS_Store"}

def rel(value, depth):
    if not value.startswith("/") or value.startswith("//"):
        return value
    m = re.match(r"/([^?#]*)(.*)", value)
    path, rest = m.group(1), m.group(2)
    if path == "" or path.endswith("/"):
        path += "index.html"
    return "../" * depth + path + rest

ATTR = re.compile(r'((?:href|src|action)=")(/[^"]*)(")')

def rewrite(text, depth):
    return ATTR.sub(lambda m: m.group(1) + rel(m.group(2), depth) + m.group(3), text)

# Forms can't submit inside a hosted preview: go straight to the thank-you page instead.
FORM_SHIM = """<script>document.addEventListener("submit",function(e){var f=e.target;if(f.matches("[data-contact-form]")){e.preventDefault();location.href=f.getAttribute("action");}});</script>"""

def strip_wrappers(html):
    """The entry page is wrapped in a document skeleton at publish time, so drop ours."""
    html = re.sub(r"<!doctype html>\s*", "", html, flags=re.I)
    html = re.sub(r"<html[^>]*>\s*|</html>\s*|<head>\s*|</head>\s*|</body>\s*", "", html)
    html = re.sub(r"<body[^>]*>", "", html)
    html = re.sub(r'<meta charset="utf-8">\s*<meta name="viewport"[^>]*>\s*', "", html)
    return html

if os.path.exists(OUT):
    shutil.rmtree(OUT)
for dirpath, dirs, files in os.walk(SITE):
    for name in files:
        if name in SKIP:
            continue
        src = os.path.join(dirpath, name)
        relpath = os.path.relpath(src, SITE)
        dst = os.path.join(OUT, relpath)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        depth = relpath.count(os.sep)
        if name.endswith(".html"):
            html = rewrite(open(src, encoding="utf-8").read(), depth)
            html = html.replace("</body>", FORM_SHIM + "\n</body>")
            if relpath == "index.html":
                html = re.sub(r"<title>.*?</title>", "<title>Weekendev Website</title>", html, count=1)
                html = strip_wrappers(html)
            open(dst, "w", encoding="utf-8").write(html)
        elif name == "quiz.js":
            # quiz.js builds a contact link; the quiz page sits one folder deep
            js = open(src, encoding="utf-8").read().replace('href="/contact/?topic=audit"', 'href="../contact/index.html?topic=audit"')
            open(dst, "w", encoding="utf-8").write(js)
        else:
            shutil.copy2(src, dst)

# Sanity check: every relative href/src in the HTML points at a file that exists
missing = set()
for dirpath, dirs, files in os.walk(OUT):
    for name in files:
        if not name.endswith(".html"):
            continue
        p = os.path.join(dirpath, name)
        for m in re.finditer(r'(?:href|src|action)="([^"#?]+)', open(p, encoding="utf-8").read()):
            v = m.group(1)
            if re.match(r"[a-z]+:|//", v) or v.startswith("#"):
                continue
            if not os.path.exists(os.path.normpath(os.path.join(dirpath, v))):
                missing.add((os.path.relpath(p, OUT), v))
print("Exported to", OUT)
print("Missing targets:", sorted(missing) if missing else "none")
