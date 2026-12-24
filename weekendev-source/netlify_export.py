#!/usr/bin/env python3
"""Package the built site for Netlify (drag-and-drop deploys).

Copies weekendev/ to Client Websites/weekendev-netlify/ without the notes and Mac files
that shouldn't be public. Keeps _redirects, _headers and the Netlify Forms markup.
Usage (after build.py):
    python3 weekendev-source/netlify_export.py
Then drag the weekendev-netlify folder onto Netlify (Deploys tab).
"""
import os, shutil

SRC = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(SRC), "weekendev")
OUT = os.path.join(os.path.dirname(SRC), "weekendev-netlify")
SKIP = {"README.md", ".DS_Store"}

for need in ("_redirects", "_headers", "index.html", "404.html", "thank-you/index.html"):
    assert os.path.exists(os.path.join(SITE, need)), "missing " + need
form = open(os.path.join(SITE, "contact", "index.html"), encoding="utf-8").read()
assert 'data-netlify="true"' in form and 'name="form-name" value="contact"' in form, "contact form lost its Netlify markup"

if os.path.exists(OUT):
    shutil.rmtree(OUT)
shutil.copytree(SITE, OUT, ignore=lambda d, names: [n for n in names if n in SKIP])
count = sum(len(f) for _, _, f in os.walk(OUT))
print(f"{count} files -> {OUT}")
