"""What the three scenes of n00 share: the helpers of films/ with this folder's own paths."""
import os, sys
_H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(_H))
import lib; lib.ROOT = '/home/user/clip-studio'; lib.HERE = '/home/user/clip-studio/films'
import real; real.PH = '/home/user/clip-studio/films/ph'
from lib import *; from real import *
import bmesh
HERE = _H; ART = _H + '/media/art/'
