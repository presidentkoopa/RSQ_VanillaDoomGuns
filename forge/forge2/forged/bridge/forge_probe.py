# Forge probe: what can this PC's Blender do? Prints only; changes nothing.
import bpy, sys, os, platform
print('BLENDER', bpy.app.version_string, 'PY', sys.version.split()[0])
try:
    import numpy; print('NUMPY', numpy.__version__)
except Exception as e: print('NUMPY none', e)
for m in ('scipy', 'cv2', 'PIL', 'skimage'):
    try: __import__(m); print('HAS', m)
    except Exception: print('NO', m)
try:
    p = bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX', 'CUDA', 'NONE'):
        try:
            p.compute_device_type = t; p.get_devices()
            print('CYCLES', t, [(d.name, d.type) for d in p.devices])
        except Exception as e: print('CYCLES', t, 'no:', e)
except Exception as e: print('CYCLES prefs failed', e)
print('CPUS', os.cpu_count(), platform.platform())
print('HERE', os.path.dirname(os.path.abspath(__file__)))
