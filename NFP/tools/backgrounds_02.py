#!/usr/bin/env python3
"""NFP reel 02 backgrounds (1080x1920), drawn in code. Run from repo root."""
import os
src=open('NFP/tools/backgrounds.py').read()
exec(src[:src.index('# 1 deck in the storm')].replace("OUT='NFP/reel-01/backgrounds'","OUT='NFP/reel-02/backgrounds'"))
os.makedirs(OUT,exist_ok=True)
def plank_floor(c,y):
    for i in range((H-y)//110+1): c.rectangle(0,y+i*110,W,6); fill(c,'000000',.4)
def vine(c,x,y1,col='0b2a1e'):
    c.set_line_width(10); c.set_source_rgb(*rgb(col)); c.move_to(x,-10); c.curve_to(x+60,y1*.3,x-60,y1*.6,x+10,y1); c.stroke()
    for k in range(5): oval(c,x+(-1)**k*26,y1*(.2+.17*k),30,15,col)
# 08 inside the chest, top view: map and battery
s,c=new(); grad(c,0,H,['12070a','2a0f10','0a0304'])
rrect(c,90,330,900,1180,60,'4e2614'); rrect(c,140,380,800,1080,30,'2a1208'); glow(c,540,880,640,'ffc24a',.55)
for x in (110,940): rrect(c,x,330,34,1180,8,'1c1c26')
c.save(); c.translate(520,820); c.rotate(.04); rrect(c,-320,-340,680,720,20,'000000',.45); rrect(c,-340,-360,680,720,20,'e8d3a4')
c.set_line_width(12); c.set_dash([30,24]); c.set_source_rgb(*rgb('8a2a20')); c.move_to(-240,260); c.curve_to(-80,60,-300,-80,-40,-160); c.curve_to(120,-210,60,40,220,-20); c.stroke(); c.set_dash([])
for dx,dy in ((-240,260),): circ(c,dx,dy,26,'2f7f6a')
c.set_line_width(20); c.move_to(190,-50); c.line_to(250,10); c.move_to(250,-50); c.line_to(190,10); c.stroke()
poly(c,[(70,-250),(200,-250),(170,-200),(100,-200)],'5a3a1e'); c.rectangle(130,-330,8,80); fill(c,'5a3a1e'); poly(c,[(138,-325),(190,-270),(138,-270)],'8a2a20'); c.restore()
c.save(); c.translate(720,1300); c.rotate(-.5); rrect(c,-120,-55,240,110,22,'2f86c8'); rrect(c,-60,-55,90,110,4,'e8eef5'); rrect(c,115,-24,34,48,8,'c8c8d0'); c.restore()
shade(c,540,900,1200,.8); finish(s,'08-map',vig=.5)
# 09 rope bridge over the gorge: 5 sound planks, 3 cracked
s,c=new(); grad(c,0,H,['040a18','10304a','06121c']); stars(c,90,420,8)
circ(c,820,330,100,'eef2d8'); glow(c,820,350,520,'9fd8e8',.35)
for y,a in ((1200,.2),(1500,.28),(1780,.35)): fog(c,y,170,'6fb0d0',a)
for side in (-1,1):
    x=540+side*540
    poly(c,[(x+side*40,640),(540+side*300,700),(540+side*380,1100),(540+side*250,1500),(540+side*330,H+20),(x+side*40,H+20)],'0a1c1c')
    palm(c,540+side*470,700,460,-side*90,'05100e','081a14','0a2018')
bad={1,3,6}
for i in range(8):
    t=i/7; y=740+t*t*520+t*200; w=170+t*460; h=36+t*70; x=540-w/2
    rrect(c,x,y,w,h,12,'8a5a32' if i not in bad else '6a4226')
    rrect(c,x,y,w,h*.2,6,'ffffff',.12)
    if i in bad:
        c.set_line_width(5+t*9); c.set_source_rgb(*rgb('120804')); c.move_to(x+w*.4,y)
        for k,(dx,dy) in enumerate(((.52,.3),(.44,.55),(.58,.75),(.5,1.0))): c.line_to(x+w*dx,y+h*dy)
        c.stroke()
c.set_line_width(14); c.set_source_rgb(*rgb('c89a5a'))
for side in (-1,1):
    c.move_to(540+side*85,740); c.line_to(540+side*315,1560); c.stroke()
    c.move_to(540+side*120,630); c.curve_to(540+side*150,870,540+side*290,1130,540+side*450,1390); c.stroke()
shade(c,540,1100,1300,.7); finish(s,'09-bridge',vig=.55)
# 10 hidden waterfall
s,c=new(); grad(c,0,H,['08142a','14465a','071a22']); glow(c,540,800,760,'7de0d8',.35)
poly(c,[(0,260),(330,380),(390,1180),(0,1240)],'0f2a2a'); poly(c,[(W,220),(740,400),(690,1180),(W,1260)],'0c2224')
g=cairo.LinearGradient(330,0,750,0)
for o,col in ((0,'3f86b8'),(.3,'d8f4ff'),(.5,'6fb8e0'),(.75,'e8fbff'),(1,'3f86b8')): g.add_color_stop_rgb(o,*rgb(col))
c.set_source(g); c.move_to(400,360); c.line_to(680,370); c.line_to(750,1210); c.line_to(330,1210); c.close_path(); c.fill()
R=random.Random(9)
for _ in range(60):
    x=R.uniform(380,700); y=R.uniform(420,1100); c.rectangle(x,y,6,R.uniform(40,130)); fill(c,'ffffff',.35)
grad(c,1200,H,['1f6a7a','06141c']); 
for i in range(8): oval(c,540,1240+i*55,190+i*60,12,'bfefff',.22-i*.022)
for x in range(300,800,55): circ(c,x,1205+R.uniform(-20,20),R.uniform(40,75),'e8fbff',.55)
for x,y,r in ((150,1330,210),(950,1380,230),(60,1720,330),(1040,1760,300)): oval(c,x,y,r,r*.6,'081614')
for side in (-1,1):
    for k,(dy,col) in enumerate(((300,'0b2a1e'),(700,'081f17'),(1650,'06170f'))):
        x=540+side*560; c.move_to(x,dy-130); c.curve_to(540+side*330,dy-120,540+side*250,dy+60,540+side*230,dy+230); c.curve_to(540+side*400,dy+200,x,dy+170,x,dy+90); c.close_path(); fill(c,col)
shade(c,540,950,1300,.65); finish(s,'10-waterfall',vig=.5)
# 11 cave full of friendly eyes
s,c=new(); grad(c,0,H,['05030c','1a1230','0a0612']); glow(c,540,820,620,'6a5ac0',.4)
grad(c,1150,H,['221a38','07040c'])
poly(c,[(0,0),(W,0),(W,H),(900,H),(800,1180),(930,700),(720,430),(540,380),(340,440),(160,720),(290,1190),(180,H),(0,H)],'06030a')
for x,y in ((120,360),(300,250),(520,230),(770,270),(960,400)): poly(c,[(x-60,y-200),(x+60,y-200),(x+8,y+180)],'0b0714')
R=random.Random(21)
for x,y in ((250,760),(820,800),(350,600),(720,620),(200,980),(880,1040),(470,700),(640,840),(380,1000),(700,1060),(540,560),(150,1220),(930,1270)):
    sz=R.uniform(.8,1.25); glow(c,x,y,70*sz,'ffd060',.25)
    for dx in (-24,24): oval(c,x+dx*sz,y,15*sz,19*sz,'ffe680'); circ(c,x+dx*sz,y+3,7*sz,'1a1000')
for i in range(8):
    t=i/7; y=1230+t*t*600; x=540+(-1)**i*(20+t*110); r=8+t*30
    glow(c,x,y,r*2.8,'7de0c0',.3); oval(c,x,y,r*.7,r,'b8ffe0',.9)
    for k in range(3): circ(c,x+(k-1)*r*.55,y-r*1.25,r*.22,'b8ffe0',.9)
shade(c,540,950,1300,.6); finish(s,'11-cave',vig=.5)
# 12 stone door: 1, 2, 3 beats, then ?
s,c=new(); grad(c,0,H,['08060e','1c1622','0c0810'])
grad(c,1350,H,['2a2230','09060c'])
circ(c,540,870,520,'14101a'); circ(c,540,870,480,'5a5260'); circ(c,540,870,430,'6e6674')
for x,y in ((330,620),(760,700),(300,1100),(720,1120)): oval(c,x,y,60,34,'4a4250',.6)
for i,n in enumerate((1,2,3)):
    y=630+i*130
    for k in range(n): x=540+(k-(n-1)/2)*105; circ(c,x,y,44,'2a2430'); circ(c,x,y,28,'7de0c0'); glow(c,x,y,70,'7de0c0',.35)
rrect(c,370,975,340,190,40,'2a2430')
for side in (-1,1):
    x=540+side*480; rrect(c,x-16,820,32,240,8,'3a2416'); glow(c,x,770,330,'ff9a3a',.55)
    poly(c,[(x-40,820),(x-16,740),(x,780),(x+12,690),(x+42,820)],'ffb040'); oval(c,x,800,20,30,'fff0a0')
shade(c,540,900,1200,.75); finish(s,'12-door',texts=[('؟',(540,1068),120,(255,226,120,255),0)])
# 13 flooding cave with far exit
s,c=new(); grad(c,0,H,['14040a','30101a','08040a'])
glow(c,540,760,560,'bfe8ff',.75); oval(c,540,760,170,240,'d8f4ff'); oval(c,540,800,130,200,'f4fcff')
poly(c,[(0,0),(W,0),(W,H),(900,H),(760,1050),(790,640),(660,470),(540,440),(400,480),(290,660),(320,1050),(180,H),(0,H)],'0a0508')
for x,y in ((160,420),(380,300),(700,320),(930,460)): poly(c,[(x-60,y-220),(x+60,y-220),(x+8,y+170)],'12080e')
waves(c,1080,'0e2a44',26,90,0); waves(c,1250,'0b2038',40,120,2); waves(c,1500,'081628',55,140,4)
for i in range(9): oval(c,540,1100+i*70,90+i*20,8,'d8f4ff',.3-i*.03)
for x,y,r in ((170,1330,120),(920,1440,150)): oval(c,x,y,r,r*.6,'12080e')
glow(c,0,900,700,'ff3a2a',.35); glow(c,W,900,700,'ff3a2a',.35)
shade(c,540,900,1250,.7); finish(s,'13-flood',vig=.5)
# 14 beach, ship and three boats
s,c=new(); grad(c,0,800,['1a2456','6a4a8a','f0915a','ffd08a'])
glow(c,300,790,460,'fff0b0',.7); circ(c,300,800,110,'fff0b8')
grad(c,800,1620,['2a5a8a','0d2442']); 
for i in range(10): oval(c,300,830+i*40,130-i*9,5,'ffe0a0',.5)
c.save(); c.translate(760,790); poly(c,[(-130,-30),(130,-30),(90,20),(-90,20)],'14101c')
for x in (-60,30): c.rectangle(x,-130,10,100); fill(c,'14101c'); poly(c,[(x+10,-125),(x+80,-50),(x+10,-45)],'e8e4f0')
c.restore()
oval(c,540,1500,430,70,'000814',.55)
def boat(x,y,col,dark,hole=False):
    poly(c,[(x-150,y),(x+150,y),(x+100,y+110),(x-100,y+110)],col); rrect(c,x-160,y-18,320,30,12,dark)
    c.rectangle(x-6,y-190,12,175); fill(c,'2a1a10'); poly(c,[(x+6,y-185),(x+90,y-145),(x+6,y-105)],col)
    if hole:
        oval(c,x+20,y+52,34,27,'05080e'); c.set_line_width(5); c.set_source_rgb(*rgb('05080e'))
        for dx,dy in ((-52,-30),(55,-24),(48,38)): c.move_to(x+20,y+52); c.line_to(x+20+dx,y+52+dy)
        c.stroke(); oval(c,x+22,y+88,10,22,'bfe8ff')
    for k in range(3): oval(c,x,y+118+k*16,150-k*30,5,'bfdfff',.35)
boat(200,1220,'d8392e','8a1f1a'); boat(540,1360,'2f86c8','1b4f7c',True); boat(880,1220,'f2c230','a8841a')
grad(c,1620,H,['8a5a50','2a1a22'])
for side in (-1,1): palm(c,540+side*640,1960,420,-side*20,'0b0612','0b0612','140a1a')
shade(c,540,1100,1350,.55); finish(s,'14-boats',vig=.4)
