"""Check a brief against the reading gate from its plan alone, before any frame is rendered.
  python3 tools/readchk.py briefs/<brand>/<name>.json [more briefs…]
Prints each film's length and either "reading ok" or the lines that would fail (too short to read)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import cine, checks
for f in sys.argv[1:]:
    b = json.load(open(f, encoding='utf-8')); P = cine.plan(b, cine.Brand(b['brand'])); r = checks.reading(cine.sound_spec(P))
    print(b['name'], f'{P["dur"]:.2f}s', 'reading ok' if not r else 'FAIL: ' + '; '.join(r))
