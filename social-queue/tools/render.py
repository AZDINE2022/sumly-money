import os
HERE=os.path.dirname(os.path.abspath(__file__))
from PIL import Image, ImageDraw, ImageFont
NAVY=(10,24,39); CARD=(18,43,69); INK=(234,241,248); LIME=(198,244,50); BLUE=(106,166,255); MUTED=(160,182,205)
W,H=1080,1350; M=80
logo=Image.open(os.path.join(HERE,'logo.png')).convert('RGBA')
def font(path,size,axes=None):
    f=ImageFont.truetype(os.path.join(HERE,path),size)
    if axes:
        try: f.set_variation_by_axes(axes)
        except Exception: pass
    return f
def wrap(d,text,f,maxw):
    words=text.split(); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines
def base(n,total=5):
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,14],fill=LIME)
    s=0.34 if n>1 else 0.42
    L=logo.resize((int(781*s),int(256*s)),Image.LANCZOS); im.paste(L,(M,70),L)
    # progress dots
    r=9; gap=34; x0=W-M-(total*gap-gap+2*r)
    y=H-96
    for i in range(total):
        cx=x0+r+i*gap
        d.ellipse([cx-r,y-r,cx+r,y+r],fill=LIME if i==n-1 else CARD)
    ff=font('font0.ttf',36,[600]); d.text((M,H-118),'sumlymoney.com',font=ff,fill=INK)
    return im,d
def fit(d,text,path,maxw,maxlines,start,minsize,axes=None):
    size=start
    while True:
        f=font(path,size,axes); lines=wrap(d,text,f,maxw)
        if len(lines)<=maxlines or size<=minsize: return f,lines,size
        size-=4
def chip(d,x,y,text,fill,fg):
    c=font('font0.ttf',34,[700]); tw=d.textlength(text,font=c)
    d.rounded_rectangle([x,y,x+tw+56,y+64],radius=32,fill=fill); d.text((x+28,y+10),text,font=c,fill=fg)
    return x+tw+56
def cover(e,path):
    im,d=base(1)
    x=chip(d,M,380,e['kind'],LIME,NAVY)
    chip(d,x+16,380,e['country'],CARD,INK)
    f,lines,size=fit(d,e['title'],'font1.ttf',W-2*M,4,84,136)
    y=500
    for ln in lines: d.text((M,y),ln,font=f,fill=INK); y+=int(size*1.1)
    sf=font('font0.ttf',46,[500]); y+=18
    for ln in wrap(d,e['sub'],sf,W-2*M)[:2]: d.text((M,y),ln,font=sf,fill=BLUE); y+=64
    # swipe cue
    sw=font('font0.ttf',40,[600]); t='Swipe for the numbers'
    tw=d.textlength(t,font=sw); xr=W-M
    d.text((xr-tw-54,H-300),t,font=sw,fill=LIME)
    cx=xr-20; cy=H-300+26
    d.line([cx-10,cy-16,cx+6,cy,cx-10,cy+16],fill=LIME,width=6,joint='curve')
    im.save(path,quality=92)
def inner(e,n,s,path):
    head,big,body=s
    im,d=base(n)
    d.text((W-M-d.textlength(f'{n} / 5',font=font('font0.ttf',34,[500])),86),f'{n} / 5',font=font('font0.ttf',34,[500]),fill=MUTED)
    hf,hl,hs=fit(d,head,'font0.ttf',W-2*M,6,62,42,[600])
    # measure total height
    bf,bl,bs=fit(d,big,'font1.ttf',W-2*M,1,230,88)
    bodyf=font('font0.ttf',44,[450]); bol=wrap(d,body,bodyf,W-2*M)[:5]
    th=len(hl)*int(hs*1.3)+30+int(bs*1.05)+30+len(bol)*62
    y=max(260,(H-th)//2)
    for ln in hl: d.text((M,y),ln,font=hf,fill=INK); y+=int(hs*1.3)
    y+=30
    d.text((M,y),big,font=bf,fill=LIME); y+=int(bs*1.05)+30
    for ln in bol: d.text((M,y),ln,font=bodyf,fill=BLUE); y+=62
    im.save(path,quality=92)
def cta(e,path):
    im,d=base(5)
    y=380
    d.text((M,y),'Run it with your own numbers' if e['kind']=='Calculator' else 'Read the worked example and the full guide',font=font('font0.ttf',44,[600]),fill=BLUE); y+=100
    f,lines,size=fit(d,e['title'],'font1.ttf',W-2*M,4,72,100)
    for ln in lines: d.text((M,y),ln,font=f,fill=INK); y+=int(size*1.1)
    y+=44
    pf=font('font0.ttf',54,[700]); t='sumlymoney.com'; tw=d.textlength(t,font=pf)
    d.rounded_rectangle([M,y,M+tw+64,y+96],radius=48,fill=LIME); d.text((M+32,y+18),t,font=pf,fill=NAVY)
    y+=124
    pth='/'+e['slug']+'/'
    qf,ql,qs=fit(d,pth,'font0.ttf',W-2*M,1,44,26,[600])
    d.text((M,y),pth,font=qf,fill=LIME); y+=90
    sf=font('font0.ttf',42,[450])
    for ln in wrap(d,'Save this post to come back to the numbers.',sf,W-2*M): d.text((M,y),ln,font=sf,fill=MUTED); y+=60
    im.save(path,quality=92)
def render(e,outdir):
    os.makedirs(outdir,exist_ok=True)
    ps=[f'{outdir}/s1.jpg']; cover(e,ps[0])
    for i,s in enumerate(e['S']):
        p=f'{outdir}/s{i+2}.jpg'; inner(e,i+2,s,p); ps.append(p)
    p=f'{outdir}/s5.jpg'; cta(e,p); ps.append(p)
    return ps

# ---------------------------------------------------------------- singles and pins (week builder)
def _sbase():
    im=Image.new('RGB',(W,H),NAVY); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,14],fill=LIME)
    L=logo.resize((int(781*0.36),int(256*0.36)),Image.LANCZOS); im.paste(L,(M,64),L)
    return im,d
