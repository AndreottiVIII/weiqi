"""Biglietto di auguri in stile tappeto Nichols, con il QR del benvenuto in mezzo.

Fonte: i disegni di img/orn (generati da tools/ornamenti), il QR di stampa/qr-benvenuto.svg (tools/qr.py).
Metodo: scrive un HTML per ogni bozza in stampa/bozze-biglietto/ e lo fotografa con Edge senza finestra
(300 dpi, formato A5); fa anche un'anteprima larga 375 px da guardare sul telefono.
Uso: python tools/biglietto.py [A B C]  (senza argomenti fa tutte le bozze; con --pdf fa anche il PDF)
"""
import math, os, subprocess, sys, tempfile
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'stampa', 'bozze-biglietto')
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
os.makedirs(OUT, exist_ok=True)

TESTO = {
    'titolo1': 'Buon compleanno,',
    'nome': 'Giulia!',
    'riga': 'Il goban è nella scatola. Qui c’è chi ti insegna a usarlo.',
    'didascalia': 'davidecaniatti.com/weiqi',
    'passi': ['Inquadra il codice con la fotocamera', 'Scrivi il tuo nome e la password',
              'Condividi › Aggiungi alla schermata Home'],
    'firma': 'Davide',
}

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Marcellus&family=Alegreya+Sans:ital,wght@0,400;0,500;0,700;1,400&display=block" rel="stylesheet">'
         '<link href="https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@700&text=%E5%9C%8D%E6%A3%8B&display=block" rel="stylesheet">')

def qr_svg():
    s = open(os.path.join(ROOT, 'stampa', 'qr-benvenuto.svg'), encoding='utf-8').read()
    s = s[s.index('<svg'):]
    return s.replace('width="410" height="410"', 'viewBox="0 0 410 410" width="100%" height="100%"', 1)

def orn(name):
    return '../../img/orn/' + name + '.svg'

def greca(col, bg, size):
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'><rect width='16' height='16' fill='{bg}'/>"
           f"<path d='M0 14 H13 V2 H4 V10 H9 V6' fill='none' stroke='{col}' stroke-width='1.7' stroke-linecap='square'/></svg>")
    return 'url("data:image/svg+xml,' + svg.replace('#', '%23').replace('<', '%3C').replace('>', '%3E') + f'") repeat 0 0 / {size}mm {size}mm'

def lobi(n, r, amp, cx=50, cy=50, pts=720):
    """Contorno a lobi (medaglione), in coordinate 0-100."""
    p = []
    for i in range(pts + 1):
        t = 2 * math.pi * i / pts
        rr = r * (1 + amp * abs(math.cos(n * t / 2)) ** 0.6 - amp)
        p.append(f'{cx + rr * math.cos(t):.2f},{cy + rr * math.sin(t):.2f}')
    return 'M' + ' L'.join(p) + ' Z'

def ottagono(r, cx=50, cy=50):
    return 'M' + ' L'.join(f'{cx + r * math.cos(math.pi / 8 + k * math.pi / 4):.2f},{cy + r * math.sin(math.pi / 8 + k * math.pi / 4):.2f}' for k in range(8)) + ' Z'

BASE = """
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #fff; }
.card { position: relative; overflow: hidden; font-family: 'Alegreya Sans', sans-serif; }
.abs { position: absolute; }
.col { position: absolute; display: flex; flex-direction: column; align-items: center; text-align: center; }
.seal { font-family: 'Noto Serif SC', serif; font-weight: 700; color: #F7E6CC; background: #B8361F; line-height: 1; display: inline-flex; flex-direction: column; align-items: center; justify-content: center; outline: .35mm solid #F7E6CC; outline-offset: -1.2mm; }
.tit { font-family: 'Marcellus', serif; line-height: 1.02; }
.qrbox { background: #F7E6CC; padding: 2.4mm; }
.passi { list-style: none; counter-reset: p; }
.passi li { counter-increment: p; display: flex; align-items: baseline; gap: 1.8mm; }
.passi li::before { content: counter(p); font-family: 'Marcellus', serif; display: inline-flex; align-items: center; justify-content: center; width: 4mm; height: 4mm; border-radius: 50%; font-size: 7.5pt; flex: none; }
.pw { display: flex; align-items: flex-end; gap: 2mm; font-size: 8pt; letter-spacing: .12em; text-transform: uppercase; }
.pw i { display: block; border-bottom: .3mm dotted currentColor; height: 4mm; }
.firma { font-family: 'Marcellus', serif; }
.fr { position: absolute; }
"""

def page(css, body, land=False):
    size = 'A5 landscape' if land else 'A5'
    return (f'<!doctype html><html lang="it"><head><meta charset="utf-8">{FONTS}<style>@page {{ size: {size}; margin: 0; }}'
            f'{BASE}{css}</style></head><body>{body}</body></html>')

