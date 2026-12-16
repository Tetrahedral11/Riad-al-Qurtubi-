# Riad Al-Qurtubi

Static website for riadalqurtubi.com (French, English, Arabic).

- `index.html`: main site, in French (the language switcher on the page still works)
- `en/index.html`, `ar/index.html`: English and Arabic pages, generated from `index.html` with `python3 tools/build_langs.py .` after any text change
- `robots.txt`, `sitemap.xml`, `llms.txt`: for Google and AI search tools
- `help/index.html`: guest guide opened from the QR codes in the rooms
- `images/`: photos

No build step. On Vercel: Framework preset "Other", no build command, output directory = root.
