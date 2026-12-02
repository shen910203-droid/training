# Training 打包腳本：把 source/src 的原始碼組成單一 index.html（GitHub Pages 版），輸出到 repo 根目錄。
# 用法（在 repo 根目錄）：python source/src/build.py
# 另外會輸出 source/dist/index.html（不含 service worker、不含雲端同步的試用版），不進 git。
import json, sys, os, shutil, hashlib
SRC = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SRC)
from exdata import EX, EQUIP, TEMPLATES, FOODS, OLD_TEMPLATES
from rx import RX, WARN
REPO = os.path.dirname(os.path.dirname(SRC))          # repo 根目錄 = GitHub Pages 網站根目錄
DIST = os.path.join(REPO, 'source', 'dist')
def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8', newline='\n').write(s)

eqname = {q[0]: q[1] for q in EQUIP}
ex = []
for (i, name, day, eq, load, pri, sec, t, img, cues) in EX:
    mach = eqname[eq[0]] if eq else '自體重'
    if eq and eq[0] in ('dumbbell', 'barbell') and len(eq) > 1: mach = eqname[eq[0]] + '＋' + eqname[eq[1]]
    ex.append(dict(id=i, name=name, day=day, eq=eq, load=load, pri=pri, sec=sec, t=t, img=img, cues=cues, mach=mach, warn=WARN[i]))
ids = {e['id'] for e in ex}
for d, slots in TEMPLATES.items():
    for s in slots:
        for x in s['ids']: assert x in ids, x
imgmap = json.loads(rd(os.path.join(SRC, 'imgmap.json')))
for k, fs in imgmap.items():
    for f in fs: assert os.path.exists(os.path.join(REPO, f)), 'missing image ' + f
data = dict(ex=ex, equip=[dict(id=q[0], name=q[1], desc=q[2], cat=q[3], img=q[4]) for q in EQUIP], templates=TEMPLATES, oldTemplates=OLD_TEMPLATES,
            rx={k: list(v) for k, v in RX.items()}, foods=FOODS, imgmap=imgmap)
body = json.loads(rd(os.path.join(SRC, 'body.json')))
FONTS = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Barlow+Condensed:wght@500;600;700&display=swap">'
inner = ('<style>' + rd(os.path.join(SRC, 'style.css')) + '</style>\n<div id="app"></div><nav id="nav" aria-label="主選單"></nav><div id="timer" hidden></div><div id="layer"></div><div id="toast" aria-live="polite"></div>\n'
         '<script>const DATA=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';const BODY=' + json.dumps(body, separators=(',', ':')) + ';</script>\n'
         '<script>' + rd(os.path.join(SRC, 'core.js')) + '</script>\n<script>' + rd(os.path.join(SRC, 'sync.js')) + '</script>\n<script>' + rd(os.path.join(SRC, 'ui.js')) + '</script>\n')

# 試用版（Claude artifact 用）：圖片用相對路徑 img/，需要跟 img 資料夾放一起
os.makedirs(DIST, exist_ok=True)
wr(os.path.join(DIST, 'index.html'), '<title>Training</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n' + FONTS + '\n' + inner)

# GitHub Pages 版（正式）
head = ('<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<title>Training</title><meta name="theme-color" content="#0c0e0f"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="apple-mobile-web-app-title" content="Training">'
        '<link rel="apple-touch-icon" href="icon-180.png"><link rel="manifest" href="manifest.json">' + FONTS +
        '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}img{max-width:100%}[hidden]{display:none!important}</style></head><body>')
wr(os.path.join(REPO, 'index.html'), head + '<script>window.APP_MODE="pages";</script>' + inner + '</body></html>')
manifest = {"name": "Training", "short_name": "Training", "start_url": ".", "display": "standalone", "background_color": "#0c0e0f", "theme_color": "#0c0e0f",
            "icons": [{"src": "icon-512.png", "sizes": "512x512", "type": "image/png"}, {"src": "icon-180.png", "sizes": "180x180", "type": "image/png"}]}
wr(os.path.join(REPO, 'manifest.json'), json.dumps(manifest, ensure_ascii=False))
assert os.path.exists(os.path.join(REPO, 'lib', 'zxing.min.js')), 'lib/zxing.min.js 不見了（@zxing/library 0.21.3 UMD）'
imgs = sorted('img/' + f for f in os.listdir(os.path.join(REPO, 'img')))
hsh = hashlib.sha1()
for f in ['index.html', 'manifest.json'] + imgs: hsh.update(open(os.path.join(REPO, f), 'rb').read())
ver = hsh.hexdigest()[:10]
wr(os.path.join(REPO, 'sw.js'), rd(os.path.join(SRC, 'sw.js')).replace('__VER__', ver).replace('__IMGS__', json.dumps(imgs)))
print('sw version', ver)
print('ok', os.path.getsize(os.path.join(REPO, 'index.html')), 'bytes')
