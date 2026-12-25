"""Read the public, CC0 Prat et al. 2017 source tables, one interaction per file."""
import csv
import hashlib
import io
import json
import time
import urllib.request
from collections import Counter, defaultdict


def download(url, target, checksum=None):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                digest = hashlib.md5()
                target.seek(0)
                target.truncate()
                for block in iter(lambda: response.read(2**20), b''):
                    target.write(block)
                    digest.update(block)
                if checksum and digest.hexdigest() != checksum:
                    raise IOError('Figshare checksum failed')
                target.seek(0)
                return target
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def entry(article):
    meta = json.load(download('https://api.figshare.com/v2/articles/' + str(article), io.BytesIO()))
    assert meta['license']['name'] == 'CC0'
    info, = meta['files']
    print(info['name'], info['id'], info['size'], info['computed_md5'])
    return info


def table(article):
    info = entry(article)
    data = download(info['download_url'], io.BytesIO(), info['computed_md5'])
    rows = csv.reader(io.TextIOWrapper(data, encoding='utf-8-sig'))
    print(next(rows))
    return rows


def sources():
    labels = defaultdict(list)
    for r in table(4555903):
        if r:
            labels[int(r[0])].append(tuple(map(int, r)))
    groups = defaultdict(list)
    for r in table(4555897):
        if not r or len(labels.get(int(r[0]), [])) != 1:
            continue
        row, = labels[int(r[0])]
        if row[9] - row[8] + 1 >= 50000:
            groups[r[3]].append((r[2], row))
    return groups


if __name__ == '__main__':
    for key, rows in sorted(sources().items()):
        counts = Counter(r[3] for _, r in rows)
        print(key, len(rows), rows[0][0], sorted(counts.items()))
