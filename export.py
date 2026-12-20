"""Экспорт только собственной разметки, без ссылок и цитат."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit


def held(host, excluded):
    parts = host.split('.')
    return any(hashlib.sha256('.'.join(parts[i:]).encode()).hexdigest() in excluded for i in range(len(parts)))


def rows(folder, excluded):
    for path in sorted(folder.glob('*.json')):
        day = json.loads(path.read_bytes())
        if day['date'] != path.stem or len(day['regions']) != 89:
            raise ValueError(path)
        for unit, card in sorted(day['regions'].items()):
            evidence = card.get('articles', []) + [a for e in card.get('events', []) for a in e['articles']]
            hosts = {(urlsplit(a['url']).hostname or '').removeprefix('www.') for a in evidence}
            hosts -= {'', 'news.google.com'}
            retained = {h for h in hosts if not held(h, excluded)}
            word = card.get('word') or ''
            if not re.fullmatch('[А-Яа-яЁё][А-Яа-яЁё-]{0,39}(?: [А-Яа-яЁё][А-Яа-яЁё-]{0,39}){0,2}', word):
                word = ''
            yield dict(event_id=f'{path.stem}_{unit}', date=path.stem, region=unit,
                       kind=card['coverage_kind'], word=word, sentiment=card.get('sentiment'),
                       confidence=card.get('confidence'), domains=len(hosts), retained_domains=len(retained))


def export(folder, out, policy):
    excluded = set(json.loads(policy.read_bytes()))
    if not excluded or not all(isinstance(d, str) and re.fullmatch("[a-f0-9]{64}", d) for d in excluded):
        raise ValueError('Нужен список исключений')
    data = list(rows(folder, excluded))
    out.mkdir(exist_ok=True, parents=True)
    with (out / 'daily.csv').open('w', newline='', encoding='utf-8') as file:
        writer = csv.DictWriter(file, fieldnames=data[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    (out / 'daily.json').write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    export(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
