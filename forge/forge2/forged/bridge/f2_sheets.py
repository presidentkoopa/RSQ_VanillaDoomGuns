# Forge 2 on this PC: a kit's picture sheets. Unpacks work\forge\f2_sheets\<name>.zip (made by forge2/forged/bridge/sheets.py) and takes the picture of each with the RTX card.
#   blender --background --factory-startup --python f2_sheets.py -- <name> [<name> ...] [res=1400] [spp=96]
# Reads and writes only in work\forge\f2_sheets. The pictures come out as <name>.png beside the zips. Ends with "STUDIO all N of M".
import os,sys,zipfile
a=sys.argv[sys.argv.index('--')+1:];kv=[x for x in a if '=' in x];names=[os.path.basename(x) for x in a if '=' not in x]
root=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','work','forge'));here=os.path.join(root,'f2_sheets')
sys.path.insert(0,os.path.join(root,'f2_kit'));sys.dont_write_bytecode=True;import studio
runs=[]
for n in names:
    job=os.path.join(here,n);os.makedirs(job,exist_ok=True)
    with zipfile.ZipFile(os.path.join(here,n+'.zip')) as z:
        for f in z.namelist():open(os.path.join(job,os.path.basename(f)),'wb').write(z.read(f))
    runs+=(['/'] if runs else [])+['job='+job,'shot=sheet','hand=0','glow=0','res=1400','spp=96','keep=0','out='+os.path.join(here,n+'.png')]+kv
os.chdir(here);studio.main(runs)
