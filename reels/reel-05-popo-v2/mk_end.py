import sys,re
src=open(sys.argv[1],encoding='utf-8').read()
def rep(a,b,cnt=1):
    global src
    assert src.count(a)==cnt,(a,src.count(a));src=src.replace(a,b)
# ---- format switch CSS (YouTube overrides) + end-panel CSS
rep('</style>','''
.qm{position:absolute;left:0;top:0;display:none;font-size:170px;font-weight:900;color:#7654E8;-webkit-text-stroke:6px #fff;paint-order:stroke;text-shadow:0 10px 24px rgba(32,34,56,.35);transform-origin:50% 60%}
#endp{position:absolute;left:0;top:0;width:0;height:0}
.ep{position:absolute;left:0;top:0;display:none;transform-origin:50% 50%}
.btn{direction:rtl;white-space:nowrap;font-weight:900;font-size:50px;padding:14px 46px 24px;border-radius:999px;color:#fff;background:#7654E8;border:5px solid #EDE8FF;box-shadow:0 12px 0 #4931A8,0 18px 40px rgba(0,0,0,.35)}
.btn.c{background:#27C6D5;color:#202238;box-shadow:0 12px 0 #138f9b,0 18px 40px rgba(0,0,0,.35)}
.btn.w{background:#fff;color:#7654E8;box-shadow:0 12px 0 #c9bdf7,0 18px 40px rgba(0,0,0,.35)}
.cap{direction:rtl;white-space:nowrap;font-weight:900;font-size:36px;color:#202238;background:#F7F7FB;padding:6px 26px 12px;border-radius:999px;box-shadow:0 10px 24px rgba(0,0,0,.3)}
.bub{direction:rtl;white-space:nowrap;font-weight:800;font-size:40px;color:#202238;background:#fff;padding:14px 34px 22px;border-radius:34px 34px 34px 8px;box-shadow:0 12px 30px rgba(0,0,0,.35)}
.tap{position:absolute;left:0;top:0;width:90px;height:90px;border-radius:50%;border:8px solid #fff;display:none;box-shadow:0 0 0 6px rgba(118,84,232,.6)}
.conf{position:absolute;left:0;top:0;width:18px;height:28px;border-radius:5px;display:none}
body.yt,body.yt #stage{width:1920px;height:1080px}
body.yt #boardw{left:110px;top:80px}
body.yt #glow{left:-200px;top:-300px;width:2000px;height:1700px}
body.yt .h{left:1440px;top:190px}
body.yt .h .tx{font-size:56px}
body.yt #hk .tx{font-size:80px}
body.yt #ser .tx{font-size:42px}
body.yt #subw{left:1000px;top:815px;width:880px}
body.yt #sub{max-width:860px;font-size:40px}
body.yt #fbox{left:1010px;top:490px;width:860px}
body.yt #stripes div{height:3600px}
</style>''')
rep('const TOTAL=41.0;','''const YT=location.search.includes('yt');if(YT)document.body.classList.add('yt');
const SW=YT?1920:1080,SHH=YT?1080:1920;
const TOTAL=67.0;''')
# ---- subtitles: drop old save-CTA line, add new end lines
rep("""[33.2,36.85,'یعنی ترکیب <b>فرم، هویت و احساس</b>.'],
[36.95,39.85,'این سه نکته رو ذخیره کن تا موقع طراحی یادت بمونه!']];""","""[33.2,36.7,'یعنی ترکیب <b>فرم، هویت و احساس</b>.'],
[37.10,39.10,'وایسین، وایسین! <b>پوپو کیه؟!</b>'],
[39.40,42.45,'اول <b>فالو</b> کنید؛ هر کی توی کامنت‌ها درست بگه،'],
[42.45,44.45,'بین همه <b>قرعه‌کشی</b> می‌کنیم.'],
[44.65,46.05,'توی <b>استوری</b> اعلام می‌شه،'],
[46.05,48.15,'و توی <b>دایرکت</b> باهاش صحبت می‌کنیم.'],
[48.30,50.55,'کاراکتر <b>خودشون و فرزندشون</b>،'],
[50.55,53.25,'توی داستان <b>انیمیشنی بعدی</b> استفاده می‌شه.'],
[53.45,55.25,'حتی اگه داستانی داشته باشن،'],
[55.25,58.45,'انیمیشن بعدی بر اساس <b>داستان اون فرد</b> ساخته می‌شه،'],
[58.65,61.30,'و <b>پیجتون</b> هم توی ریلز آورده می‌شه!'],
[61.55,66.2,'لطفاً <b>فالو</b> کنید و <b>حدستون</b> رو کامنت کنین!']];""")
# ---- heads
rep("""  <div class="h" id="cta"><div class="tx" style="font-size:56px">برای ایده‌های بیشتر ذخیره کن 💜</div></div>""",
"""  <div class="h" id="q0"><div class="tx" style="font-size:104px">پوپو <u>کیه؟!</u></div></div>
  <div class="h" id="g1"><div class="num">🎁</div><div class="tx">مسابقه‌ی حدس بزن</div></div>
  <div class="h" id="g2"><div class="num">📣</div><div class="tx">اعلام برنده در استوری</div></div>
  <div class="h" id="g3"><div class="num">🎬</div><div class="tx">جایزه‌ات <em>=</em> انیمیشن بعدی</div></div>
  <div class="h" id="g4"><div class="num">⭐</div><div class="tx">معرفی پیج تو در ریلز</div></div>
  <div class="h" id="g5"><div class="tx">فالو کن و <u>حدست</u> رو کامنت کن</div></div>""")
