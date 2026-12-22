# Forge 2: material maps for a weapon of the Castlevania forge (presidentkoopa/Forge2, forge2/forged). Runs
# work\forge\<job>\render.py on the GPU the way forge_run.py does, with two additions:
#   f2=<socket>   bakes what feeds that socket of every material (Metallic, Base_Color) in place of its look; use with kind=EMIT
#   out=<name>    is written to work\forge\f2_<job>\<name>.npy. Nothing in the job's own folder is changed.
#   blender --background --factory-startup --python f2_forge_maps.py -- <job> key=value ...
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]
root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'work', 'forge'))
job = os.path.abspath(os.path.join(root, a[0]))
assert job.startswith(root + os.sep) and os.path.isdir(job) and not a[0].startswith('f2_'), 'no such job: ' + a[0]
mine = os.path.join(root, 'f2_' + a[0])
os.makedirs(mine, exist_ok=True)
args = dict(x.split('=', 1) for x in a[1:])
want = args.pop('f2', '').replace('_', ' ')
args['out'] = '../f2_' + a[0] + '/' + os.path.basename(args.get('out', 'out'))

def __gpu(sc):
    try:
        p = bpy.context.preferences.addons['cycles'].preferences
        p.compute_device_type = 'OPTIX'; p.get_devices()
        for d in p.devices: d.use = d.type == 'OPTIX'
        sc.cycles.device = 'GPU'
        print('F2 gpu:', [d.name for d in p.devices if d.use], flush=True)
    except Exception as e:
        print('F2 gpu failed, using the processor:', e, flush=True)
    if want:
        n = 0
        for m in bpy.data.materials:
            if not m.use_nodes or m.get('f2done'): continue
            nt = m.node_tree
            bs = [x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED']
            out = [x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL']
            if not bs or not out: continue
            s = bs[0].inputs[want]
            e = nt.nodes.new('ShaderNodeEmission')
            if s.is_linked: nt.links.new(s.links[0].from_socket, e.inputs[0])
            else:
                v = s.default_value
                e.inputs[0].default_value = (v, v, v, 1) if isinstance(v, float) else (v[0], v[1], v[2], 1)
            nt.links.new(e.outputs[0], out[0].inputs['Surface'])
            m['f2done'] = 1; n += 1
        print('F2 socket', want, 'on', n, 'materials', flush=True)

HOOK = "sc.render.engine='CYCLES'"
def src(path):
    s = open(path, encoding='utf-8').read()
    if HOOK not in s: print('F2 warning: no engine line in', os.path.basename(path))
    return s.replace(HOOK, HOOK + ';__gpu(sc)')

main = os.path.join(job, 'render.py')
code = src(main).replace("exec(open(W_+'bakeit.py').read())", "exec(__src(W_+'bakeit.py'))").replace("exec(open(W_+'lowmesh.py').read())", "exec(__src(W_+'lowmesh.py'))")
os.chdir(job); sys.argv = ['render.py'] + ['%s=%s' % kv for kv in args.items()]
t0 = time.time()
ok = True
try:
    exec(compile(code, main, 'exec'), {'__file__': main, '__name__': '__main__', '__gpu': __gpu, '__src': src})
except SystemExit:
    pass
except Exception as e:
    import traceback; traceback.print_exc(); ok = False
f = os.path.join(mine, os.path.basename(args['out']) + '.npy')
print('F2 done' if ok and os.path.exists(f) and os.path.getmtime(f) > t0 else 'F2 FAILED', a, round(time.time() - t0, 1), 's', os.path.getsize(f) if os.path.exists(f) else 0, flush=True)
