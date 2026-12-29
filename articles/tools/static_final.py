import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import G, ORDER
from build_pages import write_pages, update_blog_and_sitemap, realize
arts={}
for i in ORDER:
    fig=json.load(open('/tmp/render_%s.json'%i))['fig']
    assert fig and fig.startswith('<figure class="ig">'), i
    h=G[i]['h'].replace('<figure class="fg2"></figure>',fig)
    arts[i]=realize(h)
write_pages(arts); update_blog_and_sitemap(); print('static pages written with figures')
