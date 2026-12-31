"""batch.py name:seed ... : build each chosen picture into _work/<name>/<seed>.glb, make the
shrunk _work/<name>/model.glb (props get fewer triangles) and a preview _work/<name>/view.png."""
import json, os, subprocess, sys, time
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import studio
P = json.load(open(os.path.join(here, "prompts.json")))
A = json.load(open(os.path.join(here, "finish_args.json")))
for spec in sys.argv[1:]:
    name, seed = spec.split(":")
    d = os.path.join(here, "..", "_work", name)
    raw = os.path.join(d, seed + ".glb")
    out = os.path.join(d, "model.glb")
    t = time.time()
    try:
        if not os.path.exists(raw):
            studio.model(os.path.join(d, seed + ".png"), raw)
        size = [] if P["items"][name]["kind"] == "character" else ["--faces", "30000", "--size", "1024"]
        subprocess.run([sys.executable, os.path.join(here, "finish.py"), raw, out] + size + A.get(name, {}).get("args", []), check=True)
        subprocess.run([sys.executable, os.path.join(here, "render.py"), os.path.join(d, "view.png"), out], check=True)
        print("OK", name, "%.0fs" % (time.time() - t), flush=True)
    except Exception as e:
        print("FAIL", name, e, flush=True)
