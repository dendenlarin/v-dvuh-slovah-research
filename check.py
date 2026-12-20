"""Сверка форматов и подсчёт покрытия. Python 3.10+."""
import csv
import json
import re
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

root = Path(__file__).resolve().parent
data = json.loads((root / 'daily.json').read_bytes())
with (root / 'daily.csv').open(encoding='utf-8') as file:
    rows = list(csv.DictReader(file))
ids = set()
days = Counter()
fields = 'event_id date region kind word sentiment confidence domains retained_domains'.split()
for a, b in zip(data, rows, strict=True):
    assert list(a) == list(b) == fields
    assert {k: '' if v is None else str(v) for k, v in a.items()} == b
    key = a['event_id']
    assert key == a['date'] + '_' + a['region'] and key not in ids
    ids.add(key)
    days[date.fromisoformat(a['date'])] += 1
    assert re.fullmatch('ru-([0-9]{2}|dnr|lnr|khe|zap)', a['region'])
    assert a['kind'] in {'topic', 'digest', 'primary_notice', 'news'}
    assert not a['word'] or re.fullmatch('[А-Яа-яЁё][А-Яа-яЁё-]{0,39}(?: [А-Яа-яЁё][А-Яа-яЁё-]{0,39}){0,2}', a['word'])
    assert -1 <= a['sentiment'] <= 1
    assert a['confidence'] is None or 0 <= a['confidence'] <= 1
    assert type(a['domains']) is int and a['domains'] >= 0
    assert type(a['retained_domains']) is int and 0 <= a['retained_domains'] <= a['domains']
print('После фильтра', sorted(Counter(a['retained_domains'] for a in data).items()))
assert len({r['region'] for r in data}) == 89 and set(days.values()) == {89}
assert max(days) - min(days) == timedelta(days=len(days)-1)
print(min(days), max(days), len(days), len(ids), sum(bool(r['word']) for r in data))
print('Распределение числа доменов', sorted(Counter(a['domains'] for a in data).items()))
