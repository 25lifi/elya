"""Brand guard for every production step: refuses content that names a banned third party (see /brand-rules.json)."""
import json, os, re
_R = json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'brand-rules.json'), encoding='utf-8'))
BAN = re.compile('|'.join(_R['banned']), re.I)
def find(obj, path=''):
    if isinstance(obj, str): return [(path, obj)] if BAN.search(obj) else []
    if isinstance(obj, dict): return [x for k, v in obj.items() for x in find(v, f'{path}.{k}')]
    if isinstance(obj, list): return [x for i, v in enumerate(obj) for x in find(v, f'{path}[{i}]')]
    return []
def check(obj, where=''):
    hits = find(obj)
    if hits: raise SystemExit(f'brand rule: {where} mentions a banned third party -> ' + '; '.join(f'{p}: {t[:80]}' for p, t in hits[:5]) + '\n' + _R['rule'])
