#!/usr/bin/env python3
"""NFP reel 01 backgrounds (1080x1920), drawn in code. Run from repo root."""
import math, random, io, os, sys
import cairocffi as cairo, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
OUT='NFP/reel-01/backgrounds'
def rgb(h): return tuple(int(h[i:i+2],16)/255 for i in (0,2,4))
def new():
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); return s,cairo.Context(s)
def fill(c,col,a=1): c.set_source_rgba(*rgb(col),a); c.fill()
def grad(c,y0,y1,cols):
    g=cairo.LinearGradient(0,y0,0,y1)
    for i,col in enumerate(cols): g.add_color_stop_rgb(i/(len(cols)-1),*rgb(col))
    c.set_source(g); c.rectangle(0,y0,W,y1-y0); c.fill()
def poly(c,pts,col,a=1):
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path(); fill(c,col,a)
def circ(c,x,y,r,col,a=1): c.arc(x,y,r,0,7); fill(c,col,a)
def oval(c,x,y,rx,ry,col,a=1):
    c.save(); c.translate(x,y); c.scale(rx,ry); c.arc(0,0,1,0,7); c.restore(); fill(c,col,a)
def rrect(c,x,y,w,h,r,col,a=1):
    c.new_sub_path()
    for cx,cy,a0 in ((x+w-r,y+r,-90),(x+w-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)):
        c.arc(cx,cy,r,math.radians(a0),math.radians(a0+90))
    c.close_path(); fill(c,col,a)
def glow(c,x,y,r,col,a):
    g=cairo.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,*rgb(col),a); g.add_color_stop_rgba(1,*rgb(col),0)
    c.set_source(g); c.arc(x,y,r,0,7); c.fill()
def stars(c,n,ymax,seed=1):
    R=random.Random(seed)
    for _ in range(n): circ(c,R.uniform(0,W),R.uniform(0,ymax),R.uniform(1.2,3.5),'ffffff',R.uniform(.3,.9))
def palm(c,x,y,h,lean,trunk,leaf,leaf2):
    tx,ty=x+lean,y-h
    c.move_to(x-28,y); c.curve_to(x-10,y-h*.45,tx-60,ty+h*.25,tx-10,ty); c.line_to(tx+12,ty)
    c.curve_to(tx-20,ty+h*.28,x+30,y-h*.4,x+30,y); c.close_path(); fill(c,trunk)
    for i,ang in enumerate((-175,-140,-100,-55,-10,20)):
        a=math.radians(ang); L=h*.46
        ex,ey=tx+math.cos(a)*L, ty+math.sin(a)*L*.7+L*.28
        mx,my=tx+math.cos(a)*L*.55, ty+math.sin(a)*L*.75-L*.12
        c.move_to(tx,ty); c.curve_to(mx,my-40,ex,ey-60,ex,ey); c.curve_to(mx+10,my+50,tx+10,ty+50,tx,ty)
        fill(c,leaf if i%2 else leaf2)
    for dx in (-24,22): circ(c,tx+dx,ty+22,26,'3a2416')
def waves(c,y,col,amp,wl,phase,bottom=H):
    c.move_to(0,y)
    for x in range(0,W+20,20): c.line_to(x,y+math.sin(x/wl+phase)*amp)
    c.line_to(W,bottom); c.line_to(0,bottom); c.close_path(); fill(c,col)
F=lambda s,w='ExtraBold': ImageFont.truetype('tools/fonts/Vazirmatn-%s.ttf'%w,s)
def finish(s,name,texts=(),vig=.55):
    buf=np.frombuffer(s.get_data(),np.uint8).reshape(H,W,4)
    img=buf[:,:,:3].copy()
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    d=np.sqrt(((x-W/2)/(W*.75))**2+((y-H/2)/(H*.65))**2)
    m=1-np.clip(d-.45,0,1)*vig
    noise=np.random.default_rng(3).normal(0,3,(H,W)).astype(np.float32)
    img=np.clip(img*m[...,None]+noise[...,None],0,255).astype(np.uint8)
    im=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB))
    for t in texts:
        layer=Image.new('RGBA',(W,H)); dr=ImageDraw.Draw(layer)
        dr.text(t[1],t[0],font=F(t[2]),fill=t[3],anchor='mm',direction='rtl')
        layer=layer.rotate(t[4],center=t[1],resample=Image.BICUBIC); im.paste(layer,(0,0),layer)
    im.save(f'{OUT}/{name}.png')


def shade(c,x,y,r,a=.75):
    g=cairo.RadialGradient(x,y,r*.25,x,y,r); g.add_color_stop_rgba(0,0,0,0,0); g.add_color_stop_rgba(1,0,0,0,a)
    c.set_source(g); c.rectangle(0,0,W,H); c.fill()
def fog(c,y,h,col,a):
    g=cairo.LinearGradient(0,y-h,0,y+h)
    for o,al in ((0,0),(.5,a),(1,0)): g.add_color_stop_rgba(o,*rgb(col),al)
    c.set_source(g); c.rectangle(0,y-h,W,2*h); c.fill()
