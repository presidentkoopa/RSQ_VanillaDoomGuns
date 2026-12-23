"""The gun-grip solver's hot loops in C (seat.c), built the first time they are wanted. None when there is no C compiler.

Windows has none, so its library comes ready made: seat_<the first of seat.c's sha1>.dll, used only while that is still what seat.c says.
After changing seat.c:   python -m forge2.fast          (needs x86_64-w64-mingw32-gcc)"""
import ctypes
import hashlib
import os
import subprocess
import tempfile

import numpy as np

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'seat.c')
D = ctypes.POINTER(ctypes.c_double)
_lib = False


def ready():
    """Windows' library for seat.c as it is now, whichever way git ended its lines."""
    return os.path.join(os.path.dirname(SOURCE), 'seat_%s.dll' % hashlib.sha1(open(SOURCE, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()[:12])


class F2Grid(ctypes.Structure):
    _fields_ = [('solid', ctypes.c_void_p), ('n', ctypes.c_int64 * 3), ('lo', ctypes.c_int64 * 3), ('cell', ctypes.c_double), ('mirror', ctypes.c_int)]


def lib():
    global _lib
    if _lib is False:
        try:
            if os.environ.get('F2_SLOW'):
                raise OSError('asked for the plain solver')
            so = os.path.join(tempfile.gettempdir(), 'f2seat_%s_%d.so' % (hashlib.sha1(open(SOURCE, 'rb').read()).hexdigest()[:12], os.getuid() if hasattr(os, 'getuid') else 0))
            if os.name == 'nt' and os.path.exists(ready()):
                so = ready()
            if not os.path.exists(so):
                subprocess.run([os.environ.get('CC', 'cc'), '-O3', '-march=native', '-ffp-contract=off', '-std=c99', '-fPIC', '-shared', '-o', so + '.%d' % os.getpid(), SOURCE, '-lm'], check=True, capture_output=True)
                os.replace(so + '.%d' % os.getpid(), so)
            _lib = ctypes.CDLL(so)
            _lib.f2_count.restype = ctypes.c_int64
            _lib.f2_count.argtypes = [ctypes.POINTER(F2Grid), D, ctypes.c_int64, D, D, ctypes.c_int64]
            _lib.f2_close.argtypes = [ctypes.POINTER(F2Grid), ctypes.POINTER(D), ctypes.POINTER(ctypes.c_int64), D, D, ctypes.c_int, D, D, ctypes.c_double,
                                      ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_int)]
        except (OSError, subprocess.CalledProcessError):
            _lib = None
    return _lib


def ptr(a):
    return a.ctypes.data_as(D)


class Fast:
    """One hand against one weapon that does not change while this lives. `solid` is a Grid's (or its mirror's) solid_at."""
    def __init__(self, hand, solid, soft):
        g = solid.__self__
        mirror = hasattr(g, 'g')
        g = g.g if mirror else g
        self.lib, self.hand, self.soft, self.solid = lib(), hand, soft, solid
        self.cube = np.ascontiguousarray(g.part > 0).astype(np.uint8)
        self.g = F2Grid(self.cube.ctypes.data, (ctypes.c_int64 * 3)(*self.cube.shape), (ctypes.c_int64 * 3)(*[int(v) for v in g.lo]), hand.CELL, int(mirror))
        self.fingers, self.keep = {}, {}

    @staticmethod
    def can(solid):
        g = getattr(solid, '__self__', None)
        g = getattr(g, 'g', g)
        return lib() is not None and type(g).__name__ == 'Grid' and type(getattr(solid, '__self__')).__name__ in ('Grid', 'MirrorGrid')

    def count(self, p, R, t, limit=1 << 60):
        k = self.keep.get(id(p))
        if k is None:
            k = self.keep[id(p)] = (np.ascontiguousarray(p, float), p)
        R, t = np.ascontiguousarray(R, float), np.ascontiguousarray(t, float)
        return self.lib.f2_count(ctypes.byref(self.g), ptr(k[0]), len(k[0]), ptr(R), ptr(t), limit)

    def close(self, fn, seat, cross, steps):
        h = self.hand
        f = self.fingers.get((fn, cross))
        if f is None:
            skin = [np.ascontiguousarray(h.skin[(fn, j)], float) for j in range(3)]
            turns = np.array([[h._turn(fn, j, (s, s, s) if cross is None else (s, s, s, cross)) for s in range(steps + 1)] for j in range(3)], float)
            joint = np.array([h.joint[(fn, j)] for j in range(3)], float)
            f = self.fingers[(fn, cross)] = ((D * 3)(*[ptr(s) for s in skin]), (ctypes.c_int64 * 3)(*[len(s) for s in skin]), turns, joint, skin)
        at, hit = (ctypes.c_int * 3)(), ctypes.c_int()
        R, t = np.ascontiguousarray(seat[0], float), np.ascontiguousarray(seat[1], float)
        ok = self.lib.f2_close(ctypes.byref(self.g), f[0], f[1], ptr(f[2]), ptr(f[3]), steps, ptr(R), ptr(t), self.soft, at, ctypes.byref(hit))
        s = tuple(at) + (() if cross is None else (cross,))
        return (s, {j for j in range(3) if hit.value >> j & 1}) if ok else (s, None)
