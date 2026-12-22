"""the wrist in the sleeve (wrist.py's ball, its last 96 points) in the colour of the gloves. After wrist.py, before armlayer.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mesh
for s in 'rl':
    p = sys.argv[1] + '/models/rsqav/farm_%s.md3' % s; m = mesh.read(p); m[-1]['uv'][-96:] = (.9, .85); mesh.write(p, m)