def rain(c,n,a,seed):
    R=random.Random(seed); c.set_line_width(3); c.set_source_rgba(.7,.8,1,a)
    for _ in range(n):
        x,y=R.uniform(-100,W),R.uniform(0,H); c.move_to(x,y); c.line_to(x+16,y+58)
    c.stroke()
def corridor(c,cols,vy,seed):
    """rows of palms closing toward a vanishing point, far to near"""
    R=random.Random(seed)
    for i,col in enumerate(cols):
        t=i/(len(cols)-1); off=90+t*520; base=vy+60+t*t*900; h=260+t*1150
        for sgn in (-1,1):
            for k in range(2):
                x=540+sgn*(off+k*(60+t*130)+R.uniform(-20,20))
                palm(c,x,base+R.uniform(-20,30),h*R.uniform(.85,1.1),-sgn*(40+t*170),col,col,col)
        fog(c,base,90+t*60,'5a1a2a' if vy>850 else '2a5a7a',.16*(1-t))

# 1 deck in the storm
s,c=new(); grad(c,0,1010,['03050f','111d3a','27406a'])
for x,y,r in ((100,230,200),(400,150,260),(720,260,230),(1000,160,220)): circ(c,x,y,r,'0b1124',.9)
c.set_line_width(12); c.set_source_rgba(*rgb('e8f0ff'),.95); c.move_to(850,300)
[c.line_to(*p) for p in ((790,500),(860,510),(770,760))]; c.stroke(); glow(c,815,520,460,'8fb4ff',.4)
waves(c,880,'12294a',50,120,0); waves(c,990,'0a1a33',70,150,2)
poly(c,[(390,1000),(690,1000),(1300,H),(-220,H)],'3a2416')
for i in range(-5,6):
    c.move_to(540+i*27,1000); c.line_to(540+i*135,H)
c.set_line_width(5); c.set_source_rgba(0,0,0,.55); c.stroke()
for side in (-1,1):
    for t in (0,.18,.42,.75):
        x=540+side*(150+t*560); y=1000+t*900; c.rectangle(x-8-t*14,y-70-t*230,16+t*28,70+t*230); fill(c,'1c100a')
    c.move_to(540+side*150,930); c.line_to(540+side*780,1500); c.set_line_width(20); c.set_source_rgb(*rgb('1c100a')); c.stroke()
c.rectangle(525,330,30,690); fill(c,'1c100a'); poly(c,[(555,360),(800,800),(555,780)],'6c6a78',.85)
rain(c,420,.32,5); shade(c,540,1000,1300); finish(s,'01-storm',vig=.6)
# 2 beach at dusk
s,c=new(); grad(c,0,980,['0b0f2c','3a2258','a5405a','f0915a'])
stars(c,70,420,6); glow(c,540,960,520,'ffc070',.7); circ(c,540,985,130,'ffd08a')
grad(c,980,1180,['3b2a55','152241'])
for i in range(7): oval(c,540+((-1)**i)*i*9,1005+i*24,150-i*14,5,'ffb070',.6)
grad(c,1180,H,['6a3f45','1d1220'])
for i,(col,y,h) in enumerate((('3a2140',1190,330),('21122c',1330,620),('0b0612',1700,1100))):
    palm(c,200-i*130,y,h,70+i*50,col,col,col); palm(c,880+i*130,y+30,h*.9,-60-i*50,col,col,col)
    fog(c,y,80,'c0607a',.14)
shade(c,540,1050,1350,.7); finish(s,'02-beach',vig=.5)
# 3 note by torch light
s,c=new(); grad(c,0,H,['1a0f08','2e1b0e','0e0805'])
for i in range(14):
    c.rectangle(0,i*140,W,5); fill(c,'000000',.45)
glow(c,540,760,720,'ffc870',.6)
c.save(); c.translate(540,760); c.rotate(-.05)
rrect(c,-380,-300,800,640,18,'000000',.55); rrect(c,-400,-320,800,640,18,'e8d3a4')
for x in (-330,330): circ(c,x,-270,18,'8a2a20')
c.restore()
c.save(); c.translate(600,1430); c.rotate(-.35)
rrect(c,-270,-92,460,184,80,'2f7f6a',.85); rrect(c,170,-42,130,84,16,'2f7f6a',.85); rrect(c,288,-48,54,96,14,'5a3a1e')
rrect(c,-230,-68,360,20,10,'ffffff',.3); c.restore()
shade(c,540,800,1150,.85)
finish(s,'03-note',texts=[('اگه صندوق تق‌تق کرد،',(530,600),66,(50,28,16,255),3),('اول خوب بشمار!',(530,750),86,(160,30,26,255),3),('ناخدای قبلی',(390,950),46,(100,70,45,255),3)])
# 4 supplies, top view
s,c=new(); grad(c,0,H,['223a66','152647','081022']); glow(c,540,760,700,'6fa0e0',.3)
def shadow(x,y,rx,ry): oval(c,x,y,rx,ry,'000000',.45)
shadow(570,560,310,62)
rrect(c,270,330,500,210,60,'8fc4e8',.9); rrect(c,765,390,70,90,14,'8fc4e8'); rrect(c,830,382,46,106,12,'1f64a8'); rrect(c,270,420,500,120,50,'2f86c8')
rrect(c,420,345,200,180,14,'e8eef5')
for x,y in ((250,860),(480,890),(365,740)):
    shadow(x+18,y+112,124,34); circ(c,x,y,112,'5a321a'); circ(c,x-30,y-34,46,'80502c',.7)
    for dx,dy in ((10,-42),(48,-20),(14,0)): circ(c,x+dx,y+dy,13,'241206')
