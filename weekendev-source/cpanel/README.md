# Hosting Weekendev on cPanel

Build the upload package (after any `build.py` change):

```bash
python3 weekendev-source/cpanel_export.py
```

This makes `weekendev-cpanel-<date>.zip` (and a matching folder) in `Client Websites/`.

## Upload

1. cPanel → **File Manager** → `public_html`. Back up or remove the old WordPress files first (keep `.well-known` and `cgi-bin`).
2. **Upload** the zip, then right-click it → **Extract** into `public_html`. Delete the zip afterwards.
3. Turn on **Show Hidden Files** (Settings, top right) and check `.htaccess` is there.
4. cPanel → **SSL/TLS Status** → **Run AutoSSL**, so `https://weekendev.com` works. The `.htaccess` sends all visitors to https.
5. cPanel → **Email Accounts**: create `hello@weekendev.com` (or a forwarder to your inbox). Contact form messages go there. To use another address, edit `TO_EMAIL` at the top of `public_html/contact/send.php`.
6. Send yourself a test message from `/contact/`. If it lands in spam, mark it "not spam". Every message is also saved to `weekendev-contact-messages.log` in your home folder (above `public_html`).

## What the package adds

- `.htaccess`: https + non-www redirects, 404 page, 301 for the retired keyword-tools post, gzip, browser caching, security headers, no directory listings.
- `contact/send.php`: emails form submissions (replaces Netlify Forms) with a spam trap and a log backup.
- `?v=<date>` on `style.css`, `main.js` and `quiz.js`, so visitors get fresh files after each upload.
- Leaves out `README.md`, `_redirects` and `.DS_Store`.
