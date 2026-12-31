"""Client for the AssetFurnace model server. The key is read from ~/.studio-key and only ever
sent in the Authorization header. FLUX.2 klein and Pixal3D only."""
import json, os, sys, time, uuid, urllib.request, urllib.error

BASE = "http://macstudio.local:8777"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None  # never carry the key anywhere else


_open = urllib.request.build_opener(_NoRedirect).open


def _req(path, data=None, ctype=None):
    with open(os.path.expanduser("~/.studio-key")) as f:
        headers = {"Authorization": "Bearer " + f.read().strip(),
                   "X-AssetFurnace-Request": "script"}  # the server asks this of every writing script
    if ctype:
        headers["Content-Type"] = ctype
    return _open(urllib.request.Request(BASE + path, data=data, headers=headers), timeout=180).read()


def _submit(path, data, ctype):
    waited = 0
    while True:
        try:
            return json.loads(_req(path, data, ctype))["job_id"]
        except urllib.error.HTTPError as e:
            if e.code != 409 or waited > 3600:
                raise RuntimeError("%s %s: %s" % (path, e.code, e.read()[:300]))
            time.sleep(15)
            waited += 15


def _wait(kind, job, limit=3600):
    start, fails = time.time(), 0
    while time.time() - start < limit:
        try:
            s = json.loads(_req("/api/%s/%s/status" % (kind, job)))
            fails = 0
        except (urllib.error.URLError, OSError) as e:
            fails += 1
            if fails > 10:
                raise RuntimeError("server stopped answering: %s" % e)
            time.sleep(10)
            continue
        if s.get("status") == "done":
            return s
        if s.get("status") in ("error", "cancelled", "failed"):
            raise RuntimeError("%s job %s: %s" % (kind, s.get("status"), json.dumps(s)[-600:]))
        time.sleep(5 if kind == "image" else 15)
    raise RuntimeError("%s job %s timed out" % (kind, job))


def picture(prompt, seed, out, width=1024, height=1024, steps=8):
    body = {"prompt": prompt, "engine": "flux",
            "settings": {"width": width, "height": height, "seed": seed, "steps": steps}}
    job = _submit("/api/image", json.dumps(body).encode(), "application/json")
    _wait("image", job)
    with open(out, "wb") as f:
        f.write(_req("/api/image/%s/result.png" % job))


def model(png, out, seed=42):
    b = uuid.uuid4().hex
    with open(png, "rb") as f:
        img = f.read()
    settings = json.dumps({"backend": "pixal3d", "seed": seed})
    data = b"".join([
        ('--%s\r\nContent-Disposition: form-data; name="image"; filename="%s"\r\nContent-Type: image/png\r\n\r\n'
         % (b, os.path.basename(png))).encode(), img, b"\r\n",
        ('--%s\r\nContent-Disposition: form-data; name="settings"\r\n\r\n%s\r\n--%s--\r\n' % (b, settings, b)).encode()])
    job = _submit("/api/generate", data, "multipart/form-data; boundary=" + b)
    _wait("generate", job)
    with open(out, "wb") as f:
        f.write(_req("/api/generate/%s/result.glb" % job))
