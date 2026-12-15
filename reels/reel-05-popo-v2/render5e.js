const {chromium}=require('playwright');const {spawn}=require('child_process');
(async()=>{const fps=30;const b=await chromium.launch();const yt=process.argv[2]=='yt';const p=await b.newPage({viewport:yt?{width:1920,height:1080}:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+process.cwd()+'/reel5e.html'+(yt?'?yt':''));await p.evaluate(()=>window.ready);
const TOTAL=await p.evaluate(()=>TOTAL);const N=Math.ceil(TOTAL*fps);
const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-framerate',''+fps,'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',yt?'video5e_yt.mp4':'video5e.mp4'],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<N;i++){await p.evaluate(t=>render(t),i/fps);const buf=await p.screenshot({type:'jpeg',quality:93});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once('drain',r));if(i%150==0)console.log('frame',i,'/',N)}
ff.stdin.end();await new Promise(r=>ff.on('close',r));await b.close();console.log('done')})();