shadow(820,960,150,34)
c.save(); c.translate(800,830); c.rotate(-.5)
glow(c,0,-230,300,'fff3a0',.6); rrect(c,-55,-80,110,250,26,'b8352c'); poly(c,[(-55,-60),(55,-60),(90,-160),(-90,-160)],'96281f')
oval(c,0,-160,90,28,'fff6b8'); rrect(c,-18,0,36,60,14,'2a1210'); c.restore()
shade(c,540,780,1150,.8); finish(s,'04-supplies',texts=[('آب',(520,435),80,(22,62,110,255),0)])
# 5 leaf shelter in night rain, looking out
s,c=new(); grad(c,0,1150,['050b18','143456','2a5a7a']); waves(c,980,'0e2a44',20,130,1); grad(c,1080,H,['1c2c34','070d10'])
glow(c,540,800,560,'a8d8ff',.25); rain(c,520,.38,12)
for side in (-1,1):
    x=540+side*540
    for i in range(7):
        y=80+i*230; c.move_to(x+side*80,y-160); c.curve_to(540+side*330,y-60,540+side*250,y+90,540+side*(230+i*8),y+260)
        c.curve_to(540+side*420,y+170,x,y+200,x+side*80,y+120); c.close_path(); fill(c,'0b2a1e' if i%2 else '081f17')
c.move_to(-50,-50); c.line_to(W+50,-50); c.line_to(W+50,300)
for i in range(8):
    x=W-i*150; c.curve_to(x-30,430,x-110,430,x-150,300-(i%2)*40)
c.close_path(); fill(c,'06170f')
oval(c,540,1450,190,60,'3a2414'); oval(c,540,1425,170,46,'5a3a20'); oval(c,540,1420,140,32,'3f86b8')
c.move_to(880,1120); c.curve_to(760,1180,640,1240,540,1300); c.curve_to(690,1330,860,1270,880,1120); fill(c,'1f6a3e')
c.set_line_width(7); c.set_source_rgba(.7,.88,1,.8); c.move_to(548,1300); c.line_to(540,1415); c.stroke()
shade(c,540,1100,1250,.75); finish(s,'05-rain',vig=.55)
# 6 jungle corridor with glowing prints
s,c=new(); grad(c,0,H,['030a16','0e2c40','05131a']); stars(c,90,500,4)
circ(c,540,640,105,'eef2d8'); glow(c,540,700,620,'9fd8e8',.4)
grad(c,860,H,['16333a','040c0e']); poly(c,[(505,860),(575,860),(900,H),(180,H)],'2c4038')
corridor(c,['1d4a55','143842','0d2730','071820','03090d'],800,11)
for i in range(10):
    t=i/9; y=920+t*t*900; x=540+(-1)**i*(14+t*120); r=7+t*38
    glow(c,x,y,r*2.8,'7de0c0',.3); oval(c,x,y,r*.7,r,'b8ffe0',.9)
    for k in range(3): circ(c,x+(k-1)*r*.55,y-r*1.25,r*.22,'b8ffe0',.9)
shade(c,540,900,1300,.7); finish(s,'06-jungle',vig=.55)
# 7 chest at the end of the path, red light
s,c=new(); grad(c,0,H,['0c0308','3a0d16','12040a']); glow(c,540,900,780,'ff4a3a',.55)
grad(c,1000,H,['3a1416','0a0304']); poly(c,[(420,1040),(660,1040),(1000,H),(80,H)],'4a1c1c')
corridor(c,['641a24','48111b','300a13','1c060c','0a0205'],900,23)
c.save(); c.translate(540,1080); c.scale(.82,.82)
glow(c,0,-40,420,'ffc24a',.6)
rrect(c,-270,-70,540,300,22,'3e1c10'); c.save(); c.scale(270,150); c.arc(0,-70/150,1,math.pi,2*math.pi); c.restore(); c.close_path(); fill(c,'4e2614')
rrect(c,-275,-92,550,40,8,'ffc850'); glow(c,0,-72,300,'ffe08a',.5)
for x in (-200,170): rrect(c,x,-205,34,435,8,'1c1c26')
rrect(c,-46,-90,92,110,18,'c8952c'); circ(c,0,-48,16,'160c04'); c.rectangle(-7,-44,14,40); fill(c,'160c04'); c.restore()
oval(c,540,1290,330,60,'000000',.45); shade(c,540,1050,1200,.8); finish(s,'07-chest',vig=.5)
