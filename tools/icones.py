"""Dessine les icônes de l'appli. Usage : python3 tools/icones.py (demande Google Chrome et Playwright)"""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
D = Path(__file__).resolve().parent.parent / 'appli' / 'icones'; D.mkdir(exist_ok=True)
# Trois touches blanches, deux noires, une touche jouée en vert citron. Marge large : le téléphone coupe les bords.
SVG = '''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#B983FF"/>
<g stroke="#141216" stroke-width="12" stroke-linejoin="round"><rect x="106" y="116" width="100" height="280" rx="14" fill="#fff"/><rect x="206" y="116" width="100" height="280" rx="14" fill="#D3FF3D"/><rect x="306" y="116" width="100" height="280" rx="14" fill="#fff"/></g>
<rect x="172" y="110" width="66" height="166" rx="8" fill="#141216"/><rect x="274" y="110" width="66" height="166" rx="8" fill="#141216"/></svg>'''
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome'); g = b.new_page(viewport={'width': 512, 'height': 512})
    g.set_content(f'<body style="margin:0">{SVG}</body>'); g.screenshot(path=D / 'icone-512.png'); b.close()
i = Image.open(D / 'icone-512.png').convert('RGB')
i.save(D / 'icone-512.png'); i.resize((192, 192), Image.LANCZOS).save(D / 'icone-192.png'); i.resize((180, 180), Image.LANCZOS).save(D / 'icone-180.png')
i.save(D / 'icone.ico', sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
