"""gen.py pics <name> <seed>... [--size WxH]  |  gen.py model <png> <out.glb>
Prompts live in prompts.json beside this file. Candidates go to art/studio/_work (not committed)."""
import json, os, sys, time
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import studio
P = json.load(open(os.path.join(here, "prompts.json")))
work = os.path.join(here, "..", "_work")


def pics(name, seeds):
    e = P["items"][name]
    prompt = P[e["kind"]].replace("{subject}", e["subject"])
    w, h = e.get("size", [1024, 1024])
    d = os.path.join(work, name)
    os.makedirs(d, exist_ok=True)
    for s in seeds:
        out = os.path.join(d, "%d.png" % s)
        if os.path.exists(out):
            continue
        t = time.time()
        studio.picture(prompt, s, out, w, h)
        print(name, s, "%.0fs" % (time.time() - t), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "pics":
        for spec in sys.argv[2:]:  # name:1,2,3
            name, seeds = spec.split(":")
            pics(name, [int(x) for x in seeds.split(",")])
    else:
        t = time.time()
        _, _, png, out = sys.argv
        studio.model(png, out)
        print(out, "%.0fs" % (time.time() - t), os.path.getsize(out))
