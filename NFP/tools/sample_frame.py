#!/usr/bin/env python3
"""Look-approval frames: day card, story frame, final question. Run from repo root."""
from PIL import Image, ImageDraw, ImageFont
F=lambda s,w='ExtraBold': ImageFont.truetype(f'tools/fonts/Vazirmatn-{w}.ttf',s)
W,H,S=1080,1920,3
B='NFP/reel-01/backgrounds/'; O='NFP/reel-01/'
K=(10,8,14,255); RED=(255,84,74,255); YEL=(255,214,92,255); WHITE=(255,255,255,255)
def bg(n,dim=0):
    im=Image.open(B+n+'.png').convert('RGBA')
    if dim: im.alpha_composite(Image.new('RGBA',(W,H),(0,0,0,dim)))
    return im
def hero(im,x,y,head,sc=1.0):
    """black stick kid with worried brows; (x,y) = feet"""
    ch=Image.new('RGBA',(W*S,H*S)); d=ImageDraw.Draw(ch)
    X=lambda v:(x+v*sc)*S; Y=lambda v:(y+v*sc)*S
    P=lambda a,b,c,e:[X(a),Y(b),X(c),Y(e)]
    def line(p,w=30):
        d.line([(X(a),Y(b)) for a,b in p],fill=K,width=int(w*sc*S),joint='curve')
        for a,b in (p[0],p[-1]): d.ellipse(P(a-w/2,b-w/2,a+w/2,b+w/2),fill=K)
    d.ellipse(P(-170,-22,170,26),fill=(0,0,0,110))
    line([(0,-440),(0,-200)]); line([(0,-200),(-70,0)]); line([(0,-200),(70,0)])
    line([(0,-390),(-105,-290),(-112,-175)]); line([(0,-390),(105,-290),(112,-175)])
    d.ellipse(P(-155,-740,155,-430),fill=head,outline=K,width=int(26*sc*S))
    for a in (-52,52): d.ellipse(P(a-20,-605,a+20,-562),fill=K)
    d.line([X(-90),Y(-622),X(-30),Y(-645)],fill=K,width=int(12*sc*S)); d.line([X(30),Y(-645),X(90),Y(-622)],fill=K,width=int(12*sc*S))
    d.arc(P(-35,-525,35,-480),200,340,fill=K,width=int(11*sc*S))
    d.pieslice(P(-145,-768,145,-585),180,360,fill=(214,60,50,255)); d.rounded_rectangle(P(20,-690,215,-655),int(16*sc*S),fill=(214,60,50,255))
    im.alpha_composite(ch.resize((W,H),Image.LANCZOS))
def text(d,y,s,sz=60,c=WHITE):
    for i,l in enumerate(s.split('\n')):
        d.text((W/2,y+i*sz*1.45),l,font=F(sz),fill=c,anchor='mm',direction='rtl',stroke_width=6,stroke_fill=(0,0,0,235))
def logo(im):  # repo rule 20
    o=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(o)
    l=Image.open('art/brand/logo-horizontal-light.png').convert('RGBA'); l=l.crop(l.getbbox())
    l=l.resize((220,round(220*l.height/l.width)),Image.LANCZOS)
    d.rounded_rectangle((40,165,300,201+l.height),36,fill=(255,255,255,215)); o.alpha_composite(l,(60,183)); im.alpha_composite(o)
def hud(im,day,rows):
    o=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(o)
    d.rounded_rectangle((40,340,450,610),24,fill=(4,6,14,165))
    def t(x,y,s,sz,c=WHITE,a='rm'): d.text((x,y),s,font=F(sz),fill=c,anchor=a,direction='rtl')
    t(420,388,f'روز {day} از ۷',48)
    for i,(k,v,dot,low) in enumerate(rows):
        y=462+i*55; d.ellipse((396,y-11,418,y+11),fill=dot); t(378,y,k,34,(175,180,200,255)); t(70,y,v,38,RED if low else WHITE,'lm')
    im.alpha_composite(o)
def save(im,n): logo(im); im.convert('RGB').save(O+n+'.png')

a=bg('05-rain',150); d=ImageDraw.Draw(a); text(d,760,'روز ۳',190)
d.rectangle((450,890,630,897),fill=RED); text(d,965,'از ۷',60,(190,190,200,255)); save(a,'sample-1-daycard')

b=bg('06-jungle'); hero(b,330,1590,(92,150,160,255),.85)
hud(b,'۵',[('آب','۲ جرعه',(90,170,255,255),True),('نارگیل','۱ تا',(214,150,90,255),True),('چراغ','۴۰٪',(255,220,90,255),False)])
d=ImageDraw.Draw(b); text(d,1640,'«اینا دیگه ردِ پای کیه؟»',60,YEL); save(b,'sample-2-story')

c=bg('07-chest',90); d=ImageDraw.Draw(c)
text(d,450,'تو چند تا تق شمردی؟',74); text(d,590,'درِ صندوق رو باز می‌کنی؟',68,YEL)
text(d,1560,'جوابت رو کامنت کن!',86,RED); save(c,'sample-3-question')
