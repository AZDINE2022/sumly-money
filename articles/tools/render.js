const {chromium}=require('playwright');
const fs=require('fs');
const ids=process.argv.slice(2);
(async()=>{const b=await chromium.launch();const out={};
for(const id of ids){
 const ctx=await b.newContext({viewport:{width:411,height:900},reducedMotion:'reduce'});const p=await ctx.newPage();
 const errs=[];p.on('pageerror',e=>errs.push(String(e).slice(0,200)));p.on('console',m=>{if(m.type()==='error')errs.push('console:'+m.text().slice(0,160))});
 await p.goto('http://127.0.0.1:8123/guides/'+id+'/');await p.waitForTimeout(1500);
 await p.evaluate(async()=>{for(let y=0;y<document.body.scrollHeight;y+=600){scrollTo(0,y);await new Promise(r=>setTimeout(r,40))}scrollTo(0,0)});await p.waitForTimeout(500);
 const r=await p.evaluate(()=>{const a=document.querySelector('article.art');return {h1:(document.querySelector('h1')||{}).textContent,title:document.title,art:a?a.innerHTML:null,hasFig:!!document.querySelector('figure.ig'),fig:(document.querySelector('figure.ig')||{}).outerHTML,ig:!!document.querySelector('figure.ig svg'),fg2:document.querySelector('figure.fg2')?document.querySelector('figure.fg2').innerHTML.length:null,rt:document.documentElement.getAttribute('data-rt'),h:document.documentElement.scrollHeight,related:[...document.querySelectorAll('a')].filter(a=>/guides\//.test(a.getAttribute('href')||'')||/^#/.test(a.getAttribute('href')||'')).length}});
 out[id]=r;console.log(id,'h1=',r.h1,'| art',r.art&&r.art.length,'| ig',r.hasFig,r.ig,'| fg2',r.fg2,'| height',r.h,'| errs',errs.join(' || '));
 await p.screenshot({path:'/tmp/shot_'+id+'.png',fullPage:false});
 await p.screenshot({path:'/tmp/full_'+id+'.png',fullPage:true});
 fs.writeFileSync('/tmp/render_'+id+'.json',JSON.stringify(r));
 await ctx.close();}
await b.close()})();
