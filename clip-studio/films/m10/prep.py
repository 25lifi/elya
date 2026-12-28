"""«طلعت من الشاشة»: the table's wood (Poly Haven, CC0) → films/m10/tex.js; the car (Car Concept, CC BY 4.0) → car.js   usage: python films/m10/prep.py CarConcept.glb"""
import base64, os, sys
import cv2
D = os.path.dirname(os.path.abspath(__file__)) + '/'; W = '/home/user/clip-studio/assets/tex/black_walnut_veneer_02/'; b = lambda x: base64.b64encode(x).decode()
j = lambda k, q: 'data:image/jpeg;base64,' + b(cv2.imencode('.jpg', cv2.resize(cv2.imread(W + k + '.jpg'), (1600, 1600), interpolation=cv2.INTER_AREA), [1, q])[1].tobytes())
open(D + 'tex.js', 'w').write('window.WOOD=' + repr({k: j(k, q) for k, q in (('diff', 90), ('nor', 92), ('rough', 88))}) + ';')
if len(sys.argv) > 1: open(D + 'car.js', 'w').write('window.CAR="' + b(open(sys.argv[1], 'rb').read()) + '";')
