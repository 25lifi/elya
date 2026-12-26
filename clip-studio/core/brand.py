"""A brand profile: identity, pace, sound kit, facts it may state, and the words it must never show.
Each brand lives in brands/<id>/ and is kept apart from the others: its own stage, footage, sounds, briefs and output folder.
The guard runs on every text of a film (captions, spoken lines, labels, file names) before anything is rendered."""
import importlib.util, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class Brand:
    def __init__(self, bid):
        self.id = bid; self.dir = os.path.join(ROOT, 'brands', bid)
        if not os.path.isfile(os.path.join(self.dir, 'brand.json')): raise SystemExit(f'no such brand: {bid} (have: {", ".join(brands())})')
        self.p = json.load(open(os.path.join(self.dir, 'brand.json'), encoding='utf-8'))
        self.ban = re.compile('|'.join(self.p['banned']), re.I)
        self.claims = re.compile('|'.join(self.p.get('claims_banned', ['$^'])), re.I)
        self.allow = [re.compile(a, re.I) for a in self.p.get('numbers_allowed', [])]

    def scenes(self):
        spec = importlib.util.spec_from_file_location(f'scenes_{self.id}', os.path.join(self.dir, 'scenes.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

    def texts(self, obj, path=''):
        if isinstance(obj, str): yield path, obj
        elif isinstance(obj, dict):
            for k, v in obj.items(): yield from self.texts(v, f'{path}.{k}')
        elif isinstance(obj, list):
            for i, v in enumerate(obj): yield from self.texts(v, f'{path}[{i}]')

    def check(self, obj, where=''):
        """Stops the film when a text names another brand or a banned third party, makes a banned claim, or shows a number the profile does not allow.
        Returns notes that need a person's eye (prices, ordering) without stopping."""
        hits, notes = [], []
        for path, t in self.texts(obj):
            if self.ban.search(t): hits.append(f'{path}: names a banned party → {t[:90]}')
            last = re.search(r'\.(\w+)(?:\[\d+\])*$', path); shown = bool(last) and last.group(1) in ('html', 'text', 'say', 'speak', 'label', 'labels')      # only what a viewer reads or hears
            if not shown: continue
            flat = re.sub(r'<[^>]+>', ' ', t)
            if self.claims.search(flat): hits.append(f'{path}: a claim this brand does not make → {flat[:90]}')
            if self.p.get('numbers') == 'listed':
                rest = flat
                for a in self.allow: rest = a.sub(' ', rest)
                if re.search(r'[0-9٠-٩]', rest): hits.append(f'{path}: a number that is not on the brand\'s list of confirmed facts → {flat[:90]}')
            for label, rx in self.p.get('needs_ok', {}).items():
                if re.search(rx, flat, re.I): notes.append(f'{label}: {flat[:70]}')
        if hits: raise SystemExit(f'[{self.id}] brand guard stopped {where}:\n  ' + '\n  '.join(hits[:8]) + '\n' + self.p.get('rule', ''))
        return sorted(set(notes))


def brands():
    d = os.path.join(ROOT, 'brands'); return sorted(b for b in os.listdir(d) if os.path.isfile(os.path.join(d, b, 'brand.json')))