rep("['ser',30.75,38.0],['cta',38.2,99]]","['ser',30.75,36.75],['q0',37.0,39.15],['g1',39.3,44.5],['g2',44.6,48.15],['g3',48.25,58.45],['g4',58.55,61.35],['g5',61.45,99]]")
# ---- end panel + question marks markup (before subtitles)
rep(""" <div id="subw">""",""" <div id="endp">
  <div class="ep btn w" id="eFol">+ فالو</div>
  <div class="ep bub" id="eCom">پوپو یعنی ...؟</div>
  <div class="ep" id="eGift"><svg width="200" height="200" viewBox="0 0 200 200"><rect x="28" y="88" width="144" height="100" rx="14" fill="#7654E8" stroke="#EDE8FF" stroke-width="6"/><rect x="88" y="88" width="24" height="100" fill="#FFB644"/><g id="lid"><rect x="18" y="58" width="164" height="38" rx="12" fill="#AD8AFF" stroke="#EDE8FF" stroke-width="6"/><rect x="88" y="58" width="24" height="38" fill="#FFB644"/><path d="M100 58C80 20 50 30 66 52M100 58C120 20 150 30 134 52" fill="none" stroke="#FFB644" stroke-width="10" stroke-linecap="round"/></g></svg></div>
  <div class="ep cap" id="cFol">۱ فالو</div><div class="ep cap" id="cCom">۲ کامنت</div><div class="ep cap" id="cGift">۳ قرعه‌کشی</div>
  <div class="ep" id="eStory"><svg width="250" height="250" viewBox="0 0 250 250"><defs><linearGradient id="sg" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#FFB644"/><stop offset=".5" stop-color="#7654E8"/><stop offset="1" stop-color="#27C6D5"/></linearGradient></defs><circle id="sring" cx="125" cy="125" r="112" fill="none" stroke="url(#sg)" stroke-width="14" stroke-linecap="round"/><circle cx="125" cy="125" r="94" fill="#F7F7FB"/><text x="125" y="160" text-anchor="middle" font-size="100">🏆</text></svg></div>
  <div class="ep cap" id="cStory">برنده در استوری</div>
  <div class="ep" id="eDM"><svg width="200" height="200" viewBox="0 0 200 200"><circle cx="100" cy="100" r="92" fill="#27C6D5" stroke="#EDE8FF" stroke-width="6"/><path d="M48 100L152 56L122 150L98 112Z" fill="#fff"/><path d="M98 112L152 56" stroke="#27C6D5" stroke-width="6"/></svg></div>
  <div class="ep cap" id="cDM">گفتگو در دایرکت</div>
  <div class="ep" id="ePlane"><svg width="90" height="90" viewBox="0 0 200 200"><path d="M20 100L180 30L135 175L98 118Z" fill="#fff" stroke="#7654E8" stroke-width="8" stroke-linejoin="round"/></svg></div>
  <div class="ep" id="eFam"><svg width="440" height="330" viewBox="0 0 440 330">
   <g id="cardA"><rect x="10" y="10" width="220" height="310" rx="30" fill="#F7F7FB" stroke="#7654E8" stroke-width="8"/><circle cx="120" cy="100" r="46" fill="#FFB644"/><path d="M50 300C50 200 80 160 120 160S190 200 190 300Z" fill="#7654E8"/><circle cx="104" cy="96" r="6" fill="#202238"/><circle cx="136" cy="96" r="6" fill="#202238"/><path d="M104 118Q120 132 136 118" stroke="#202238" stroke-width="5" fill="none" stroke-linecap="round"/></g>
   <g id="cardB"><rect x="250" y="90" width="180" height="230" rx="28" fill="#F7F7FB" stroke="#27C6D5" stroke-width="8"/><circle cx="340" cy="170" r="36" fill="#FFB644"/><path d="M290 305C290 240 310 216 340 216S390 240 390 305Z" fill="#27C6D5"/><circle cx="328" cy="167" r="5" fill="#202238"/><circle cx="352" cy="167" r="5" fill="#202238"/><path d="M328 184Q340 195 352 184" stroke="#202238" stroke-width="4" fill="none" stroke-linecap="round"/></g></svg></div>
  <div class="ep cap" id="cFam">شما + فرزندتان</div>
  <div class="ep" id="eFilm"><svg width="230" height="200" viewBox="0 0 230 200"><rect x="10" y="66" width="210" height="124" rx="16" fill="#202238" stroke="#EDE8FF" stroke-width="6"/><g id="clap"><rect x="10" y="20" width="210" height="44" rx="10" fill="#EDE8FF"/><path d="M40 20l-22 44M90 20l-22 44M140 20l-22 44M190 20l-22 44" stroke="#202238" stroke-width="16"/></g><path d="M95 98l50 30-50 30z" fill="#FFB644"/></svg></div>
  <div class="ep cap" id="cFilm">انیمیشن بعدی</div>
  <div class="ep" id="eBook"><svg width="240" height="180" viewBox="0 0 240 180"><path d="M120 30C90 12 40 12 14 24V164C40 152 90 152 120 170Z" fill="#F7F7FB" stroke="#7654E8" stroke-width="8" stroke-linejoin="round"/><path id="pgR" d="M120 30C150 12 200 12 226 24V164C200 152 150 152 120 170Z" fill="#F7F7FB" stroke="#7654E8" stroke-width="8" stroke-linejoin="round"/><path d="M40 60h56M40 84h56M40 108h40M146 60h56M146 84h56M146 108h40" stroke="#AD8AFF" stroke-width="8" stroke-linecap="round"/></svg></div>
  <div class="ep cap" id="cBook">داستان شما</div>
  <div class="ep" id="eArrow"><svg width="120" height="60" viewBox="0 0 120 60"><path d="M110 30H20M40 10L16 30L40 50" fill="none" stroke="#FFB644" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/></svg></div>
  <div class="ep" id="ePhone"><svg width="230" height="400" viewBox="0 0 230 400"><rect x="8" y="8" width="214" height="384" rx="36" fill="#202238" stroke="#EDE8FF" stroke-width="8"/><rect x="24" y="40" width="182" height="320" rx="18" fill="#7654E8"/><circle cx="115" cy="170" r="44" fill="none" stroke="#fff" stroke-width="8"/><path d="M103 148l34 22-34 22z" fill="#fff"/><rect x="40" y="300" width="150" height="34" rx="17" fill="#fff"/><circle cx="60" cy="317" r="11" fill="#FFB644"/></svg></div>
  <div class="ep cap" id="cPhone">@پیج_شما</div>
  <div class="ep btn" id="bFol">+ فالو</div>
  <div class="ep btn c" id="bCom">💬 حدست رو کامنت کن</div>
  <div class="tap" id="tap"></div>
 </div>
 <div id="confw" style="position:absolute;left:0;top:0"></div>
 <div id="subw">""")
