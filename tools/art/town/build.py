# build.py: makes every piece of Tollhaven and writes them for the game.
#
#   pip install bpy==5.2.5 numpy pillow          (Python 3.13)
#   python tools/art/town/build.py game/assets/town [set ...]
#
# Sets are the files beside this one: common, market, nets, custom, yards, light. With none named
# it builds them all. The painted surfaces are made separately, by textures.py.
import importlib
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import forge  # noqa: E402

SETS = ["common", "market", "nets", "custom", "yards", "light"]


def build(name, out):
    t0 = time.time()
    mod = importlib.import_module(name)
    done = [make() for _, make in mod.PIECES]
    path = os.path.join(out, name + ".glb")
    forge.save(done, path)
    print("%-8s %3d pieces, %6d triangles, %4.0f KB, %.0f s" % (name, len(done), sum(p.tris() for p in done), os.path.getsize(path) / 1024, time.time() - t0))
    for p in done:
        if p.tris() > 2500:
            print("   heavy: %s, %d triangles" % (p.name, p.tris()))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or [s for s in SETS if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), s + ".py"))]
    if len(names) > 1:
        # one process for each set: they have nothing to do with each other
        import subprocess
        jobs = [subprocess.Popen([sys.executable, os.path.abspath(__file__), out, n]) for n in names]
        sys.exit(max(j.wait() for j in jobs))
    build(names[0], out)
