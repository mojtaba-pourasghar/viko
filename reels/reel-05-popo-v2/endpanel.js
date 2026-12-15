// ---------- END: giveaway panel (replaces old logo end card)
function place(id,x,y,s,o=1,rot=0){const e=$(id);if(s<=0.001||o<=0.001){e.style.display='none';return}e.style.display='block';
 e.style.opacity=o;e.style.transform=`translate(${x}px,${y}px) translate(-50%,-50%) scale(${s}) rotate(${rot}deg)`}
function pop(t,a,d=.45){return Math.max(0,back(P(t,a,d)))}
function win(t,a,b){return t>=a&&t<b}
function confetti(t,t0,cx,cy,spread){const d=t-t0;if(d<0||d>2.2)return false;
 confs.forEach((c,i)=>{const a=(i*137.5)%360*Math.PI/180,v=(380+((i*53)%9)*70)*spread;
  const x=cx+Math.cos(a)*v*d*.9,y=cy-Math.abs(Math.sin(a))*v*d*1.1+900*d*d;c.style.display='block';c.style.opacity=clamp(2.2-d);
  c.style.transform=`translate(${x}px,${y}px) rotate(${d*600+i*40}deg) scaleY(${Math.cos(d*12+i)})`});return true}
function endPanel(t){
 const CX=YT?1440:540,CY=YT?500:1100;
 document.querySelectorAll('#endp .ep').forEach(e=>e.style.display='none');$('tap').style.display='none';
 // question marks on the board
 qms.forEach((q,i)=>{const on=t>=37.05+i*.18;if(!on){q.style.display='none';return}q.style.display='block';
  const u=Math.max(0,elastic(P(t,37.05+i*.18,.7)));const [x,y]=[[150,230],[800,200],[790,690]][i];
  q.style.transform=`translate(${x}px,${y+Math.sin(t*4+i*2)*14}px) translate(-50%,-50%) scale(${u*(i==1?1.15:.85)}) rotate(${Math.sin(t*3+i)*12}deg)`});
 let cf=false;
 // 1) follow -> comment -> lottery
 if(win(t,39.35,44.55)){const o=1-P(t,44.3,.25);const X=YT?300:320;
  const tapped=t>=40.15;$('eFol').textContent=tapped?'✓ فالو شد':'+ فالو';$('eFol').style.background=tapped?'#7654E8':'#fff';$('eFol').style.color=tapped?'#fff':'#7654E8';
  place('eFol',CX+X,CY-30,pop(t,39.4)*(1+(t>=40.15&&t<40.45?.12*Math.sin(P(t,40.15,.3)*Math.PI):0)),o);
  place('cFol',CX+X,CY+110,pop(t,39.55),o);
  if(t>=39.75&&t<40.5){const u=P(t,39.75,.4),v=P(t,40.15,.35);$('tap').style.display='block';
   $('tap').style.opacity=(1-v)*clamp(u*3);$('tap').style.transform=`translate(${CX+X+60-45+(1-eout(u))*120}px,${CY-30-45+(1-eout(u))*160}px) scale(${1+v*.8})`}
  const txt='پوپو یعنی ...؟';const n=Math.floor(clamp(P(t,40.9,.9))*txt.length);$('eCom').textContent=n<1?'...':txt.slice(0,n);
  place('eCom',CX,CY-40,pop(t,40.6),o,Math.sin(t*3)*2);place('cCom',CX,CY+110,pop(t,40.75),o);
  const lid=$('lid');const lo=P(t,43.0,.35);lid.setAttribute('transform',`translate(0 ${-60*eout(lo)}) rotate(${-14*eout(lo)} 30 90)`);
  place('eGift',CX-X,CY-40,pop(t,42.55)*(1+.05*Math.sin(t*14)*(t<43?1:0)),o);place('cGift',CX-X,CY+110,pop(t,42.7),o);
  cf=confetti(t,43.0,CX-X,CY-60,.8)||cf}
 // 2) story + DM
 if(win(t,44.6,48.2)){const o=1-P(t,47.95,.25);const X=YT?230:240;
  const r=$('sring');const L=2*Math.PI*112;r.setAttribute('stroke-dasharray',`${L*eout(P(t,44.8,.7))} ${L}`);r.setAttribute('transform',`rotate(${-90+t*40} 125 125)`);
  place('eStory',CX+X,CY-40,pop(t,44.65),o);place('cStory',CX+X,CY+125,pop(t,44.9),o);
  const pu=P(t,46.1,.7);if(pu>0&&pu<1){const x=lerp(CX+X-80,CX-X+40,eio(pu)),y=CY-40-Math.sin(pu*Math.PI)*170;place('ePlane',x,y,1,1,-20+pu*40)}
  place('eDM',CX-X,CY-40,pop(t,46.7),o);place('cDM',CX-X,CY+125,pop(t,46.85),o)}
 // 3) you + your child -> next animation
 if(win(t,48.3,53.4)){const o=1-P(t,53.1,.25);const g=eio(P(t,50.55,.5));
  const fx=lerp(CX,CX+(YT?150:190),g),s=lerp(1,.78,g);
  ['cardA','cardB'].forEach((id,i)=>{const u=clamp(back(P(t,48.4+i*.3,.5)));$(id).setAttribute('transform',`translate(${i?340:120} 165) scale(${Math.max(0.001,u)} ${Math.max(.001,u)}) translate(${i?-340:-120} -165)`)});
  place('eFam',fx,CY-30,s,o);place('cFam',fx,CY+150,pop(t,49.0)*(1-g*.0),o);
  place('eFilm',CX-(YT?250:270),CY-30,pop(t,50.6),o);place('cFilm',CX-(YT?250:270),CY+110,pop(t,50.8),o);
  const cl=t>=50.9?Math.max(0,Math.sin(P(t,50.9,.5)*Math.PI*2)):0;$('clap').setAttribute('transform',`rotate(${-18*cl} 10 64)`)}
 // 4) your story -> next animation
 if(win(t,53.4,58.6)){const o=1-P(t,58.3,.25);const X=YT?260:290;
  $('pgR').setAttribute('transform',`translate(120 0) scale(${lerp(-0.2,1,eout(P(t,53.6,.6)))} 1) translate(-120 0)`);
  place('eBook',CX+X,CY-30,pop(t,53.5),o);place('cBook',CX+X,CY+110,pop(t,53.7),o);
  place('eArrow',CX,CY-30,pop(t,55.0,.35),o*(.75+.25*Math.sin(t*8)));
  place('eFilm',CX-X,CY-30,pop(t,55.3),o);place('cFilm',CX-X,CY+110,pop(t,55.5),o);
  const cl=t>=55.6?Math.max(0,Math.sin(P(t,55.6,.5)*Math.PI*2)):0;$('clap').setAttribute('transform',`rotate(${-18*cl} 10 64)`)}
 // 5) your page in a reel
 if(win(t,58.6,61.45)){const o=1-P(t,61.2,.25);
  place('ePhone',CX,CY-20,pop(t,58.65)*(YT?.95:1),o,Math.sin(t*2)*3);place('cPhone',CX,CY+(YT?150:170),pop(t,59.1),o);
  hearts.forEach((h,i)=>{const d=t-59.3-i*.35;if(d<0||d>1.6)return;h.style.display='block';h.style.opacity=clamp(1.6-d);
   h.style.transform=`translate(${CX+150+Math.sin(d*5+i)*30}px,${CY+80-d*260}px) translate(-50%,-50%) scale(${.6+d*.4})`})}
 // 6) final: follow + comment
 if(t>=61.45){const bx=YT?0:0;
  const f=pop(t,61.5),c=pop(t,61.75);const p1=t>=62.6&&t<62.95?.1*Math.sin(P(t,62.6,.35)*Math.PI):0,p2=t>=63.75&&t<64.1?.1*Math.sin(P(t,63.75,.35)*Math.PI):0;
  const done=t>=62.6;$('bFol').textContent=done?'✓ فالو شد':'+ فالو';
  place('bFol',CX+bx,CY-90,f*(1+p1+.03*Math.sin(t*6)),1);place('bCom',CX+bx,CY+70,c*(1+p2+.03*Math.sin(t*6+1.5)),1);
  for(const [t0,yy] of [[62.25,CY-90],[63.4,CY+70]]){if(t>=t0&&t<t0+.75){const u=P(t,t0,.35),v=P(t,t0+.35,.35);$('tap').style.display='block';
   $('tap').style.opacity=(1-v)*clamp(u*3);$('tap').style.transform=`translate(${CX+120-45+(1-eout(u))*140}px,${yy-45+(1-eout(u))*150}px) scale(${1+v*.8})`}}
  cf=confetti(t,61.5,CX,CY-40,1.1)||cf}
 if(!cf)confs.forEach(c=>c.style.display='none');
}
