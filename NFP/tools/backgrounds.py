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

# 1 storm at night
s,c=new(); grad(c,0,H,['070b1c','16264a','0d1a33'])
for x,y,r in ((150,250,190),(420,190,240),(760,270,220),(980,200,170),(600,330,170)): circ(c,x,y,r,'1b2340',.92)
c.set_line_width(16); c.set_source_rgba(*rgb('fff3b0'),.95)
c.move_to(790,380); [c.line_to(*p) for p in ((730,560),(800,565),(700,790))]; c.stroke(); glow(c,750,560,330,'fff3b0',.25)
waves(c,1050,'13294d',42,110,0)
c.save(); c.translate(540,1080); c.rotate(-.13)
poly(c,[(-230,0),(230,0),(160,100),(-170,100)],'7a4a2a'); c.rectangle(-8,-260,16,260); fill(c,'4a2c18')
poly(c,[(10,-255),(180,-70),(10,-50)],'c9c3b4'); c.restore()
waves(c,1180,'0f2140',55,90,2); waves(c,1400,'0a1830',60,130,4)
R=random.Random(5); c.set_line_width(3); c.set_source_rgba(.75,.83,1,.28)
for _ in range(260):
    x,y=R.uniform(-100,W),R.uniform(0,H); c.move_to(x,y); c.line_to(x+18,y+62)
c.stroke(); finish(s,'01-storm')
# 2 beach by day
s,c=new(); grad(c,0,900,['4aa8e0','a9ddf2','ffe9bd'])
circ(c,820,330,105,'ffe27a'); glow(c,820,330,330,'fff0a0',.5)
for x,y in ((190,380),(520,250)):
    for dx,dy,r in ((0,0,62),(70,-28,80),(150,4,60)): circ(c,x+dx,y+dy,r,'ffffff',.9)
grad(c,900,1190,['1785a8','35b8bd'])
waves(c,1150,'bfeee6',14,70,1,1230); waves(c,1185,'f2cd86',18,160,0)
grad(c,1260,H,['f2cd86','d79f58'])
palm(c,150,1420,720,90,'8a5a2e','2f8a4a','3fa65a'); palm(c,960,1300,520,-70,'7c4f28','2a7a42','379550')
R=random.Random(8)
for _ in range(90): oval(c,R.uniform(0,W),R.uniform(1300,H),R.uniform(4,13),R.uniform(3,8),'b98545',.7)
finish(s,'02-beach',vig=.35)
# 3 bottle note
s,c=new(); grad(c,0,H,['6b4522','a9763f','5a3819'])
R=random.Random(2)
for _ in range(900): circ(c,R.uniform(0,W),R.uniform(0,H),R.uniform(2,6),'e8c488',R.uniform(.08,.35))
glow(c,540,800,700,'ffd998',.45)
c.save(); c.translate(540,800); c.rotate(-.05)
rrect(c,-400,-320,800,640,24,'000000',.35)
c.translate(-14,-18); rrect(c,-400,-320,800,640,24,'f4e6c4')
c.restore()
c.save(); c.translate(560,1380); c.rotate(-.35)
rrect(c,-270,-92,460,184,80,'4fb89a',.82); rrect(c,170,-42,130,84,16,'4fb89a',.82); rrect(c,288,-48,54,96,14,'8a5a2e')
rrect(c,-230,-68,360,26,13,'ffffff',.45); c.restore()
finish(s,'03-note',texts=[('اگر صندوق تق‌تق کرد،',(530,640),66,(60,35,20,255),3),('اول خوب بشمار!',(530,790),84,(178,40,32,255),3),('— ناخدای قبلی',(380,990),48,(110,80,50,255),3)])
# 4 supplies
s,c=new(); grad(c,0,H,['1f4f7a','163a5c','0e2740']); glow(c,540,780,760,'7fc4e8',.35)
def shadow(x,y,rx,ry): oval(c,x,y,rx,ry,'000000',.3)
shadow(560,620,300,55)
rrect(c,270,390,500,210,60,'bfe6fa',.95); rrect(c,765,450,70,90,14,'bfe6fa'); rrect(c,830,442,46,106,12,'2b7fd0')
rrect(c,270,490,500,110,50,'49a9e6'); rrect(c,420,405,200,180,14,'ffffff',.9)
for x,y in ((270,900),(500,930),(380,780)):
    shadow(x+14,y+105,120,30); circ(c,x,y,112,'6b3f20'); circ(c,x-28,y-30,45,'8a5a32',.7)
    for dx,dy in ((10,-42),(48,-20),(14,0)): circ(c,x+dx,y+dy,13,'2e1a0c')
