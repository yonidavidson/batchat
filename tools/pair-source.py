"""Rebuild the CC0 time-aligned listening room examples from the original Figshare ZIP.
Only the central directory and selected members are needed. No external packages.
"""
import csv, hashlib, io, json, pathlib, time, urllib.request, wave, zipfile
from collections import defaultdict

def fetch(url, headers=None):
    for n in range(3):
        try:
            return urllib.request.urlopen(urllib.request.Request(url,headers=headers or {}),timeout=75)
        except OSError:
            if n==2:raise
            time.sleep(2+n)

def file_info(article):
    with fetch('https://api.figshare.com/v2/articles/'+str(article)) as f:
        info=json.load(f)
    assert info['license']['name']=='CC0'
    entry,=info['files']
    print(entry['name'],entry['id'],entry['size'])
    return entry

def csv_rows(article):
    entry=file_info(article)
    with fetch(entry['download_url']) as f:
        data=f.read()
    assert hashlib.md5(data).hexdigest()==entry['computed_md5']
    return csv.reader(io.StringIO(data.decode('utf-8-sig')))

class Source(io.RawIOBase):
    def __init__(self,meta):
        self.url,self.size=meta['download_url'],meta['size']
        self.p=0
        self.start=-1
        self.cache=b''
    def seekable(self):return True
    def tell(self):return self.p
    def seek(self,n,whence=0):
        self.p=(0,self.p,self.size)[whence]+n
        return self.p
    def read(self,n=-1):
        if n<0:n=self.size-self.p
        if not n or self.p>=self.size:return b''
        if self.p<self.start or self.p+n>self.start+len(self.cache):
            self.start=max(0,self.p-8192)
            end=min(self.size,self.p+max(n,2**18))
            assert self.start<end and end-self.start<30*2**20
            with fetch(self.url,{'Range':f'bytes={self.start}-{end-1}','Accept-Encoding':'identity'}) as f:
                print('Reading',self.start,end,f.status,f.headers.get('Content-Range'))
                assert f.status==206 and f.headers['Content-Range'].startswith('bytes '+str(self.start)+'-')
                self.cache=f.read()
        i=self.p-self.start
        result=self.cache[i:i+n]
        self.p+=len(result)
        return result

annotations=csv_rows(4555903)
next(annotations)
byfile=defaultdict(list)
for r in annotations:
    if r:byfile[int(r[0])].append(list(map(int,r)))
events=[]
for fid,rows in sorted(byfile.items()):
    rows.sort(key=lambda x:x[8])
    for a,b in zip(rows,rows[1:]):
        if min(a[1:4])>0 and b[3]>0 and a[1]!=a[2] and a[1:3]==b[2:0:-1] and a[9]<b[8]:
            events.append([fid,a[1],a[2],a[3],b[3],a[8],a[9],b[8],b[9]])
print('Transitions',len(events))
assert len(events)==22 and len(set(x[0] for x in events))==18
targets={a[0] for a in events}
rows=csv_rows(4555897)
next(rows)
names={int(r[0]):[r[2],r[3]] for r in rows if r and int(r[0]) in targets}
assert set(names)==targets
meta=file_info(4556095)
assert meta['name']=='files220.zip'
try:
    z=zipfile.ZipFile(Source(meta))
except (OSError,AssertionError,zipfile.BadZipFile):
    print('Using the original archive with a full checksum check')
    assert meta['size']<5000000000
    md5=hashlib.md5()
    with fetch(meta['download_url']) as f, open('colony.zip','wb') as o:
        for block in iter(lambda:f.read(2**20),b''):
            o.write(block);md5.update(block)
    assert md5.hexdigest()==meta['computed_md5']
    z=zipfile.ZipFile('colony.zip')
print(z.namelist()[:5])
out=pathlib.Path('dist')
index={}
with (out/'turns.bin').open('wb') as stream:
    for fid,(name,folder) in sorted(names.items()):
        if folder!='files220':continue
        member,=[k for k in z.namelist() if k.split('/')[-1].lower()==name.lower()]
        payload=z.read(member)
        with wave.open(io.BytesIO(payload)) as f:
            print(fid,member,f.getparams())
            assert f.getframerate()==250000 and f.getsampwidth()==2 and f.getnchannels()==1
            assert f.getnframes()>=max(x[-1] for x in events if x[0]==fid)
            index[fid]=[stream.tell()//2,f.getnframes(),hashlib.sha256(payload).hexdigest()]
            stream.write(f.readframes(f.getnframes()))
assert len(index)==6
(out/'pairs.json').write_text(json.dumps(dict(events=events,names=names,index=index,source=meta['id'],digest=hashlib.sha256((out/'turns.bin').read_bytes()).hexdigest()),separators=(',',':')))
