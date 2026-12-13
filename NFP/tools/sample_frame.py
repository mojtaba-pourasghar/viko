#!/usr/bin/env python3
"""Look-approval frame: new stick-figure hero, HUD, subtitle, fixed logo. Run from repo root."""
from PIL import Image, ImageDraw, ImageFont
F=lambda s,w='ExtraBold': ImageFont.truetype(f'tools/fonts/Vazirmatn-{w}.ttf',s)
S=3
im=Image.open('NFP/reel-01/backgrounds/02-beach.png').convert('RGBA')
ch=Image.new('RGBA',(1080*S,1920*S)); d=ImageDraw.Draw(ch); K=(24,22,30,255)
P=lambda *a:[v*S for v in a]
def line(pts,w=24):
    d.line([(x*S,y*S) for x,y in pts],fill=K,width=w*S,joint='curve')
    for x,y in (pts[0],pts[-1]): d.ellipse(P(x-w/2,y-w/2,x+w/2,y+w/2),fill=K)
d.ellipse(P(400,1595,700,1645),fill=(0,0,0,55))
line([(540,1180),(540,1420)]); line([(540,1420),(480,1610)]); line([(540,1420),(605,1610)])
line([(540,1230),(440,1340),(430,1440)]); line([(540,1230),(660,1170),(690,1060)])
d.ellipse(P(400,890,680,1170),fill=(255,255,255,255),outline=K,width=20*S)
for x in (495,590): d.ellipse(P(x-17,1010,x+17,1048),fill=K)
d.arc(P(500,1060,585,1115),20,160,fill=K,width=11*S)
d.pieslice(P(408,870,672,1045),180,360,fill=(233,72,60,255)); d.rounded_rectangle(P(560,942,740,975),16*S,fill=(233,72,60,255))
up=ch.resize((1080,1920),Image.LANCZOS)
im.paste(up,(0,-230),up)
o=Image.new('RGBA',(1080,1920)); d=ImageDraw.Draw(o)
# logo bug: repo rule 20
logo=Image.open('art/brand/logo-horizontal-light.png').convert('RGBA'); logo=logo.crop(logo.getbbox())
logo=logo.resize((220,round(220*logo.height/logo.width)),Image.LANCZOS)
d.rounded_rectangle((40,165,40+260,165+logo.height+36),36,fill=(255,255,255,215))
o.alpha_composite(logo,(60,183))
# HUD under the logo
d.rounded_rectangle((40,340,430,610),30,fill=(10,12,24,175))
def t(x,y,s,sz,c=(255,255,255,255),a='rm'): d.text((x,y),s,font=F(sz),fill=c,anchor=a,direction='rtl')
t(400,385,'روز ۲ از ۷',50)
for i,(k,v,c) in enumerate((('آب','۵ جرعه',(90,180,255,255)),('نارگیل','۳ تا',(220,160,100,255)),('چراغ','۹۰٪',(255,220,90,255)))):
    y=460+i*55; d.ellipse((380,y-12,404,y+12),fill=c); t(362,y,k,36,(200,205,220,255)); t(70,y,v,38,a='lm')
s='دست تکون بده!\nشاید یه کشتی ما رو ببینه!'
for i,l in enumerate(s.split('\n')):
    d.text((540,1480+i*85),l,font=F(58),fill='white',anchor='mm',direction='rtl',stroke_width=7,stroke_fill=(0,0,0,230))
im.alpha_composite(o); im.convert('RGB').save('NFP/reel-01/sample-frame.png')
