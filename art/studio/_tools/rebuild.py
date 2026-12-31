"""rebuild.py [name ...] : remake the handover model.glb files from the raw models in _work,
with each item's settings in finish_args.json."""
import json, os, shutil, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
studio_dir = os.path.dirname(here)
A = json.load(open(os.path.join(here, "finish_args.json")))
P = json.load(open(os.path.join(here, "prompts.json")))
for name in sys.argv[1:] or A:
    e = A[name]
    d = os.path.join(studio_dir, "_work", name)
    size = [] if P["items"][name]["kind"] == "character" else ["--faces", "30000", "--size", "1024"]
    subprocess.run([sys.executable, os.path.join(here, "finish.py"), os.path.join(d, "%d.glb" % e["seed"]),
                    os.path.join(d, "model.glb")] + size + e.get("args", []), check=True)
    subprocess.run([sys.executable, os.path.join(here, "render.py"), os.path.join(d, "view.png"),
                    os.path.join(d, "model.glb")], check=True)
    folder, stem = e["dest"].split("/")
    os.makedirs(os.path.join(studio_dir, folder), exist_ok=True)
    shutil.copy(os.path.join(d, "model.glb"), os.path.join(studio_dir, folder, stem + ".glb"))
