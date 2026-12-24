# Weekendev

Plain static HTML/CSS/JS site. Page output lives in `weekendev/`. Python source lives in `weekendev-source/`.

For page changes, edit `weekendev-source/pages/*.html` or `weekendev-source/build.py`. Hand-edit `weekendev/assets`, `weekendev/_headers`, `weekendev/_redirects`, `weekendev/robots.txt`, and `weekendev/llms.txt` directly.

Run `python3 weekendev-source/build.py` before committing so the committed output matches the source. Netlify also runs that build on deploy.

`weekendev-source/netlify_export.py` and `weekendev-source/cpanel/` are legacy manual-deploy paths.

`main` is production. Netlify auto-deploys `main` to [weekendev.com](https://weekendev.com).

All changes go to `staging` first and are previewed at the Netlify branch deploy before merging to `main`.

The contact form uses Netlify Forms.
