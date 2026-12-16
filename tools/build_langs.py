"""Build /en/ and /ar/ static pages from the French root index.html.
Text of every data-t element is replaced from the page's own T dictionary, so Google
and AI crawlers read each language without running JavaScript."""
import re, json, subprocess, sys, html, os
SITE = sys.argv[1]
src = open(os.path.join(SITE, 'index.html'), encoding='utf-8').read()
m = re.search(r'const T = (\{.*?\n\});', src, re.S)
T = json.loads(subprocess.check_output(['node', '-e', 'const T=' + m.group(1) + ';process.stdout.write(JSON.stringify(T))']))
HEAD = {
 'en': dict(title="Riad Al-Qurtubi · Guest house in Tangier, Morocco", locale="en_US",
   desc="Riad Al-Qurtubi, a guest house in the heart of Tangier, Morocco. 8 rooms with private bathrooms, a 24-hour front desk, breakfast and a terrace. Book online.",
   og="Guest house in the heart of Tangier, Morocco"),
 'ar': dict(title="رياض القرطبي · دار ضيافة في طنجة", locale="ar_MA",
   desc="رياض القرطبي، دار ضيافة في قلب طنجة. 8 غرف بحمّام خاص، واستقبال مفتوح 24/24، وفطور، وتراس. احجزوا عبر الإنترنت.",
   og="دار ضيافة في قلب طنجة"),
}
ALT = {
 "Fontaine murale en zellige dans le salon du riad": ("Zellige tile wall fountain in the riad's lounge", "نافورة جدارية من الزليج في صالون الرياض"),
 "Chambre double avec tête de lit verte, vue sous un arc": ("Double room with a green headboard, seen through an arch", "غرفة مزدوجة بلوح سرير أخضر، من خلال قوس"),
 "Chambre double blanche avec tête de lit rouge et lustre": ("White double room with a red headboard and lantern", "غرفة مزدوجة بيضاء بلوح سرير أحمر وثريا"),
 "Terrasse ensoleillée avec vue sur la mer": ("Sunny terrace with a sea view", "تراس مشمس مطل على البحر"),
 "Salon sous les arcs sculptés": ("Lounge under carved arches", "صالون تحت أقواس منقوشة"),
 "Lit avec coussins à pompons": ("Bed with tasselled cushions", "سرير بوسائد بشراشيب"),
}
def one(s, old, new, n=1):
    assert s.count(old) == n, (old[:70], s.count(old)); return s.replace(old, new)
for lang in ('en', 'ar'):
    s, t, h = src, T[lang], HEAD[lang]
    def sub(mo):
        key = mo.group(2)
        assert key in t, key
        return mo.group(1) + html.escape(t[key], quote=False) + mo.group(3)
    s, n = re.subn(r'(<[a-z0-9]+[^>]*\bdata-t="([a-z0-9_]+)"[^>]*>)[^<]*(</)', sub, s)
    assert n >= 40, n
    dirr = 'rtl' if lang == 'ar' else 'ltr'
    s = one(s, '<html lang="fr" dir="ltr" data-page="fr">', f'<html lang="{lang}" dir="{dirr}" data-page="{lang}">')
    s = re.sub(r'<title>[^<]*</title>', '<title>' + html.escape(h['title']) + '</title>', s, 1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="' + html.escape(h['desc']) + '">', s, 1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="' + html.escape(h['title']) + '">', s, 1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="' + html.escape(h['og']) + '">', s, 1)
    s = one(s, '<meta property="og:url" content="https://riadalqurtubi.com/">', f'<meta property="og:url" content="https://riadalqurtubi.com/{lang}/">')
    s = one(s, '<link rel="canonical" href="https://riadalqurtubi.com/">', f'<link rel="canonical" href="https://riadalqurtubi.com/{lang}/">')
    s = one(s, '<meta property="og:locale" content="fr_MA">', f'<meta property="og:locale" content="{h["locale"]}">')
    for fr, (en, ar) in ALT.items():
        s = one(s, fr, en if lang == 'en' else ar)
    if lang == 'ar':
        s = re.sub(r'<body([^>]*)>', lambda mo: '<body' + (mo.group(1).replace('class="', 'class="ar ') if 'class="' in mo.group(1) else mo.group(1) + ' class="ar"') + '>', s, 1)
    os.makedirs(os.path.join(SITE, lang), exist_ok=True)
    open(os.path.join(SITE, lang, 'index.html'), 'w', encoding='utf-8').write(s)
    print(lang, 'replaced', n)
