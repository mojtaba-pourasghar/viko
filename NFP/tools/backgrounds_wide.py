#!/usr/bin/env python3
"""NFP reel 01 backgrounds, real 1920x1080 layouts for YouTube. Run from repo root."""
import os
src=open('NFP/tools/backgrounds.py').read()
head=src[:src.index('# 1 deck in the storm')] if '# 1 deck in the storm' in src else src
helpers=src[src.index('def shade(c'):src.index('# 1 deck in the storm')]
exec(src[:src.index('def shade(c')].replace('W,H=1080,1920','W,H=1920,1080').replace("OUT='NFP/reel-01/backgrounds'","OUT='NFP/reel-01/backgrounds-wide'"))
exec(helpers)
os.makedirs(OUT,exist_ok=True)
CX=960
def corridor_w(c,cols,vy,seed):
    R=random.Random(seed)
    for i,col in enumerate(cols):
        t=i/(len(cols)-1); off=150+t*640; base=vy+50+t*t*520; h=220+t*680
        for s_ in (-1,1):
            for k in range(3):
                x=CX+s_*(off+k*(120+t*150)+R.uniform(-30,30))
                palm(c,x,base+R.uniform(-15,25),h*R.uniform(.85,1.1),-s_*(30+t*130),col,col,col)
        fog(c,base,70+t*50,'5a1a2a' if seed==23 else '2a5a7a',.16*(1-t))
# 1 deck in storm
s,c=new(); grad(c,0,620,['03050f','111d3a','27406a'])
for x,y,r in ((160,120,170),(560,70,210),(1100,130,190),(1500,80,200),(1820,170,160)): circ(c,x,y,r,'0b1124',.9)
c.set_line_width(10); c.set_source_rgba(*rgb('e8f0ff'),.95); c.move_to(1500,160)
[c.line_to(*p) for p in ((1450,300),(1515,310),(1435,480))]; c.stroke(); glow(c,1470,310,360,'8fb4ff',.4)
waves(c,540,'12294a',35,150,0); waves(c,630,'0a1a33',48,190,2)
poly(c,[(700,620),(1220,620),(2100,H),(-180,H)],'3a2416')
for i in range(-7,8): c.move_to(CX+i*37,620); c.line_to(CX+i*165,H)
c.set_line_width(5); c.set_source_rgba(0,0,0,.55); c.stroke()
for side in (-1,1):
    for t in (0,.25,.6,1):
        x=CX+side*(270+t*680); y=620+t*420; c.rectangle(x-7-t*12,y-60-t*170,14+t*24,60+t*170); fill(c,'1c100a')
    c.move_to(CX+side*270,562); c.line_to(CX+side*950,812); c.set_line_width(18); c.set_source_rgb(*rgb('1c100a')); c.stroke()
c.rectangle(945,40,28,600); fill(c,'1c100a'); poly(c,[(973,65),(1220,450),(973,430)],'6c6a78',.85)
rain(c,480,.32,5); shade(c,CX,620,1300); finish(s,'01-storm',vig=.6)
# 2 beach at dusk
s,c=new(); grad(c,0,610,['0b0f2c','3a2258','a5405a','f0915a'])
stars(c,110,270,6); glow(c,CX,590,520,'ffc070',.7); circ(c,CX,615,110,'ffd08a')
grad(c,610,740,['3b2a55','152241'])
for i in range(5): oval(c,CX+((-1)**i)*i*9,630+i*22,150-i*20,4,'ffb070',.6)
grad(c,740,H,['6a3f45','1d1220'])
for col,y,h,dx,l in (('3a2140',750,240,0,60),('21122c',830,430,-190,100),('0b0612',1010,760,-380,140)):
    for x0,sg in ((520,1),(1400,-1),(300,1),(1620,-1)):
        palm(c,x0+sg*dx*(.6 if x0 in (520,1400) else 1),y+(x0%40),h*(1 if x0 in (300,1620) else .8),sg*l,col,col,col)
    fog(c,y,60,'c0607a',.14)
shade(c,CX,640,1250,.7); finish(s,'02-beach',vig=.5)
# 3 note
s,c=new(); grad(c,0,H,['1a0f08','2e1b0e','0e0805'])
for i in range(9): c.rectangle(0,i*130,W,5); fill(c,'000000',.45)
glow(c,760,500,720,'ffc870',.6)
c.save(); c.translate(760,500); c.rotate(-.05)
rrect(c,-380,-300,800,640,18,'000000',.55); rrect(c,-400,-320,800,640,18,'e8d3a4')
for x in (-330,330): circ(c,x,-270,18,'8a2a20')
c.restore()
c.save(); c.translate(1520,660); c.rotate(-.9)
rrect(c,-270,-92,460,184,80,'2f7f6a',.85); rrect(c,170,-42,130,84,16,'2f7f6a',.85); rrect(c,288,-48,54,96,14,'5a3a1e')
rrect(c,-230,-68,360,20,10,'ffffff',.3); c.restore()
shade(c,CX,540,1200,.85)
finish(s,'03-note',texts=[('اگه صندوق تق‌تق کرد،',(750,340),66,(50,28,16,255),3),('اول خوب بشمار!',(750,490),86,(160,30,26,255),3),('ناخدای قبلی',(610,690),46,(100,70,45,255),3)])
# 4 supplies, top view, side by side
s,c=new(); grad(c,0,H,['223a66','152647','081022']); glow(c,CX,520,860,'6fa0e0',.3)
def shadow(x,y,rx,ry): oval(c,x,y,rx,ry,'000000',.45)
c.save(); c.translate(-90,90)
shadow(570,560,310,62); rrect(c,270,330,500,210,60,'8fc4e8',.9); rrect(c,765,390,70,90,14,'8fc4e8'); rrect(c,830,382,46,106,12,'1f64a8'); rrect(c,270,420,500,120,50,'2f86c8'); rrect(c,420,345,200,180,14,'e8eef5'); c.restore()
for x,y in ((990,520),(1220,550),(1100,400)):
    shadow(x+18,y+112,124,34); circ(c,x,y,112,'5a321a'); circ(c,x-30,y-34,46,'80502c',.7)
    for dx,dy in ((10,-42),(48,-20),(14,0)): circ(c,x+dx,y+dy,13,'241206')
