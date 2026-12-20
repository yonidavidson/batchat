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
targets={74616,82037,97802,122173,130463,131561,132543,165609,190173,201001,201694,246108,246109,246208,246866,248086,250347,255113}
for item in articles:
    print(item['id'],item['title'])
for item in articles:
    if 'FileInfo' in item['title']:
        f=inspect(item)['files'][0]
        with fetch(f['downloadUrl']) as src:
            for i,b in enumerate(src):
                if i<3 or b.split(b',')[0] in {str(t).encode() for t in targets}:print(b[:180])
for item in [a for a in articles if 'vocalizations files ' in a['title'] and 'FileInfo' not in a['title']][:4]:
    inspect(item)
