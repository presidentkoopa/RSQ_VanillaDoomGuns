# Forge 2 on this PC: runs forge2/forged/kit/studio.py (one copy, in work\forge\f2_kit\) on a weapon's folder work\forge\f2_<job>\ with the RTX card.
#   blender --background --factory-startup --python f2_studio.py -- f2_<job> shot=bake size=4096 out=calm / shot=hero res=2400 out=hero.png / ...
# Reads and writes only in that folder. Ends with "STUDIO all N of M".
import os,sys
a=sys.argv[sys.argv.index('--')+1:];root=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work','forge'));job=os.path.join(root,os.path.basename(a[0]))
assert a[0].startswith('f2_') and os.path.isdir(job),'no such job '+a[0]
sys.path.insert(0,os.path.join(root,'f2_kit'));sys.dont_write_bytecode=True;import studio
os.chdir(job);studio.main(['job='+job]+a[1:])