def passi_html():
    return '<ol class="passi">' + ''.join(f'<li>{p}</li>' for p in TESTO['passi']) + '</ol>'

# ---------- A · blu, medaglione al centro, bordo pieno ----------
def bozza_a(drago=False):
    W, H = 148, 210
    band = []
    # fregio nella seconda fascia (7-21 mm), simmetrico come nei tappeti:
    # in alto e in basso gli animali, ai lati piante e oggetti (un disegno per famiglia, il più quadrato)
    animali = ['gru-3', 'fenice-5', 'carpa-2', 'drago-6', 'pipistrello-2', 'farfalla-1', 'uccello-3']
    lati = ['loto-1', 'crisantemo-5', 'pino-2', 'bambu-4', 'vaso-2', 'nuvola-4', 'antichita-5', 'incensiere-2', 'pruno-5', 'roccia-2', 'onda-2']
    xs = list(range(30, W - 22, 15))
    ys = list(range(32, H - 24, 15))
    for i, x in enumerate(xs):
        nome = animali[i % len(animali)]
        for y in (8, H - 20):
            band.append(f'<img class="abs" src="{orn(nome)}" style="left:{x - 6}mm;top:{y}mm;width:12mm;height:12mm;object-fit:contain">')
    for i, y in enumerate(ys):
        nome = lati[i % len(lati)]
        for x in (8, W - 20):
            band.append(f'<img class="abs" src="{orn(nome)}" style="left:{x}mm;top:{y - 6}mm;width:12mm;height:12mm;object-fit:contain">')
    for (x, y) in ((7, 7), (W - 21, 7), (7, H - 21), (W - 21, H - 21)):
        band.append(f'<img class="abs" src="{orn("peonia-2")}" style="left:{x}mm;top:{y}mm;width:14mm;height:14mm;object-fit:contain">')
    css = f"""
.card {{ width: {W}mm; height: {H}mm; background: {greca('#E2B05C', '#0F1A30', 5)}; }}
.b2 {{ position: absolute; inset: 7mm; background: #1B2B4F; border: .5mm solid #E2B05C; }}
.field {{ position: absolute; inset: 21mm; background: #14213D; border: .6mm solid #E2B05C; outline: .25mm solid #E2B05C; outline-offset: -1.6mm; overflow: hidden; }}
.field::before {{ content: ''; position: absolute; inset: 0; background: url(../../img/intaglio.svg) repeat 0 0 / 34mm 34mm; opacity: .07; }}
.med {{ position: absolute; left: 50%; transform: translateX(-50%); }}
"""
    fx, fy, fw, fh = 21, 21, W - 42, H - 42
    corner = ''.join(f'<img class="abs" src="{orn("pruno-1")}" style="left:{x}mm;top:{y}mm;width:22mm;height:22mm;object-fit:contain;transform:rotate({r}deg)">'
                     for (x, y, r) in ((-3, -3, 0), (fw - 19, -3, 90)))
    body = f"""<div class="card"><div class="b2"></div>{''.join(band)}
<div class="field">{corner}
 {f'<img class="med" src="{orn(chr(100) + "rago-1")}" style="top:4mm;width:58mm;height:37mm;object-fit:contain">' if drago else ''}
 <div class="col" style="left:0;right:0;top:{40 if drago else 9}mm;color:#E2B05C">
  {'' if drago else '<span class="seal" style="width:9mm;height:9mm;font-size:9pt">圍<br>棋</span>'}
  <p class="tit" style="font-size:15pt;margin-top:{0 if drago else 4}mm">{TESTO['titolo1']}</p>
  <p class="tit" style="font-size:30pt">{TESTO['nome']}</p>
  {'' if drago else f'<p style="font-size:8.6pt;color:#F5EBD9;opacity:.85;margin-top:1.5mm;max-width:80mm">{TESTO["riga"]}</p>'}
 </div>
 <svg class="med" viewBox="0 0 100 100" style="top:{61 if drago else 52}mm;width:{66 if drago else 80}mm;height:{66 if drago else 80}mm"><path d="{lobi(12, 49, .07)}" fill="#1B2B4F" stroke="#E2B05C" stroke-width=".8"/><path d="{lobi(12, 45, .07)}" fill="none" stroke="#E2B05C" stroke-width=".35"/></svg>
 <div class="med qrbox" style="top:{77 if drago else 73}mm;width:{34 if drago else 38}mm;height:{34 if drago else 38}mm">{qr_svg()}</div>
 <div class="col" style="left:0;right:0;top:{130 if drago else 134}mm;color:#E2B05C"><p style="font-size:9pt;letter-spacing:.04em">{TESTO['didascalia']}</p></div>
 <div class="abs" style="left:11mm;right:11mm;top:141mm;color:#F5EBD9;font-size:8.2pt;line-height:1.45">{passi_html()}</div>
 <div class="abs pw" style="left:11mm;width:52mm;bottom:5mm;color:#AEB7CF">password<i style="flex:1"></i></div>
 <p class="abs firma" style="right:11mm;bottom:4mm;color:#E2B05C;font-size:13pt">{TESTO['firma']}</p>
</div></div>"""
    css += '.passi li::before { background: #E2B05C; color: #14213D; }'
    return page(css, body), (W, H)

