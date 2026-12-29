const {chromium}=require('playwright');const fs=require('fs');
const path=require('path');const ROOT=path.resolve(__dirname,'..','..');const PUB=ROOT+'/public';
const logo=fs.readFileSync(__dirname+'/logo_inner.svg','utf8');
const ONLY_MISSING=!process.argv.includes('--all');
const items=fs.readdirSync(ROOT+'/articles/content').filter(f=>f.endsWith('.json')&&!f.startsWith('_')).map(f=>{const a=JSON.parse(fs.readFileSync(ROOT+'/articles/content/'+f,'utf8'));return Object.assign({},a.og,{out:PUB+'/wp-content/themes/sumly-money/assets/og/'+a.id+'.jpg'})}).filter(it=>!ONLY_MISSING||!fs.existsSync(it.out));
console.log('og images to make:',items.length);
const F='http://127.0.0.1:8123/wp-content/themes/sumly-money/assets/fonts/';
(async()=>{const b=await chromium.launch();
for(const it of items){
const html=`<html><head><style>
@font-face{font-family:B;src:url(${F}c7356b6e17.woff2);font-weight:400 800;font-stretch:75% 100%}
@font-face{font-family:J;src:url(${F}c22faa4c68.woff2);font-weight:400 800}
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:radial-gradient(900px 500px at 85% 0%,#12304f,#0A1827 60%);font-family:J;color:#fff;position:relative;overflow:hidden}
.logo{position:absolute;left:72px;top:60px;width:190px;height:62px}
.pill{position:absolute;left:72px;top:152px;background:#C6F432;color:#0A1827;font:700 24px B;padding:8px 20px;border-radius:30px}
.col{position:absolute;left:72px;top:262px;width:560px}.k{font:600 26px J;color:#74AEFF}
.t{margin-top:14px;font:700 62px/1.08 B;letter-spacing:-.5px}
.s{margin-top:20px;font:400 26px/1.35 J;color:#B5C4D6}
.card{position:absolute;left:676px;top:62px;width:452px;height:506px;border-radius:44px;background:#0E2240;border:2px solid #1b3a63;padding:44px}
.num{font:800 ${it.fs||84}px/1 B;color:#C6F432;margin-top:150px;letter-spacing:-1px}
.l{font:700 31px/1.2 B;margin-top:18px}
.bars{position:absolute;left:44px;top:44px;display:flex;gap:14px;align-items:flex-end;height:120px}.bars i{display:block;width:62px;border-radius:10px;background:#6AA6FF}
.bar1{position:absolute;left:0;bottom:0;width:600px;height:14px;background:#C6F432}.bar2{position:absolute;left:600px;bottom:0;width:600px;height:14px;background:#6AA6FF}
</style></head><body><svg class="logo" viewBox="0 0 1668 547">${logo}</svg>
<div class="pill">Guide</div><div class="col"><div class="k">${it.kicker}</div><div class="t">${it.title}</div><div class="s">${it.sub}</div></div>
<div class="card"><div class="bars"><i style="height:50px"></i><i style="height:80px;background:#C6F432"></i><i style="height:110px"></i></div><div class="num">${it.num}</div><div class="l">${it.line}</div></div>
<div class="bar1"></div><div class="bar2"></div></body></html>`;
const p=await b.newPage({viewport:{width:1200,height:630}});fs.writeFileSync(PUB+'/_og_tmp.html',html);await p.goto('http://127.0.0.1:8123/_og_tmp.html');await p.waitForTimeout(600);
await p.screenshot({path:it.out,type:'jpeg',quality:90});await p.close()}
await b.close();if(fs.existsSync(PUB+'/_og_tmp.html'))fs.unlinkSync(PUB+'/_og_tmp.html')})();
