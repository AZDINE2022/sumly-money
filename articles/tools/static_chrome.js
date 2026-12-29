// Extracts what the SPA adds after JavaScript (menu, footer, byline, sources, author card, home/quiz body)
// so that static_chrome.py can write it into the raw HTML. Output: /tmp/chrome_parts.json
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const PUB=path.resolve(__dirname,'..','..','public');
const guides=fs.readdirSync(PUB+'/guides').filter(d=>fs.existsSync(PUB+'/guides/'+d+'/index.html'));
const full=['/','/money-personality-quiz/'];
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:411,height:900},reducedMotion:'reduce'});
const out={pages:{}};
async function load(u){const p=await ctx.newPage();await p.goto('http://127.0.0.1:8123'+u);await p.waitForTimeout(1500);
 await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo(0,y);await new Promise(r=>setTimeout(r,30))}scrollTo(0,0)});await p.waitForTimeout(300);return p}
let p=await load('/');
out.sn=await p.evaluate(()=>document.querySelector('#sn').innerHTML);
out.ft=await p.evaluate(()=>document.querySelector('#ft').innerHTML);
out.ck=await p.evaluate(()=>document.querySelector('#ck').innerHTML);
out.pages['/']={main:await p.evaluate(()=>document.querySelector('main').innerHTML)};await p.close();
p=await load('/money-personality-quiz/');out.pages['/money-personality-quiz/']={main:await p.evaluate(()=>document.querySelector('main').innerHTML)};await p.close();
for(const g of guides){const u='/guides/'+g+'/';p=await load(u);
 out.pages[u]=await p.evaluate(()=>{const art=document.querySelector('article.art');if(!art)return null;
  const by=document.querySelector('p.by'),bcr=document.querySelector('nav.bcr');
  const h2=[...art.querySelectorAll('h2')].find(x=>/^Sources and further reading/.test(x.textContent));
  let src='';if(h2){let n=h2;while(n){src+=n.outerHTML;if(n.matches&&n.matches('aside.abx'))break;n=n.nextElementSibling}}
  return {by:by?by.outerHTML:'',bcr:bcr?bcr.outerHTML:'',src}});
 await p.close()}
fs.writeFileSync('/tmp/chrome_parts.json',JSON.stringify(out));
console.log('parts for',Object.keys(out.pages).length,'pages; sn',out.sn.length,'ft',out.ft.length);
await b.close()})();
