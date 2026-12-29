const {chromium}=require('playwright');const fs=require('fs');
const urls=[...fs.readFileSync(require('path').resolve(__dirname,'..','..','public','sitemap.xml'),'utf8').matchAll(/<loc>https:\/\/sumlymoney.com([^<]*)<\/loc>/g)].map(m=>m[1]);
(async()=>{const b=await chromium.launch();const ctx=await b.newContext({viewport:{width:411,height:900},reducedMotion:'reduce'});
/* the sandbox cannot reach Google; the live site loads the AdSense script, so answer it with an empty script here */
await ctx.route(/googlesyndication\.com/,r=>r.fulfill({status:200,contentType:'application/javascript',body:''}));
let bad=0;const res={};
for(const u of urls){const p=await ctx.newPage();const errs=[];p.on('pageerror',e=>errs.push(String(e).slice(0,160)));p.on('console',m=>{if(m.type()==='error')errs.push('c:'+m.text().slice(0,120))});p.on('requestfailed',r=>errs.push('rf:'+r.url().slice(-60)));
 const r=await p.goto('http://127.0.0.1:8123'+u);await p.waitForTimeout(500);
 const t=await p.evaluate(()=>({h1:(document.querySelector('h1')||{}).textContent,len:document.querySelector('#app').innerText.length,blog:[...document.querySelectorAll('a')].filter(a=>/money-checklist-2027|money-moves-by-age|which-account-first/.test(a.getAttribute('href')||'')).length}));
 res[u]=t;if(errs.length||r.status()!==200||t.len<200){bad++;console.log('BAD',u,r.status(),t.len,errs.join(' | '))}
 await p.close()}
console.log('checked',urls.length,'bad',bad);process.exitCode=bad?1:0;
for(const u of ['/blog/','/','/retirement-calculator/','/savings-calculator/','/guides/emergency-fund/','/about/'])console.log(u,JSON.stringify(res[u]));
await b.close()})();