# ---- question marks in board
rep("for(let i=0;i<8;i++){const d=document.createElement('i');$('dots').appendChild(d)}",
"""for(let i=0;i<8;i++){const d=document.createElement('i');$('dots').appendChild(d)}
const qms=[];for(let i=0;i<3;i++){const d=document.createElement('div');d.className='qm';d.textContent='؟';$('board').appendChild(d);qms.push(d)}
const hearts=[];for(let i=0;i<5;i++){const d=document.createElement('div');d.className='ep';d.textContent='💜';d.style.fontSize='54px';$('endp').appendChild(d);hearts.push(d)}
const confs=[];const CC=['#7654E8','#27C6D5','#FFB644','#AD8AFF','#fff'];for(let i=0;i<46;i++){const d=document.createElement('div');d.className='conf';d.style.background=CC[i%5];$('confw').appendChild(d);confs.push(d)}""")
# ---- stripes width + shapes remap for yt
rep("const x=lerp(-900,2100,eio(uu));","const x=lerp(-900,SW+1000,eio(uu));")
rep("e.style.transform=`translate(${x+dx+fromX-60}px,${y+dy-60}px)","const X0=YT?x*SW/1080:x,Y0=YT?y*SHH/1920:y;e.style.transform=`translate(${X0+dx+fromX-60}px,${Y0+dy-60}px)")
# ---- flash at stop
rep("for(const tc of [1.65,14.6,30.6,37.0])","for(const tc of [1.65,14.6,30.6,36.95,39.3,61.45])")
rep("(tc==30.6||tc==37?.8:.55)","(tc==30.6||tc==36.95?.85:.5)")
rep("*(t<37?1:1-P(t,36.6,.3));","*(t<36.1?1:(t<36.95?1-P(t,36.1,.3):(t<39.3?P(t,37.1,.3):0)));")
# ---- board end layout
rep("""const sh=eio(P(t,36.1,.65));
 const bs=lerp(1,.6,sh),by=lerp(0,-200,sh);""","""let sh=eio(P(t,36.1,.65));if(t>=36.95)sh=1-eio(P(t,36.95,.35));
 let bs=lerp(1,.6,sh),by=lerp(0,-200,sh);
 if(t>=39.3){const g=eio(P(t,39.3,.55));bs=lerp(1,.52,g);by=lerp(0,-300,g)}
 if(YT){bs=1;by=0}
 const shk=(t>=36.95&&t<37.6)?Math.exp(-(t-36.95)*6):0;
 $('stage').style.transform=shk>0?`translate(${Math.sin(t*90)*22*shk}px,${Math.cos(t*77)*16*shk}px)`:'';""")
