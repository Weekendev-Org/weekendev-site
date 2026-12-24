#!/usr/bin/env python3
"""Package the built site for cPanel / Apache hosting.

Copies weekendev/ into an upload folder and a zip, minus Netlify-only and note files, and:
  - adds .htaccess (HTTPS, non-www, 404 page, old-URL redirect, caching, compression)
  - adds contact/send.php and points the contact form at it (replaces Netlify Forms)
  - stamps style.css and main.js links with ?v=<date> so browsers fetch new versions
Usage:
    python3 weekendev-source/cpanel_export.py            # -> Client Websites/weekendev-cpanel-<date>/ and .zip
"""
import datetime, os, re, shutil, subprocess, sys

SRC = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(os.path.dirname(SRC), "weekendev")
STAMP = datetime.date.today().strftime("%Y%m%d")
NAME = "weekendev-cpanel-" + datetime.date.today().isoformat()
OUT = os.path.join(os.path.dirname(SRC), NAME)
SKIP = {"README.md", "_redirects", ".DS_Store"}

if os.path.exists(OUT):
    shutil.rmtree(OUT)
shutil.copytree(SITE, OUT, ignore=lambda d, names: [n for n in names if n in SKIP])
shutil.copy(os.path.join(SRC, "cpanel", "htaccess"), os.path.join(OUT, ".htaccess"))
shutil.copy(os.path.join(SRC, "cpanel", "send.php"), os.path.join(OUT, "contact", "send.php"))

pages = 0
for root, _, files in os.walk(OUT):
    for f in files:
        if not f.endswith(".html"):
            continue
        p = os.path.join(root, f)
        s = open(p, encoding="utf-8").read()
        s = s.replace('href="/assets/css/style.css"', f'href="/assets/css/style.css?v={STAMP}"')
        s = s.replace('src="/assets/js/main.js"', f'src="/assets/js/main.js?v={STAMP}"')
        s = s.replace('src="/assets/js/quiz.js"', f'src="/assets/js/quiz.js?v={STAMP}"')
        if "data-contact-form" in s:
            s, n = re.subn(r'<form class="form" name="contact" method="POST" action="/thank-you/" data-netlify="true" netlify-honeypot="company_url"',
                           '<form class="form" name="contact" method="POST" action="/contact/send.php"', s)
            assert n == 1, "contact form markup changed: update cpanel_export.py"
            s = s.replace('<input type="hidden" name="form-name" value="contact">\n      ', "")
        open(p, "w", encoding="utf-8").write(s)
        pages += 1

left = subprocess.run(["grep", "-rl", "netlify", OUT], capture_output=True, text=True).stdout.strip()
assert not left, "Netlify references left in: " + left

zip_path = OUT + ".zip"
if os.path.exists(zip_path):
    os.remove(zip_path)
subprocess.run(["zip", "-qrX", zip_path, "."], cwd=OUT, check=True)
print(f"{pages} pages -> {OUT}\nzip: {zip_path} ({os.path.getsize(zip_path)//1024} KB)")
