"""hand.py <item> <seed> "<notes>" [--model work.glb] [--as folder/file] : copy the chosen picture
(and finished model) into art/studio/<folder> and write its line in art/studio/README.md."""
import argparse, json, os, shutil
here = os.path.dirname(os.path.abspath(__file__))
studio_dir = os.path.dirname(here)
ap = argparse.ArgumentParser()
ap.add_argument("item"); ap.add_argument("seed", type=int); ap.add_argument("notes")
ap.add_argument("--model"); ap.add_argument("--as", dest="dest")
a = ap.parse_args()
P = json.load(open(os.path.join(here, "prompts.json")))
e = P["items"][a.item]
prompt = P[e["kind"]].replace("{subject}", e["subject"])
folder, stem = (a.dest or a.item + "/picture").split("/")
os.makedirs(os.path.join(studio_dir, folder), exist_ok=True)
shutil.copy(os.path.join(studio_dir, "_work", a.item, "%d.png" % a.seed), os.path.join(studio_dir, folder, stem + ".png"))
engine = "FLUX.2 klein"
if a.model:
    shutil.copy(a.model, os.path.join(studio_dir, folder, ("model" if stem == "picture" else stem) + ".glb"))
    engine += " + Pixal3D (seed 42)"
key = folder if stem == "picture" else folder + "/" + stem
readme = os.path.join(studio_dir, "README.md")
lines = [l for l in open(readme).read().splitlines() if not l.startswith("| " + key + " |")]
lines.append("| %s | %s | %d | %s | %s |" % (key, prompt, a.seed, engine, a.notes))
open(readme, "w").write("\n".join(lines) + "\n")