rep("$('boardw').style.transform=`translateY(${by}px) scale(${bs*(1+pn*.35)})`;","$('boardw').style.transform=`translateY(${by}px) scale(${bs*(YT?.93:1)*(1+pn*.35)})`;")
rep("for(const tc of [1.65,3.15,5.0,6.9,8.6,10.45,12.44,14.6,16.5,20.0,23.0,23.85,24.7,25.55,26.4,27.25,28.1,28.95,30.6,34.3,34.85,35.55])",
    "for(const tc of [1.65,3.15,5.0,6.9,8.6,10.45,12.44,14.6,16.5,20.0,23.0,23.85,24.7,25.55,26.4,27.25,28.1,28.95,30.6,34.3,34.85,35.55,36.95,39.4,40.6,42.7,44.7,46.2,48.35,50.6,53.5,55.3,58.7,61.5,62.6,63.7])")
# ---- poses for end
rep("""}else{ // S6
   pose='welcome';lt=t-30.6;cam=track([[30.6,822,1000,.5],[31.4,...V.full]],t);
 }""","""}else if(t<36.95){ // S6
   pose='welcome';lt=t-30.6;cam=track([[30.6,822,1000,.5],[31.4,...V.full]],t);
 }else if(t<39.3){ // STOP: who is POPo?
   pose='surprised';lt=t-36.95;cam=track([[36.95,...V.faceIn],[39.3,800,760,.9]],t);
 }else if(t<61.45){pose='thinking';lt=t-39.3;cam=track([[39.3,800,800,.8],[40.2,...V.full]],t);
 }else{pose='pointing';lt=t-61.45;cam=track([[61.45,822,1000,.5],[62.2,...V.full]],t);}""")
# ---- S6 words: yt positions + fly-out at stop; end panel
rep("const WP=[[250,830],[850,620],[840,1080]];const WT=[34.3,34.85,35.55];const SLOT=[[805,1055],[555,1055],[300,1055]];",
    "const WP=YT?[[1130,330],[1700,420],[1500,700]]:[[250,830],[850,620],[840,1080]];const WT=[34.3,34.85,35.55];const SLOT=YT?[[1690,560],[1440,560],[1190,560]]:[[805,1055],[555,1055],[300,1055]];const fo=P(t,36.95,.3);")
rep("const w=$('w'+i);const on=t>=WT[i];","const w=$('w'+i);const on=t>=WT[i]&&fo<1;")
rep("scale(${u*lerp(1,.92,g)}) rotate(${(1-g)*(i-1)*4}deg)`}","scale(${u*lerp(1,.92,g)*(1+fo*.6)}) rotate(${(1-g)*(i-1)*4+fo*(i-1)*30}deg)`;w.style.opacity=1-fo}")
rep("const p=$('p'+i);const on=t>=36.55;","const p=$('p'+i);const on=t>=36.55&&fo<1;")
rep("translate(${[690,428][i]}px,1052px) translate(-50%,-50%) scale(${Math.max(0,u)})`}}","translate(${YT?[1565,1315][i]:[690,428][i]}px,${YT?557:1052}px) translate(-50%,-50%) scale(${Math.max(0,u)*(1-fo)})`}}")
rep("const fb=$('fbox');show(fb,t>=36.45);","const fb=$('fbox');show(fb,t>=36.45&&fo<1);")
rep("fb.style.opacity=u;","fb.style.opacity=u*(1-fo);")
rep("const lg=$('logo');show(lg,t>=37.0);","const lg=$('logo');show(lg,false);")
rep(" return Promise.all(pending);\n}"," endPanel(t);\n return Promise.all(pending);\n}")
open(sys.argv[2],'w',encoding='utf-8').write(src)
