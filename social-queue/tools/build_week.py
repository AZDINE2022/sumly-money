#!/usr/bin/env python3
"""Build one week of social content from a spec.
usage: python3 build_week.py ../weeks/2027-01-28.json [--out /tmp/week_2027-01-28] [--site ../../public]
Writes: <out>/meta.json  (Meta Business Suite posts: id,date,dmy,time,h12,images,text)
        <out>/x.json     (X threads: id,date,time,images(webp),t1,t2)
        <out>/<id>.jpg or <out>/<id>/s1..s5.jpg, webp copies for X
        <site>/pins/pinNN.jpg and ../weeks/<start>.pins.csv (Pinterest bulk-create file)
Prints lint problems and exits 1 if any."""
import json,os,sys,re,csv,glob,datetime
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import render
from PIL import Image
spec_path=os.path.abspath(sys.argv[1]); spec=json.load(open(spec_path))
a=sys.argv[2:]; out=None; site=os.path.join(HERE,'..','..','public')
if '--out' in a: out=a[a.index('--out')+1]
if '--site' in a: site=a[a.index('--site')+1]
out=out or f"/tmp/week_{spec['start']}"; os.makedirs(out,exist_ok=True)
BASE='https://sumlymoney.com/'
H12={'13:00':'01','16:00':'04','19:00':'07'}
BANNED='quietly leverage foster multifaceted prioritize delve crucial pivotal landscape testament underscore tapestry realm robust seamless elevate unlock game-changer'.split()
problems=[]
def lint(id_,field,t,meta=False,x=False):
    for w in BANNED:
        if re.search(r'\b'+w,t,re.I): problems.append(f'{id_} {field}: banned word {w}')
    if '\u2014' in t or '\u2013' in t: problems.append(f'{id_} {field}: dash')
    if re.search('[\U0001F300-\U0001FAFF\u2600-\u27BF]',t): problems.append(f'{id_} {field}: emoji')
    if '**' in t or '<b>' in t: problems.append(f'{id_} {field}: bold')
    if meta and re.search(r'https?://|www\.|\b\w+\.(com|org|gov|uk|net|co|ca)\b',t): problems.append(f'{id_} {field}: link in Meta text')
    if x:
        n=len(re.sub(r'https?://\S+','x'*23,t))
        if n>280: problems.append(f'{id_} {field}: {n} chars')
def url(slug,src,camp): return f"{BASE}{slug}/?utm_source={src}&utm_medium=social&utm_campaign={camp}"
metas=[]; xs=[]; pins=[]
for d in spec['days']:
    date=d['date']; mmdd=date[5:].replace('-',''); y,m,dd=date.split('-'); dmy=f'{dd}/{m}/{y}'
    k=0
    for it in d['items']:
        k+=1; id_=('c' if it['type']=='carousel' else 's')+mmdd+('' if it['type']=='carousel' else 'ab'[0 if it['time']=='13:00' else 1])
        if it['type']=='single':
            jp=f'{out}/{id_}.jpg'; render.single(dict(title=it['title'],panel=it['panel'],note=it['note']),jp)
            wp=f'{out}/{id_}.webp'; Image.open(jp).save(wp,'WEBP',quality=82)
            imgs=[jp]; ximgs=[wp]; camp='single'
        else:
            e=dict(slug=it['slug'],kind=it['kind'],country=it['country'],title=it['title'],sub=it['sub'],S=it['S'])
            imgs=render.render(e,f'{out}/{id_}'); ximgs=[]
            for i,p in enumerate(imgs[:4]):
                wp=p.replace('.jpg','.webp'); Image.open(p).save(wp,'WEBP',quality=82); ximgs.append(wp)
            camp='carousel'
        text=it['cap']+'\n\n'+it['cta']+'\n\n'+' '.join(it['tags'])+' #sumlymoney '
        metas.append(dict(id=id_,date=date,dmy=dmy,time=it['time'],h12=H12[it['time']],images=imgs,text=text))
        lead='Try the calculator: ' if it['kind']=='Calculator' else 'Full guide: '
        t2=it['x2']+'\n\n'+lead+url(it['slug'],'x',camp)
        xs.append(dict(id=id_,date=date,time=it['time'],images=ximgs,t1=it['x1'],t2=t2))
        lint(id_,'cap',text,meta=True); lint(id_,'x1',it['x1'],x=True); lint(id_,'x2',t2,x=True)
        for fld in ('title','note'):
            if fld in it: lint(id_,fld,it[fld])
        if len(text)>2200: problems.append(f'{id_}: caption over 2200')
        if len(it['tags'])+1>30: problems.append(f'{id_}: too many hashtags')
    for j,p in enumerate(d['pins']):
        pins.append((date,p))
os.makedirs(f'{site}/pins',exist_ok=True)
rows=[]; n=spec['pin_base']
for date,p in pins:
    name=f'pin{n:02d}.jpg'; render.pin(f'{site}/pins/{name}',p['kind'],p['title'],p['line'])
    lint(name,'title',p['title']); lint(name,'desc',p['desc'])
    if len(p['desc'])>500: problems.append(f'{name}: description over 500')
    if len(p['title'])>100: problems.append(f'{name}: title over 100')
    rows.append({'Title':p['title'],'Media URL':f'{BASE}pins/{name}','Pinterest board':p['board'],'Thumbnail':'','Description':p['desc'],
                 'Link':url(p['slug'],'pinterest','pins'),'Publish date':f"{date}T{p['time']}:00",'Keywords':''})
    n+=1
cp=os.path.join(os.path.dirname(spec_path),spec['start']+'.pins.csv')
with open(cp,'w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump(metas,open(f'{out}/meta.json','w'),indent=1,ensure_ascii=False); json.dump(xs,open(f'{out}/x.json','w'),indent=1,ensure_ascii=False)
# number audit: every number in captions must appear in the site's own text
corp=''
for f in glob.glob(f'{site}/**/index.html',recursive=True):
    corp+=re.sub(r'<[^>]+>',' ',open(f,errors='ignore').read())
miss=set()
for it in [i for d in spec['days'] for i in d['items']]:
    for t in re.findall(r'\d[\d,]*(?:\.\d+)?%?',it['cap']+' '+it['x1']+' '+it['x2']+' '+it['title']):
        t=t.rstrip(',')
        if len(t.replace(',',''))>=3 and t not in corp: miss.add(t)
if miss: problems.append('numbers not found on the site: '+', '.join(sorted(miss)))
print(f'{len(metas)} Meta posts, {len(xs)} X threads, {len(rows)} pins -> {out}')
for p in problems: print('PROBLEM',p)
sys.exit(1 if problems else 0)
