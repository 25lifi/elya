"""Writes ../site/demos/_app/LICENSES.txt: every open-source package shipped in the Élya bundles, with its licence text.
Runs at the end of build.sh, so the notices always match what was built."""
import json, pathlib, hashlib
R = pathlib.Path(__file__).resolve().parent; NM = R/'node_modules'
root = json.loads((R/'package.json').read_text())
seen = {}; todo = list(root['dependencies'])
while todo:
    n = todo.pop()
    if n in seen: continue
    pj = NM/n/'package.json'
    if not pj.exists(): continue
    p = json.loads(pj.read_text()); seen[n] = p
    todo += list(p.get('dependencies', {}))
texts = {}; rows = []
for n in sorted(seen):
    p = seen[n]; lic = p.get('license') or (p.get('licenses') or [{}])[0].get('type', 'see package')
    f = next((x for x in sorted((NM/n).glob('LICEN[CS]E*')) if x.is_file()), None)
    t = f.read_text(errors='replace').strip() if f else ''
    h = hashlib.sha1(' '.join(t.split()).encode()).hexdigest()[:8] if t else ''
    if t and h not in texts: texts[h] = (n, t)
    rows.append(f"{n} {p.get('version','')} — {lic}" + (f" — text [{h}]" if h else ''))
out = ["Open-source software used by the Élya site and its demo sites", "=" * 62, "",
       "Each package below is used under its own licence. Élya's own design, copy and 3D scenes are not open source.", "",
       *rows, "",
       "React Bits components (src/bits) — MIT + Commons Clause — text [bits]",
       "Fonts — IBM Plex Sans Arabic, Alexandria, Cormorant Garamond and the demo fonts — SIL Open Font License 1.1",
       "  (licence files: /assets/fonts/LICENSE-*.txt, list in /demos/_fonts/README.txt)", "",
       "GSAP is used under GreenSock's standard no-charge licence: https://gsap.com/standard-license", "", "=" * 62, ""]
for h, (n, t) in texts.items(): out += [f"[{h}] licence text as shipped with {n}", "-" * 62, t, ""]
out += ["[bits] React Bits", "-" * 62, (R/'src/bits/LICENSE.md').read_text().strip(), ""]
dst = R.parent/'site/demos/_app/LICENSES.txt'; dst.write_text('\n'.join(out))
print('licences:', len(rows), 'packages,', len(texts), 'texts,', dst.stat().st_size // 1024, 'KB')
