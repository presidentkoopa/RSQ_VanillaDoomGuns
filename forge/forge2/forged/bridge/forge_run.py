# Forge runner for the bridge: runs one weapon's own render.py from work\forge\<job>\ with Blender on the GPU.
#   blender --background --factory-startup --python forge_run.py -- <job> key=value ...
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
job = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'forge', a[0])
job = os.path.abspath(job)
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'forge'))
assert job.startswith(root + os.sep) and os.path.isdir(job), 'no such job: ' + a[0]

def __gpu(sc):
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
        print('FORGE gpu:', [d.name for d in p.devices if d.use], flush=True)
    except Exception as e:
        print('FORGE gpu failed, using the processor:', e, flush=True)

HOOK = "sc.render.engine='CYCLES'"
def src(path):
    s = open(path, encoding='utf-8').read()
    if HOOK not in s: print('FORGE warning: no engine line in', os.path.basename(path), '(runs on the processor)')
    return s.replace(HOOK, HOOK + ';__gpu(sc)')

main = os.path.join(job, 'render.py')
code = src(main).replace("exec(open(W_+'bakeit.py').read())", "exec(__src(W_+'bakeit.py'))").replace("exec(open(W_+'lowmesh.py').read())", "exec(__src(W_+'lowmesh.py'))")
os.chdir(job); sys.argv = ['render.py'] + a[1:]
t0 = time.time()
try:
    exec(compile(code, main, 'exec'), {'__file__': main, '__name__': '__main__', '__gpu': __gpu, '__src': src})
except SystemExit:
    pass
print('FORGE done', a, round(time.time() - t0, 1), 's', flush=True)