def _head(d,text,y,size=82,maxw=W-2*M,color=INK):
    f,ls,sz=fit(d,text,'font1.ttf',maxw,4,size,60)
    for ln in ls: d.text((M,y),ln,font=f,fill=color); y+=int(sz*1.1)
    return y
def _label(d,x,y,t,fill=MUTED,size=36,w=500):
    d.text((x,y),t,font=font('font0.ttf',size,[w]),fill=fill)
COL={'LI':LIME,'BL':BLUE,'MU':MUTED}
def single(sp,path):
    """sp: title, panel{caption, bars:[[label,value,text,col]] or stats:[[big,label,col]x2]}, note, foot"""
    im,d=_sbase()
    _head(d,sp['title'],190)
    pan=[M,640,W-M,1130]; d.rounded_rectangle(pan,radius=36,fill=CARD)
    p=sp['panel']; x0=M+44; maxw=W-2*M-88
    _label(d,x0,676,p['caption'],MUTED,32)
    if 'bars' in p:
        mx=max(b[1] for b in p['bars']); n=len(p['bars'])
        if n<=2: gap,lsz,off,bh=170,38,54,58
        elif n==3: gap,lsz,off,bh=122,36,48,54
        else: gap,lsz,off,bh=94,32,40,46
        y=736
        for lab,val,txt,col in p['bars']:
            _label(d,x0,y,lab,INK,lsz,600)
            bw=max(160,int(maxw*val/mx)); d.rounded_rectangle([x0,y+off,x0+bw,y+off+bh],radius=bh//2,fill=COL[col])
            tf=font('font0.ttf',lsz+2,[700]); tw=d.textlength(txt,font=tf)
            ty=y+off+(bh-lsz-2)//2-4
            if tw+40<bw: d.text((x0+bw-tw-24,ty),txt,font=tf,fill=NAVY)
            else: d.text((x0+bw+16,ty),txt,font=tf,fill=INK)
            y+=gap
    else:
        tw=(maxw-24)//2
        for i,(big,lab,col) in enumerate(p['stats']):
            x=x0+i*(tw+24); d.rounded_rectangle([x,740,x+tw,1060],radius=28,fill=(12,31,50))
            bf,bl,bs=fit(d,big,'font1.ttf',tw-40,1,120,56)
            d.text((x+24,790),big,font=bf,fill=COL[col]); 
            lf=font('font0.ttf',36,[500]); yy=790+int(bs*1.25)
            for ln in wrap(d,lab,lf,tw-48)[:4]: d.text((x+24,yy),ln,font=lf,fill=INK); yy+=48
    nf,_nl,_ns=fit(d,sp['note'],'font0.ttf',W-2*M,1,34,22,[500]); d.text((M,H-190+(34-_ns)//2),sp['note'],font=nf,fill=MUTED)
    d.rounded_rectangle([M,H-130,W-M,H-50],radius=40,fill=LIME)
    cta='Free on sumlymoney.com'; cf=font('font0.ttf',40,[700]); cw=d.textlength(cta,font=cf)
    d.text(((W-cw)/2,H-130+20),cta,font=cf,fill=NAVY)
    im.save(path,quality=92)
PW,PH=1000,1500
def pin(path,kind,title,line):
    im=Image.new('RGB',(PW,PH),NAVY); d=ImageDraw.Draw(im)
    d.rectangle([0,0,PW,14],fill=LIME)
    L=logo.resize((int(781*0.42),int(256*0.42)),Image.LANCZOS); im.paste(L,(70,70),L)
    chipf=font('font0.ttf',34,[700]); tw=d.textlength(kind,font=chipf)
    d.rounded_rectangle([70,390,70+tw+56,390+64],radius=32,fill=LIME); d.text((70+28,390+10),kind,font=chipf,fill=NAVY)
    size=128
    while True:
        tf=font('font1.ttf',size,None); lines=wrap(d,title,tf,PW-140)
        if len(lines)<=4 and size>=84 or len(lines)<=3: break
        size-=6
    y=510
    for ln in lines: d.text((70,y),ln,font=tf,fill=INK); y+=int(size*1.08)
    sf=font('font0.ttf',46,[500]); y+=28
    for ln in wrap(d,line,sf,PW-140)[:3]: d.text((70,y),ln,font=sf,fill=BLUE); y+=64
    d.rounded_rectangle([70,PH-250,PW-70,PH-150],radius=50,fill=LIME)
    cta='Free on sumlymoney.com'; cf=font('font0.ttf',44,[700]); cw=d.textlength(cta,font=cf)
    d.text(((PW-cw)/2,PH-250+26),cta,font=cf,fill=NAVY)
    im.save(path,quality=90)
