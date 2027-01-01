#!/usr/bin/env python3
"""Build and verify the whole article set. Run from anywhere:
   python3 articles/tools/publish.py [--ids id1 id2]   (default: all articles)
Steps: update app.js block -> write pages (first pass) -> render in headless Chrome -> write pages with figures
       -> asset version -> og images (missing only) -> crawl the sitemap. Exit code 1 if anything is wrong."""
import subprocess, sys, os, time, signal, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import ROOT, PUB, ORDER
def sh(cmd, **kw):
    print('$', cmd if isinstance(cmd, str) else ' '.join(cmd)); r = subprocess.run(cmd, shell=isinstance(cmd, str), **kw)
    if r.returncode: print('FAILED', cmd); stop(); sys.exit(1)
    return r
node_root = subprocess.run('npm root -g', shell=True, capture_output=True, text=True).stdout.strip()
env = dict(os.environ, NODE_PATH=node_root + ':' + os.environ.get('NODE_PATH', ''))
srv = None
def stop():
    if srv and srv.poll() is None: srv.terminate()
ids = sys.argv[sys.argv.index('--ids') + 1:] if '--ids' in sys.argv else ORDER
sh([sys.executable, HERE + '/build_new.py'])
sh([sys.executable, HERE + '/build_pages.py'])
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8123', '--bind', '127.0.0.1', '--directory', PUB], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.5)
try:
    sh(['node', HERE + '/render.js'] + ORDER, env=env)
    sh([sys.executable, HERE + '/static_final.py'])
    sh(['node', HERE + '/static_chrome.js'], env=env)
    sh([sys.executable, HERE + '/static_chrome.py'])
    sh(['node', HERE + '/static_sources.js'], env=env)
    sh([sys.executable, HERE + '/apply_seo.py'])
    sh([sys.executable, HERE + '/apply_images.py'])
    sh([sys.executable, HERE + '/apply_favorites.py'])
    sh(['node', HERE + '/static_css.js'], env=env)
    sh([sys.executable, HERE + '/finalize.py'])
    sh([sys.executable, HERE + '/check_dups.py'])
    sh(['node', HERE + '/og.js'], env=env)
    sh(['node', HERE + '/crawl.js'], env=env)
finally:
    stop()
print('OK: build verified')
