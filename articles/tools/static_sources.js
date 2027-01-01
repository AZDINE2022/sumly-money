// Writes the rendered Sources page into its raw HTML, so crawlers without JavaScript see every source.
// Runs inside publish.py, with the local server on port 8123.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const file=path.resolve(__dirname,'..','..','public','sources','index.html');
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:411,height:900},reducedMotion:'reduce'});
await ctx.route(/googlesyndication\.com/,r=>r.fulfill({status:200,contentType:'application/javascript',body:''}));
const p=await ctx.newPage();await p.goto('http://127.0.0.1:8123/sources/');await p.waitForSelector('#app li.sxc');
const inner=await p.evaluate(()=>{const a=document.querySelector('#app article').cloneNode(true);
 a.querySelectorAll('.srt,#srp').forEach(x=>x.remove());
 a.querySelectorAll('a[href^="#"]').forEach(l=>{const id=l.getAttribute('href').slice(1),u=window.SUMLY_URLS[id];if(u)l.setAttribute('href',u)});
 return a.innerHTML});
const s=fs.readFileSync(file,'utf8'),re=/(<article class="art g">)[\s\S]*?(<\/article><\/main>)/;
if(!re.test(s)){console.error('sources article not found');process.exit(1)}
fs.writeFileSync(file,s.replace(re,(m,x,y)=>x+'\n'+inner+'\n'+y));
console.log('sources page written:',(inner.match(/class="sxc"/g)||[]).length,'organisations');await b.close()})();
