// Copy the styles that app.js adds at run time into app.css, so the first paint (before app.js
// arrives) already has them. Without this, icons and pictures flash at full size on load.
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
const PUB=path.join(__dirname,'..','..','public');const CSS=PUB+'/wp-content/themes/sumly-money/assets/app.css';
const A='\n/* runtime-css */\n',Z='\n/* /runtime-css */\n';
(async()=>{let css=fs.readFileSync(CSS,'utf8');const i=css.indexOf(A);if(i>=0){css=css.slice(0,i)+css.slice(css.indexOf(Z)+Z.length);fs.writeFileSync(CSS,css)}
const urls=[...fs.readFileSync(PUB+'/sitemap.xml','utf8').matchAll(/<loc>https:\/\/sumlymoney\.com(\/[^<]*)<\/loc>/g)].map(m=>m[1]);
const b=await chromium.launch();const c=await b.newContext({viewport:{width:411,height:900}});
await c.route('**/*',r=>r.request().url().startsWith('http://127.0.0.1')?r.continue():r.abort());
const p=await c.newPage();const seen=new Set(),out=[];
for(const u of urls){const res=await p.goto('http://127.0.0.1:8123'+u);const raw=await res.text();await p.waitForTimeout(500);
 const blocks=await p.evaluate(()=>[...document.querySelectorAll('style')].map(s=>[s.textContent,[...(s.sheet?s.sheet.cssRules:[])].map(r=>r.cssText).join('\n')]));
 for(const [text,rules] of blocks){if(!rules||raw.includes(text)||seen.has(rules))continue;seen.add(rules);out.push(rules)}}
await b.close();fs.writeFileSync(CSS,css+A+out.join('\n')+Z);console.log('runtime css blocks',out.length,'bytes',out.join('\n').length)})();