# ---------- B · melanzana, tappeto con le frange, drago in alto ----------
def bozza_b():
    W, H = 148, 210
    x0, y0, x1, y1 = 14, 17, W - 14, H - 17
    fr = []
    for i in range(int((x1 - x0 - 2) / 1.6) + 1):
        x = x0 + 1 + i * 1.6
        fr.append(f'<span class="fr" style="left:{x}mm;top:{y0 - 9}mm;width:.55mm;height:9mm;background:#D9C9B0;border-radius:.3mm"></span>')
        fr.append(f'<span class="fr" style="left:{x}mm;top:{y1}mm;width:.55mm;height:9mm;background:#D9C9B0;border-radius:.3mm"></span>')
    rw, rh = x1 - x0, y1 - y0
    css = f"""
.card {{ width: {W}mm; height: {H}mm; background: #fff; }}
.rug {{ position: absolute; left: {x0}mm; top: {y0}mm; width: {rw}mm; height: {rh}mm; background: {greca('#86BBA2', '#4A2842', 4.5)}; }}
.in {{ position: absolute; inset: 7mm; background: #6A3F5E; }}
.field {{ position: absolute; inset: 9mm; background: #3A1E33; border: .45mm solid #E9A774; overflow: hidden; }}
.field::before {{ content: ''; position: absolute; inset: 0; background: url(../../img/intaglio.svg) repeat 0 0 / 30mm 30mm; opacity: .08; }}
.med {{ position: absolute; left: 50%; transform: translateX(-50%); }}
"""
    fw = rw - 18
    fh = rh - 18
    corner = ''.join(f'<img class="abs" src="{orn("farfalla-2")}" style="left:{x}mm;top:{y}mm;width:15mm;height:13mm;object-fit:contain;transform:rotate({r}deg)">'
                     for (x, y, r) in ((2, 2, -20), (fw - 17, 2, 20)))
    body = f"""<div class="card">{''.join(fr)}<div class="rug"><div class="in"></div>
<div class="field">{corner}
 <img class="med" src="{orn('drago-1')}" style="top:2mm;width:58mm;height:39mm;object-fit:contain">
 <div class="col" style="left:0;right:0;top:40mm;color:#E9A774">
  <p class="tit" style="font-size:14pt">{TESTO['titolo1']}</p>
  <p class="tit" style="font-size:28pt">{TESTO['nome']}</p>
 </div>
 <svg class="med" viewBox="0 0 100 100" style="top:58mm;width:64mm;height:64mm"><path d="{ottagono(49)}" fill="#4A2842" stroke="#86BBA2" stroke-width="1"/><path d="{ottagono(45.5)}" fill="none" stroke="#86BBA2" stroke-width=".4"/></svg>
 <div class="med qrbox" style="top:72mm;width:36mm;height:36mm">{qr_svg()}</div>
 <div class="col" style="left:0;right:0;top:124mm;color:#86BBA2"><p style="font-size:8.6pt;letter-spacing:.04em">{TESTO['didascalia']}</p></div>
 <div class="abs" style="left:9mm;right:9mm;top:130mm;color:#E9DCE4;font-size:7.8pt;line-height:1.4">{passi_html()}</div>
 <div class="abs pw" style="left:9mm;width:44mm;bottom:5mm;color:#CDB5C4;font-size:7pt">password<i style="flex:1"></i></div>
 <p class="abs firma" style="right:9mm;bottom:3.5mm;color:#E9A774;font-size:12pt">{TESTO['firma']}</p>
</div></div></div>"""
    css += '.passi li::before { background: #86BBA2; color: #3A1E33; }'
    return page(css, body), (W, H)

