"""Makes Windows' ready-made library from seat.c, on Linux:   python -m forge2.fast"""
import glob
import os
import subprocess

from . import SOURCE, ready

for old in glob.glob(os.path.join(os.path.dirname(SOURCE), 'seat_*.dll')):
    os.remove(old)
# plain x86-64 and no fused multiply-add, so it answers as the Linux one and the Python do
subprocess.run(['x86_64-w64-mingw32-gcc', '-O3', '-ffp-contract=off', '-std=c99', '-shared', '-static-libgcc', '-s', '-o', ready(), SOURCE, '-lm'], check=True)
print(ready(), os.path.getsize(ready()) // 1024, 'KB')
