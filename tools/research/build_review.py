"""Build the offline two-way reviewer with the existing browser model and audio.

Run python3 tools/research/build_review.py from the repository root.
Pass --check to verify the committed copy without writing anything.
"""
import argparse
import base64
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST = HERE.parents[1] / 'dist'
OUTPUT = DIST / 'research' / 'review.html'


def build():
    template = (HERE / 'review.template.html').read_text(encoding='utf-8')
    model = json.loads((DIST / 'colony.json').read_text(encoding='utf-8'))
    pcm = (DIST / 'colony.pcm').read_bytes()
    # Include the example clips, omitting the training audio that precedes them.
    start = model['examples'][0]['offset']
    for clip in model['examples']:
        if not start <= clip['offset'] < clip['offset'] + clip['length'] <= len(pcm) // 2:
            raise ValueError('An example lies outside the available PCM range')
        clip['offset'] -= start
    parts = {
        '@MODEL@': json.dumps(model, separators=(',', ':')),
        '@PCM@': base64.b64encode(pcm[start * 2:]).decode('ascii'),
        '@FEATURES@': (DIST / 'features.js').read_text(encoding='utf-8'),
        '@AUDIO@': (DIST / 'call-audio.js').read_text(encoding='utf-8'),
    }
    for marker, text in parts.items():
        if template.count(marker) != 1:
            raise ValueError(f'Expected a single {marker} marker')
        template = template.replace(marker, text)
    return template.encode('utf-8')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='Only check for stale or missing output')
    args = cli.parse_args()
    content = build()
    if OUTPUT.is_file() and OUTPUT.read_bytes() == content:
        print('Verified dist/research/review.html')
        return
    if args.check:
        cli.error('Missing or stale dist/research/review.html. Rebuild without --check.')
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(content)
    print('Built dist/research/review.html')


if __name__ == '__main__':
    main()