# ---------- C · giada, orizzontale, due vasi ai lati ----------
def bozza_c():
    W, H = 210, 148
    x0, y0, x1, y1 = 15, 9, W - 15, H - 9
    fr = []
    for i in range(int((y1 - y0 - 2) / 1.6) + 1):
        y = y0 + 1 + i * 1.6
        fr.append(f'<span class="fr" style="left:{x0 - 9}mm;top:{y}mm;width:9mm;height:.55mm;background:#D9C9B0;border-radius:.3mm"></span>')
        fr.append(f'<span class="fr" style="left:{x1}mm;top:{y}mm;width:9mm;height:.55mm;background:#D9C9B0;border-radius:.3mm"></span>')
    rw, rh = x1 - x0, y1 - y0
    css = f"""
.card {{ width: {W}mm; height: {H}mm; background: #fff; }}
.rug {{ position: absolute; left: {x0}mm; top: {y0}mm; width: {rw}mm; height: {rh}mm; background: {greca('#E9A774', '#1F4E49', 4.5)}; }}
.in {{ position: absolute; inset: 6.5mm; background: #2F6A62; }}
.field {{ position: absolute; inset: 8.5mm; background: #173F3B; border: .45mm solid #E9A774; overflow: hidden; }}
.field::before {{ content: ''; position: absolute; inset: 0; background: url(../../img/intaglio.svg) repeat 0 0 / 30mm 30mm; opacity: .08; }}
.med {{ position: absolute; left: 50%; transform: translateX(-50%); }}
"""
    fw, fh = rw - 17, rh - 17
    body = f"""<div class="card">{''.join(fr)}<div class="rug"><div class="in"></div>
<div class="field">
 <img class="abs" src="{orn('vaso-1')}" style="left:5mm;top:9mm;width:38mm;height:84mm;object-fit:contain">
 <img class="abs" src="{orn('vaso-1')}" style="right:5mm;top:9mm;width:38mm;height:84mm;object-fit:contain;transform:scaleX(-1)">
 <img class="abs" src="{orn('nuvola-3')}" style="left:50%;top:1.5mm;width:18mm;height:7.5mm;object-fit:contain;transform:translateX(-50%)">
 <div class="col" style="left:0;right:0;top:10.5mm;color:#E9A774">
  <p class="tit" style="font-size:12pt">{TESTO['titolo1']}</p>
  <p class="tit" style="font-size:24pt">{TESTO['nome']}</p>
 </div>
 <svg class="med" viewBox="0 0 100 100" style="top:30mm;width:56mm;height:56mm"><path d="{lobi(10, 49, .08)}" fill="#1F4E49" stroke="#E9A774" stroke-width=".9"/><path d="{lobi(10, 45, .08)}" fill="none" stroke="#E9A774" stroke-width=".35"/></svg>
 <div class="med qrbox" style="top:41mm;width:34mm;height:34mm">{qr_svg()}</div>
 <div class="col" style="left:0;right:0;top:87.5mm;color:#A9C9BF"><p style="font-size:8pt;letter-spacing:.04em">{TESTO['didascalia']}</p></div>
 <div class="abs" style="left:46mm;right:46mm;top:94mm;color:#E8F0EC;font-size:7.2pt;line-height:1.35">{passi_html()}</div>
 <div class="abs pw" style="left:6mm;width:38mm;bottom:4mm;color:#A9C9BF;font-size:6.8pt">password<i style="flex:1"></i></div>
 <p class="abs firma" style="right:7mm;bottom:3mm;color:#E9A774;font-size:12pt">{TESTO['firma']}</p>
</div></div></div>"""
    css += '.passi li::before { background: #E9A774; color: #173F3B; }'
    return page(css, body, land=True), (W, H)

BOZZE = {'A': bozza_a, 'B': bozza_b, 'C': bozza_c, 'D': lambda: bozza_a(drago=True)}

def fotografa(html_path, png_path, mm, scale=300 / 96):
    w, h = round(mm[0] / 25.4 * 96), round(mm[1] / 25.4 * 96)
    prof = tempfile.mkdtemp(prefix='edge-biglietto-')
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={prof}',
                    f'--force-device-scale-factor={scale}', f'--window-size={w},{h}', '--virtual-time-budget=8000',
                    f'--screenshot={png_path}', 'file:///' + html_path.replace('\\', '/')], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)

def pdf(html_path, pdf_path):
    prof = tempfile.mkdtemp(prefix='edge-biglietto-')
    subprocess.run([EDGE, '--headless=new', '--disable-gpu', f'--user-data-dir={prof}', '--virtual-time-budget=8000',
                    '--no-pdf-header-footer', f'--print-to-pdf={pdf_path}', 'file:///' + html_path.replace('\\', '/')],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)

if __name__ == '__main__':
    scelte = [a for a in sys.argv[1:] if a in BOZZE] or list(BOZZE)
    for k in scelte:
        html, mm = BOZZE[k]()
        hp = os.path.join(OUT, f'biglietto-{k}.html')
        open(hp, 'w', encoding='utf-8').write(html)
        png = os.path.join(OUT, f'biglietto-{k}.png')
        fotografa(hp, png, mm)
        im = Image.open(png)
        im.convert('RGB').resize((375, round(375 * im.height / im.width)), Image.LANCZOS).save(os.path.join(OUT, f'anteprima-{k}.png'))
        if '--pdf' in sys.argv:
            pdf(hp, os.path.join(OUT, f'biglietto-{k}.pdf'))
        print(k, im.size)