shadow(1620,690,150,34)
c.save(); c.translate(1600,560); c.rotate(-.5)
glow(c,0,-230,300,'fff3a0',.6); rrect(c,-55,-80,110,250,26,'b8352c'); poly(c,[(-55,-60),(55,-60),(90,-160),(-90,-160)],'96281f')
oval(c,0,-160,90,28,'fff6b8'); rrect(c,-18,0,36,60,14,'2a1210'); c.restore()
shade(c,CX,540,1250,.8); finish(s,'04-supplies',texts=[('آب',(430,525),80,(22,62,110,255),0)])
# 5 rain shelter
s,c=new(); grad(c,0,660,['050b18','143456','2a5a7a']); waves(c,560,'0e2a44',16,160,1); grad(c,620,H,['1c2c34','070d10'])
glow(c,CX,450,620,'a8d8ff',.25); rain(c,560,.38,12)
for side in (-1,1):
    for x0,col in ((960,'0b2a1e'),(760,'081f17')):
        for i in range(5):
            y=40+i*200+(x0==760)*90; e=CX+side*x0
            c.move_to(e+side*80,y-140); c.curve_to(e-side*210,y-60,e-side*290,y+80,e-side*(310+i*8),y+230)
            c.curve_to(e-side*120,y+150,e,y+180,e+side*80,y+110); c.close_path(); fill(c,col)
c.move_to(-50,-50); c.line_to(W+50,-50); c.line_to(W+50,170)
for i in range(12):
    x=W-i*175; c.curve_to(x-30,270,x-140,270,x-175,170-(i%2)*35)
c.close_path(); fill(c,'06170f')
oval(c,CX,880,190,60,'3a2414'); oval(c,CX,855,170,46,'5a3a20'); oval(c,CX,850,140,32,'3f86b8')
c.move_to(1300,550); c.curve_to(1180,610,1060,670,960,730); c.curve_to(1110,760,1280,700,1300,550); fill(c,'1f6a3e')
c.set_line_width(7); c.set_source_rgba(.7,.88,1,.8); c.move_to(968,730); c.line_to(960,845); c.stroke()
shade(c,CX,600,1250,.75); finish(s,'05-rain',vig=.55)
# 6 jungle corridor
s,c=new(); grad(c,0,H,['030a16','0e2c40','05131a']); stars(c,130,300,4)
circ(c,CX,300,95,'eef2d8'); glow(c,CX,370,620,'9fd8e8',.4)
grad(c,480,H,['16333a','040c0e']); poly(c,[(925,480),(995,480),(1360,H),(560,H)],'2c4038')
corridor_w(c,['1d4a55','143842','0d2730','071820','03090d'],430,11)
for i in range(9):
    t=i/8; y=525+t*t*500; x=CX+(-1)**i*(14+t*130); r=6+t*30
    glow(c,x,y,r*2.8,'7de0c0',.3); oval(c,x,y,r*.7,r,'b8ffe0',.9)
    for k in range(3): circ(c,x+(k-1)*r*.55,y-r*1.25,r*.22,'b8ffe0',.9)
shade(c,CX,540,1250,.7); finish(s,'06-jungle',vig=.55)
# 7 chest, red light
s,c=new(); grad(c,0,H,['0c0308','3a0d16','12040a']); glow(c,CX,540,820,'ff4a3a',.55)
grad(c,620,H,['3a1416','0a0304']); poly(c,[(840,650),(1080,650),(1520,H),(400,H)],'4a1c1c')
corridor_w(c,['641a24','48111b','300a13','1c060c','0a0205'],520,23)
c.save(); c.translate(CX,680); c.scale(.8,.8)
glow(c,0,-40,420,'ffc24a',.6)
rrect(c,-270,-70,540,300,22,'3e1c10'); c.save(); c.scale(270,150); c.arc(0,-70/150,1,math.pi,2*math.pi); c.restore(); c.close_path(); fill(c,'4e2614')
rrect(c,-275,-92,550,40,8,'ffc850'); glow(c,0,-72,300,'ffe08a',.5)
for x in (-200,170): rrect(c,x,-205,34,435,8,'1c1c26')
rrect(c,-46,-90,92,110,18,'c8952c'); circ(c,0,-48,16,'160c04'); c.rectangle(-7,-44,14,40); fill(c,'160c04'); c.restore()
oval(c,CX,880,320,55,'000000',.45); shade(c,CX,640,1200,.8); finish(s,'07-chest',vig=.5)
import glob,cv2
f=sorted(glob.glob(OUT+'/*.png'));im=[cv2.resize(cv2.imread(x),(640,360)) for x in f]+[np.zeros((360,640,3),np.uint8)]
cv2.imwrite('/home/claude/nfp/build/r1/wide-sheet.png',np.vstack([np.hstack(im[i:i+2]) for i in range(0,8,2)]))
