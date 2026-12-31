"""m26 «فيه لون ثاني؟»: the clock of the clip, in seconds. python film_t.py → media/t.json"""
import json, os
T = dict(m1=.35, m2=.95, m3=1.50, pull=3.05, gone=4.05, B=5.10, c1=5.75, c2=6.70, c3=7.65, C=8.75, D=11.55, press=12.35, done=12.55, E=13.05, ring=13.30, logo=16.2, end=19.2)
if __name__ == '__main__': p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'media/t.json'); json.dump(T, open(p, 'w')); print(p)
