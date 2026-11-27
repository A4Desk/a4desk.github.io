import re, sys
from pathlib import Path

root = Path(".")
BASE = "https://a4desk.github.io/"
if not (root/"index.html").exists() or not (root/"en.html").exists() or (root/"ru.html").exists():
    sys.exit("Нужны index.html и en.html, а ru.html быть не должно. Скрипт уже запускали?")

(root/"index.html").rename(root/"ru.html")
(root/"en.html").rename(root/"index.html")

(root/"en.html").write_text(
    '<!DOCTYPE html>\n<html lang="en"><head><meta charset="UTF-8">'
    '<meta http-equiv="refresh" content="0; url=./">'
    f'<link rel="canonical" href="{BASE}"><title>Alpha Four Desk</title></head>'
    '<body><a href="./">Alpha Four Desk</a></body></html>\n', encoding="utf-8")

langs = {"index": ("en", ""), "ru": ("ru", "ru.html"), "uk": ("uk", "uk.html"),
         "de": ("de", "de.html"), "es": ("es", "es.html"), "pt": ("pt", "pt.html")}
alt = "".join(f'  <link rel="alternate" hreflang="{c}" href="{BASE}{p}">\n' for c, p in langs.values())
alt += f'  <link rel="alternate" hreflang="x-default" href="{BASE}">\n'

def menu(text, label, href):
    return re.sub(r'(<a\b[^>]*?\bhref=")[^"]*("[^>]*>\s*' + label + r'\s*</a>)',
                  lambda m: m.group(1) + href + m.group(2), text)

for f in root.glob("*.html"):
    if f.name == "en.html":
        continue
    t = f.read_text(encoding="utf-8")
    t = menu(t, "Русский", "ru.html")
    t = menu(t, "English", "./")
    if f.stem in langs:
        page = BASE + langs[f.stem][1]
        t = re.sub(r'\s*<link rel="canonical"[^>]*>', "", t)
        t = re.sub(r'\s*<link rel="alternate" hreflang[^>]*>', "", t)
        t = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + page + m.group(2), t)
        t = t.replace("</head>", f'  <link rel="canonical" href="{page}">\n{alt}</head>', 1)
    f.write_text(t, encoding="utf-8")

print("Готово. Проверьте ссылки на index.html / en.html:")
for f in root.glob("*.*"):
    if f.suffix in (".html", ".js", ".xml"):
        for i, line in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if re.search(r'index\.html|en\.html|navigator\.language|localStorage', line):
                print(f"{f.name}:{i}: {line.strip()[:120]}")