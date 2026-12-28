"""Fetches CC0 models from Poly Haven into the current folder, one folder each: python3 -I get_props.py calathea_orbifolia_01 ceramic_vase_03 round_spectacles"""
import json,subprocess,sys,os
UA='Mozilla/5.0'
def g(u,o=None):
    r=subprocess.run(['curl','-s','-m','40','-A',UA,'-L',u]+(['-o',o] if o else []),capture_output=True); return r.stdout
for a in sys.argv[1:]:
  try:
      d=json.loads(g('https://api.polyhaven.com/files/'+a)); q=d['gltf']['1k']['gltf']; os.makedirs(a,exist_ok=True); n=q['size']; g(q['url'],f'{a}/{a}.gltf')
      for k,v in q['include'].items(): os.makedirs(os.path.dirname(f'{a}/{k}') or '.',exist_ok=True); g(v['url'],f'{a}/{k}'); n+=v['size']
      j=json.load(open(f'{a}/{a}.gltf')); print(a,round(n/1e6,1),'MB tris',sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']),[m.get('alphaMode') for m in j['materials']])

  except Exception as e: print(a,"no",e)