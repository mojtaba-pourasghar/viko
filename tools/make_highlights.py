"""MICRO STUDIO Instagram highlight icons: 8 vector icons, one system. Outputs SVG + PNG 1080x1080 each."""
import math, subprocess, os, sys
import numpy as np
from PIL import Image
P, T, BG, SW = '#7654E8', '#27C6D5', '#EDE8FF', 34
OUT = os.path.join(os.path.dirname(__file__), '..', 'art', 'brand', 'highlights')
def star(cx, cy, R, r=None, n=5, rot=-90):
    r = r or R*0.46; pts = []
    for i in range(n*2):
        a = math.radians(rot + i*180/n); rr = R if i % 2 == 0 else r
        pts.append(f'{cx+rr*math.cos(a):.1f},{cy+rr*math.sin(a):.1f}')
    return ' '.join(pts)
def gear(cx, cy, Ro, Ri, n=8):
    pts = []
    for i in range(n):
        a0 = 2*math.pi*i/n
        for da, rr in ((-0.30, Ri), (-0.17, Ro), (0.17, Ro), (0.30, Ri)):
            a = a0 + da*2*math.pi/n
            pts.append(f'{cx+rr*math.cos(a):.1f},{cy+rr*math.sin(a):.1f}')
    return ' '.join(pts)
S = f'fill="none" stroke="{P}" stroke-width="{{w}}" stroke-linecap="round" stroke-linejoin="round"'
ICONS = {
 '01-joystick-star': f'''
  <rect x="330" y="640" width="380" height="120" rx="40" {S}/>
  <line x1="520" y1="640" x2="520" y2="450" {S}/>
  <circle cx="520" cy="385" r="75" {S}/>
  <polygon points="{star(745,380,70)}" fill="{T}" stroke="{T}" stroke-width="12" stroke-linejoin="round"/>''',
 '02-gamepad': f'''
  <path d="M375 400 H705 C770 400 815 530 788 650 C776 710 722 710 698 662 L680 625 H400 L382 662 C358 710 304 710 292 650 C265 530 310 400 375 400 Z" {S}/>
  <line x1="390" y1="470" x2="390" y2="550" {S}/><line x1="350" y1="510" x2="430" y2="510" {S}/>
  <circle cx="690" cy="485" r="26" fill="{T}"/><circle cx="745" cy="540" r="26" fill="{T}"/>''',
 '03-mobile': f'''
  <rect x="395" y="290" width="290" height="500" rx="64" {S}/>
  <line x1="500" y1="352" x2="580" y2="352" {S}/>
  <circle cx="540" cy="725" r="24" fill="{T}"/>
  <rect x="470" y="480" width="140" height="100" rx="28" fill="{T}"/>''',
 '04-clapperboard': f'''
  <rect x="335" y="480" width="410" height="290" rx="34" {S}/>
  <g transform="rotate(-10 335 440)"><rect x="335" y="375" width="410" height="80" rx="20" {S}/>
  <line x1="450" y1="375" x2="410" y2="455" {S}/><line x1="565" y1="375" x2="525" y2="455" {S}/><line x1="680" y1="375" x2="640" y2="455" {S}/></g>
  <polygon points="500,560 500,690 610,625" fill="{T}" stroke="{T}" stroke-width="12" stroke-linejoin="round"/>''',
 '05-pencil-gear': f'''
  <polygon points="{gear(390,665,140,108)}" {S}/>
  <circle cx="390" cy="665" r="38" fill="{T}"/>
  <g transform="rotate(45 680 380)"><rect x="632" y="235" width="96" height="235" rx="12" {S}/>
  <polygon points="632,470 728,470 680,560" {S}/><line x1="632" y1="315" x2="728" y2="315" stroke="{T}" stroke-width="{{w}}" stroke-linecap="round"/></g>''',
 '06-toolbox': f'''
  <rect x="325" y="480" width="430" height="280" rx="40" {S}/>
  <path d="M455 480 V430 Q455 385 500 385 H580 Q625 385 625 430 V480" {S}/>
  <line x1="325" y1="590" x2="755" y2="590" {S}/>
  <rect x="500" y="555" width="80" height="70" rx="16" fill="{T}"/>''',
 '07-portfolio-frame': f'''
  <rect x="315" y="355" width="450" height="370" rx="44" {S}/>
  <polyline points="380,672 480,565 565,640 650,535 715,665" {S}/>
  <circle cx="445" cy="455" r="34" fill="{T}"/>''',
 '08-chat-bubble': f'''
  <path d="M385 360 H695 Q775 360 775 440 V580 Q775 660 695 660 H505 L405 745 V660 H385 Q305 660 305 580 V440 Q305 360 385 360 Z" {S}/>
  <circle cx="430" cy="510" r="26" fill="{T}"/><circle cx="540" cy="510" r="26" fill="{T}"/><circle cx="650" cy="510" r="26" fill="{T}"/>''',
}
def svg(body, bg, scale=1.0, tx=0, ty=0, w=SW):
    body = body.replace('{w}', str(w))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1080" viewBox="0 0 1080 1080">'
            + (f'<rect width="1080" height="1080" fill="{bg}"/>' if bg else '')
            + f'<g transform="translate({tx:.2f} {ty:.2f}) scale({scale:.4f})">{body}</g></svg>')
def render(s, path):
    open(path.replace('.png', '.svg'), 'w').write(s)
    subprocess.run(['rsvg-convert', '-w', '1080', '-h', '1080', '-o', path, path.replace('.png', '.svg')], check=True)
os.makedirs(OUT, exist_ok=True); TARGET = 500
for name, body in ICONS.items():
    tmp = f'/tmp/_{name}.png'; render(svg(body, None), tmp)
    a = np.array(Image.open(tmp))[..., 3]; ys, xs = np.where(a > 8)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); w, h = x1-x0, y1-y0
    cxm, cym = (x0+x1)/2, (y0+y1)/2
    rmax = np.hypot(xs-cxm, ys-cym).max()
    sc = min(385/rmax, 580/max(w, h)); tx = 540 - (x0+x1)/2*sc; ty = 540 - (y0+y1)/2*sc
    render(svg(body, BG, sc, tx, ty, SW/sc), os.path.join(OUT, f'highlight-{name}.png'))
    print(name, w, h, round(sc, 2))