shadow(790,985,150,32)
c.save(); c.translate(790,850); c.rotate(-.5)
glow(c,0,-230,260,'fff3a0',.75); rrect(c,-55,-80,110,250,26,'e0473a'); poly(c,[(-55,-60),(55,-60),(90,-160),(-90,-160)],'c2362c')
oval(c,0,-160,90,28,'fff6b8'); rrect(c,-18,0,36,60,14,'3a1a18'); c.restore()
finish(s,'04-supplies',texts=[('آب',(520,495),80,(30,80,130,255),0)])
# 5 night jungle with footprints
s,c=new(); grad(c,0,H,['060f22','0f2b3a','0a1c22']); stars(c,130,800,4)
circ(c,780,300,120,'f4f0d0'); circ(c,730,270,105,'0a1a2c'); glow(c,780,300,360,'cfe4ff',.22)
R=random.Random(11)
for layer,(col,y,n) in enumerate((('103630',900,9),('0c2a26',1060,7))):
    for i in range(n):
        x=i*W/(n-1)+R.uniform(-50,50); h=R.uniform(300,520)
        palm(c,x,y+R.uniform(-20,40),h,R.uniform(-80,80),col,col,col)
    c.rectangle(0,y,W,H-y); fill(c,col)
grad(c,1150,H,['1d3a33','0c1f1c'])
poly(c,[(470,1150),(610,1150),(900,H),(180,H)],'3d4a38')
for i in range(9):
    t=i/8; y=1190+t*t*640; x=540+(-1)**i*(22+t*110); r=10+t*34
    oval(c,x,y,r*.7,r,'9ee8c8',.75)
    for k in range(3): circ(c,x+(k-1)*r*.55,y-r*1.25,r*.22,'9ee8c8',.75)
    glow(c,x,y,r*2.4,'7de0c0',.18)
palm(c,-20,1700,900,190,'05110f','06140f','081a13'); palm(c,1100,1600,800,-190,'05110f','06140f','081a13')
finish(s,'05-jungle',vig=.6)
# 6 the chest
s,c=new(); grad(c,0,900,['0a0f2a','2a2250','6b3a5a']); stars(c,160,620,9)
grad(c,900,1150,['1a2a52','2b4a6e']); waves(c,1150,'7a5a42',18,170,0); grad(c,1230,H,['7a5a42','35261f'])
palm(c,90,1330,680,110,'1a100d','0f2a1e','123324')
glow(c,560,1110,560,'ffb53a',.55)
c.save(); c.translate(560,1180); c.rotate(.04)
rrect(c,-270,-70,540,300,22,'6a3b1e'); c.new_sub_path(); c.save(); c.scale(270,150); c.arc(0,-70/150,1,math.pi,2*math.pi); c.restore(); c.close_path(); fill(c,'7d4824')
rrect(c,-275,-88,550,36,8,'ffcf5a')
for x in (-200,170): rrect(c,x,-205,34,435,8,'3a3a46')
rrect(c,-46,-90,92,110,18,'d9a93c'); circ(c,0,-48,16,'221408'); c.rectangle(-7,-44,14,40); fill(c,'221408')
c.restore()
glow(c,560,1105,190,'ffe9a0',.7)
oval(c,330,1420,250,70,'6b4e3a'); oval(c,800,1430,280,80,'604534'); oval(c,560,1450,380,70,'6b4e3a')
finish(s,'06-chest',vig=.6)
