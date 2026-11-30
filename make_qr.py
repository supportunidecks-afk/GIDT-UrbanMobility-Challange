"""Make printable QR posters (PNG) for LisGo stops.

Usage:
  pip install qrcode pillow
  python make_qr.py https://<user>.github.io/lisgo 805 920 3802

Each stop code is a Carris stop id from data/network.json (stops[].id).
Writes qr-<code>.png next to this script.
"""
import json, os, sys
import qrcode
from PIL import Image, ImageDraw, ImageFont

base = sys.argv[1].rstrip('/')
codes = sys.argv[2:]
here = os.path.dirname(os.path.abspath(__file__))
net = json.load(open(os.path.join(here, 'data', 'network.json'), encoding='utf-8'))
stops = {s['id']: s for s in net['stops']}

def font(size):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/Library/Fonts/Arial Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf']:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()

for code in codes:
    s = stops.get(code)
    if not s:
        print('unknown stop code', code); continue
    url = f'{base}/?stop={code}'
    qr = qrcode.QRCode(border=2, box_size=18, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(url); qr.make()
    img = qr.make_image(fill_color='#141414', back_color='white').convert('RGB')
    W = 1240; H = 1754  # A5-ish portrait at 150 dpi
    poster = Image.new('RGB', (W, H), '#FFD500')
    d = ImageDraw.Draw(poster)
    d.text((80, 90), 'LisGo', fill='#141414', font=font(70))
    d.text((80, 220), 'O autocarro não veio?', fill='#141414', font=font(78))
    d.text((80, 320), 'Demasiado cheio? Sentiste-te inseguro/a?', fill='#141414', font=font(44))
    d.text((80, 390), 'Diz-nos em 2 toques. Anónimo, sem app.', fill='#141414', font=font(44))
    q = img.resize((820, 820))
    poster.paste(q, ((W - 820) // 2, 500))
    d.text((80, 1380), s['n'], fill='#141414', font=font(64))
    d.text((80, 1470), f"Paragem Carris {code} · {', '.join(s['l'][:8])}", fill='#141414', font=font(36))
    d.text((80, 1600), 'Projeto de estudantes · Instituto Superior Técnico', fill='#141414', font=font(30))
    out = os.path.join(here, f'qr-{code}.png'); poster.save(out); print('wrote', out, url)
