import hashlib,glob,re,shutil,os
import os
PUB=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','public'))
APP=PUB+'/wp-content/themes/sumly-money/assets/app.js'
new=hashlib.sha1(open(APP,'rb').read()).hexdigest()[:10]
css=hashlib.sha1(open(APP[:-2]+'css','rb').read()).hexdigest()[:10]
n=0
for f in glob.glob(PUB+'/**/*.html',recursive=True):
    s=open(f,encoding='utf8').read()
    t=re.sub(r'app\.js\?ver=[0-9a-f]{10}','app.js?ver='+new,s)
    t=re.sub(r'app\.css\?ver=[0-9a-f]{10}','app.css?ver='+css,t)
    if t!=s: open(f,'w',encoding='utf8').write(t); n+=1
print('ver',new,'updated',n)
