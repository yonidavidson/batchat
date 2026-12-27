"""Resolve Prat et al. CC0 volumes for the held-out summer groups.

These volumes predate the v33 juvenile recordings. Reuse the same extractor,
including its checksum, license, annotation, voice and duration checks.
"""
import io
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'four'))
from prepare import ARTICLES, process
from colony import download

COLLECTION = 'https://api.figshare.com/v2/collections/3666502/articles?page_size=100'
VOLUMES = range(101, 107)


def resolve(volume):
    if volume not in VOLUMES:
        raise ValueError('Expected a summer volume from 101 to 106')
    articles = json.load(download(COLLECTION, io.BytesIO()))
    # Use a matching title as a hint. Always verify the actual archive name.
    candidates = sorted(articles, key=lambda a: (str(volume) not in a['title'], a['id']))
    for a in candidates:
        numbers = re.findall(r'(?<![0-9])(?:10[1-6]|2[0-2][0-9])(?![0-9])', a['title'])
        if numbers and str(volume) not in numbers:
            continue
        article = int(a['id'])
        meta = json.load(download('https://api.figshare.com/v2/articles/' + str(article),
                                  io.BytesIO()))
        if [f['name'] for f in meta['files']] == [f'files{volume}.zip']:
            return article
    raise ValueError(f'Could not locate files{volume}.zip in collection 3666502')


if __name__ == '__main__':
    volume = int(sys.argv[1])
    ARTICLES[volume] = resolve(volume)
    print('Verified archive ID', volume, ARTICLES[volume], flush=True)
    process(volume)
