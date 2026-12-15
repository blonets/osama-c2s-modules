#!/usr/bin/env python3
"""Fetch latest official GitHub releases for every entry in modules.json.
Verifies zip/apk magic, module.prop id (modules), computes SHA256.
Falls back to the pinned tag/asset if the API fails. Writes dist/versions.json.
"""
import hashlib, io, json, os, re, sys, urllib.request, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"; DL = DIST / "downloads"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def api(url):
    h = {"User-Agent": "osama-c2s-modules", "Accept": "application/vnd.github+json"}
    if TOKEN: h["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60) as r:
        return json.load(r)

def download(url):
    h = {"User-Agent": "osama-c2s-modules"}
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=300) as r:
        return r.read()

def module_id(data):
    try:
        z = zipfile.ZipFile(io.BytesIO(data))
        names = z.namelist()
        cand = [n for n in names if n.endswith("module.prop")]
        cand.sort(key=len)
        for n in cand:
            for line in z.read(n).decode("utf-8", "replace").splitlines():
                if line.startswith("id="):
                    return line[3:].strip()
    except Exception:
        pass
    return None

def fetch(entry):
    repo, rx = entry["repo"], re.compile(entry["asset_regex"])
    tag = asset = url = None
    try:
        rel = api(f"https://api.github.com/repos/{repo}/releases/latest")
        tag = rel["tag_name"]
        for a in rel.get("assets", []):
            if rx.match(a["name"]):
                asset, url = a["name"], a["browser_download_url"]; break
        if not asset:
            raise RuntimeError(f"no asset matching {entry['asset_regex']} in {tag}: {[a['name'] for a in rel.get('assets',[])]}")
    except Exception as e:
        p = entry["pinned"]; tag, asset = p["tag"], p["asset"]
        url = f"https://github.com/{repo}/releases/download/{tag}/{asset}"
        print(f"  ! latest failed ({e}); pinned fallback {tag}/{asset}")
    data = download(url)
    if data[:2] != b"PK":
        raise RuntimeError(f"{entry['name']}: not a zip/apk (magic {data[:4]!r})")
    mid = module_id(data) if entry["kind"] == "module" else None
    if entry["kind"] == "module" and not mid:
        raise RuntimeError(f"{entry['name']}: no module.prop id found")
    DL.mkdir(parents=True, exist_ok=True)
    (DL / asset).write_bytes(data)
    sha = hashlib.sha256(data).hexdigest()
    print(f"  {entry['name']}: {tag} {asset} id={mid} sha256={sha[:12]}.. {len(data)}B")
    return {**{k: entry.get(k) for k in ("name", "kind", "order", "default_enabled", "requires_susfs", "alternative")},
            "repo": repo, "tag": tag, "asset": asset, "url": url, "sha256": sha,
            "size": len(data), "module_id": mid or entry.get("id")}

def main():
    manifest = json.loads((ROOT / "modules.json").read_text())
    out = []
    for e in manifest["modules"] + manifest["apks"]:
        print(f"- {e['name']} ({e['repo']})")
        out.append(fetch(e))
    ids = [x["module_id"] for x in out if x["kind"] == "module" and not x.get("alternative")]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"duplicate module ids: {ids}")
    zygisk_on = [x["module_id"] for x in out if x["module_id"] in ("zygisksu", "zygisknext", "rezygisk") and x.get("default_enabled")]
    if len(zygisk_on) > 1:
        raise SystemExit(f"more than one Zygisk ENABLED by default: {zygisk_on}")
    DIST.mkdir(exist_ok=True)
    (DIST / "versions.json").write_text(json.dumps(out, indent=2) + "\n")
    print(f"OK: {len(out)} packages -> dist/versions.json")

if __name__ == "__main__":
    main()
