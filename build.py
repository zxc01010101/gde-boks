# Сборка сайта «Где бокс».
# Берёт src/app.html, встраивает библиотеки (fflate, ZXing) и таблицу src/data.json
# и кладёт готовый сайт в корень репозитория — его и отдаёт GitHub Pages.
#
#   python3 build.py                 — пересобрать из src/data.json
#   python3 build.py новая.xlsx      — сначала обновить src/data.json из xlsx (нужен openpyxl)
import json, pathlib, shutil, subprocess, sys
root = pathlib.Path(__file__).parent
s = root / 'src'

if len(sys.argv) > 1:
    import openpyxl
    xl = pathlib.Path(sys.argv[1])
    wb = openpyxl.load_workbook(xl, data_only=True)
    txt = lambda v: '' if v is None else str(v)
    def find(ws, name):
        rows = [[txt(c) for c in r] for r in ws.iter_rows(values_only=True)]
        hi = next(i for i, r in enumerate(rows) if any(c.strip().lower() == name for c in r))
        return [c.strip().lower() for c in rows[hi]], rows[hi + 1:]
    hdr, body = find(wb['Боксы'], 'номер бокса')
    ci, di, ii = (hdr.index(n) if n in hdr else None for n in ('номер бокса', 'отдел', 'информация'))
    rows = [[r[ci].strip(), r[di].strip() if di is not None else '', r[ii] if ii is not None else ''] for r in body if r[ci].strip()]
    depts = []
    if 'Отделы' in wb.sheetnames:
        h2, b2 = find(wb['Отделы'], 'отдел')
        a = h2.index('отдел')
        b = next((i for i, h in enumerate(h2) if h.startswith('количество')), None)
        c = next((i for i, h in enumerate(h2) if h.startswith('активн')), None)
        depts = [[r[a].strip(), r[b] if b is not None else '', r[c] if c is not None else ''] for r in b2 if r[a].strip()]
    import datetime
    (s / 'data.json').write_text(json.dumps({'source': xl.name, 'loaded': datetime.date.today().strftime('%d.%m.%Y'),
                                             'rows': rows, 'depts': depts}, ensure_ascii=False, separators=(',', ':')))
    print('таблица:', len(rows), 'строк из', xl.name)

html = (s / 'app.html').read_text()
# шрифты встраиваются в страницу, чтобы выглядело одинаково на всех телефонах и без интернета
import base64
LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+2074,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD'
CYRR = 'U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116'
faces = []
def face(fam, w, f, rng):
    b64 = base64.b64encode((s / 'fonts' / f).read_bytes()).decode()
    faces.append("@font-face{font-family:'%s';font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2');unicode-range:%s}" % (fam, w, b64, rng))
for w in (400, 500, 600, 700):
    face('Inter', w, 'inter-latin-%d-normal.woff2' % w, LAT)
    face('Inter', w, 'inter-cyrillic-%d-normal.woff2' % w, CYRR)
for w in (500, 700):
    face('JetBrains Mono', w, 'jetbrains-mono-latin-%d-normal.woff2' % w, LAT)
face('JetBrains Mono', 600, 'jetbrains-mono-latin-700-normal.woff2', LAT)
assert html.count('/*FONTS*/') == 1
html = html.replace('/*FONTS*/', '\n'.join(faces))
for ph, f in [('/*FFLATE*/', 'fflate.umd.js'), ('/*ZXING*/', 'zxing.umd.min.js'), ('/*DATA*/', 'data.json')]:
    code = (s / f).read_text().replace('</script', '<\\/script')
    assert html.count(ph) == 1, ph
    html = html.replace(ph, code)
pwa = ('<link rel="manifest" href="manifest.webmanifest">\n<link rel="icon" href="icon-192.png">\n'
       '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n<script>window.PWA_SW="sw.js"</script>')
(root / 'index.html').write_text(html.replace('<!--PWA-->', pwa))
for f in ['manifest.webmanifest', 'sw.js']: shutil.copy(s / 'pwa' / f, root / f)
if not (root / 'icon-512.png').exists():
    subprocess.run(['node', str(root / 'icons.js'), str(s / 'pwa' / 'icon.svg'), str(root)], check=True)
print('готово: index.html', (root / 'index.html').stat().st_size // 1024, 'KB')
