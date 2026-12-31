"""m26 «فيه لون ثاني؟»: the clock of the clip, in seconds. python film_t.py → media/t.json
m1–m3 the three messages; pull/gone the old page leaves the glass; B close on the page, c1–c3 the colours pressed; C the silk comes out of the screen; D the order, press; E the phone, ring; logo; end."""
import json, os      # every cut sits on a whole picture at 30 a second
T = dict(m1=.22, m2=.88, m3=1.50, pull=3.05, gone=4.05, B=5.10, c1=5.75, c2=6.65, c3=7.55, C=8.7333, D=11.5333, press=12.45, done=12.60, E=13.2333, ring=13.50, logo=16.2, end=19.2)
if __name__ == '__main__': p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media/t.json'); json.dump(T, open(p, 'w')); print(p)
