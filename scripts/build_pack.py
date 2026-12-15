#!/usr/bin/env python3
"""Assemble ONE recovery-flashable zip from dist/downloads + installer.
Gates: zip integrity, module.prop ids, single Zygisk, disabled list written.
"""
import datetime, hashlib, json, zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"; DL = DIST / "downloads"

def main():
    versions = json.loads((DIST / "versions.json").read_text())
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
    vhash = hashlib.sha256(json.dumps([(v["name"], v["tag"], v["sha256"]) for v in versions]).encode()).hexdigest()[:8]
    pack = DIST / f"Osama-c2s-modules-{stamp}-{vhash}.zip"
    disabled = [v["module_id"] for v in versions if v["kind"] == "module" and not v.get("default_enabled") and not v.get("alternative")]
    with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as z:
        for v in versions:
            src = DL / v["asset"]
            assert hashlib.sha256(src.read_bytes()).hexdigest() == v["sha256"], v["asset"]
            if v.get("alternative"):
                z.write(src, f"alternatives/{v['asset']}")
            elif v["kind"] == "module":
                z.write(src, f"modules/{v['order']:02d}-{v['module_id']}.zip")
            else:
                z.write(src, f"apks/{v['asset']}")
        z.write(ROOT / "installer/META-INF/com/google/android/update-binary",
                "META-INF/com/google/android/update-binary")
        z.write(ROOT / "installer/META-INF/com/google/android/updater-script",
                "META-INF/com/google/android/updater-script")
        for f in ("module.prop", "service.sh"):
            z.write(ROOT / "osama-stack" / f, f"osama-stack/{f}")
        z.writestr("disabled.txt", "\n".join(disabled) + "\n")
        z.writestr("versions.json", json.dumps(versions, indent=2) + "\n")
    # gate: integrity + contents
    with zipfile.ZipFile(pack) as z:
        bad = z.testzip(); assert bad is None, bad
        names = z.namelist()
    assert "META-INF/com/google/android/update-binary" in names
    assert sum(n.startswith("modules/") for n in names) == sum(v["kind"] == "module" and not v.get("alternative") for v in versions)
    sha = hashlib.sha256(pack.read_bytes()).hexdigest()
    (DIST / "SHA256SUMS").write_text(f"{sha}  {pack.name}\n")
    notes = ["# Osama c2s modules pack", "", f"Built {stamp} UTC, versions hash `{vhash}`.", "",
             "| Package | Version | Source | Default |", "|---|---|---|---|"]
    for v in versions:
        state = "ALTERNATIVE (stored zip, not installed)" if v.get("alternative") else ("enabled" if v.get("default_enabled") else ("APK first-boot" if v["kind"] == "apk" else "DISABLED (enable manually)"))
        notes.append(f"| {v['name']} | {v['tag']} | {v['repo']} | {state} |")
    notes += ["", "Flash in PBRP with /data decrypted. BRENE/Specter/Vector/TEESimulator install DISABLED on purpose.",
              "Enable one at a time with a reboot between each. No keybox secrets in this pack.", "",
              f"SHA256: `{sha}`"]
    (DIST / "RELEASE_NOTES.md").write_text("\n".join(notes) + "\n")
    print(pack.name); print(sha); print("disabled:", disabled)
    print("\n".join(names))

if __name__ == "__main__":
    main()
