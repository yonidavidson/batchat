"""Inspect the public Figshare catalogue for the original synchronized colony recordings."""
import json, re, urllib.request, pathlib, subprocess, hashlib, shutil
def fetch(url):
    return urllib.request.urlopen(url, timeout=90)
base='https://api.figshare.com/v2/'
def catalogue(path):
    with fetch(base+path) as f:
        return json.load(f)
articles=catalogue('collections/3666502/articles?page_size=1000')
print('Articles',len(articles))
for item in articles:
    if re.search(r'0?7[456]|0?82|0?98|246|[Aa]nnotations|FileInfo',item['title']):
        print(item['id'], item['title'])
def inspect(item):
    data=catalogue('articles/'+str(item['id']))
    print(item['title'],data['license'])
    files=data['files']
    print('Files',len(files),[(x['id'],x['name'],x['size']) for x in files[:6]])
    return data
for suffix in ['75','98']:
    matched=[item for item in articles if re.search(r'files\s+0?'+suffix+r'\b',item['title'],re.I)]
    if not matched: continue
    meta=inspect(matched[0])
    if len(meta['files'])!=1: continue
    f=meta['files'][0]
    if not (f['name'].lower().endswith('.7z') and f['size']<700000000):continue
    with fetch(f['downloadUrl']) as src,open('source.7z','wb') as dst:shutil.copyfileobj(src,dst)
    assert hashlib.md5(pathlib.Path('source.7z').read_bytes()).hexdigest()==f['computed_md5']
    files=subprocess.check_output(['7z','l','-ba','source.7z'],text=True).splitlines()
    print('Contents',len(files),files[:2],files[-2:])
    print([x for x in files if re.search(r'74616|97802|82037',x)][:6])
if not any('75' in a['title'] for a in articles):print([a['title'] for a in articles[:15]])
