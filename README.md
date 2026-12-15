# Osama c2s Modules Pack — حزمة موديولات أسامة

One recovery-flashable zip with every hiding / integrity / VoLTE module Osama uses on his
Galaxy Note20 Ultra 5G (**c2s**, KernelSU-Next + SUSFS), always built from the **latest
official GitHub releases**. CI checks upstream daily; when any module releases a new
version, a new pack is built and published automatically.

حزمة واحدة تتفلش من الريكفري فيها كل موديولات الإخفاء والسلامة وVoLTE، دايمًا بأحدث
إصدارات رسمية. الـ CI بيراجع كل يوم، وأي إصدار جديد لأي موديول = حزمة جديدة تلقائيًا.

## Included / اللي جوه الحزمة

| Module | Role | Default |
|---|---|---|
| Hybrid Mount | Metamodule (required by KSUN 3.0+) | enabled |
| NyaZygisk | Default Zygisk | enabled |
| ZygiskNext | Alternative Zygisk (same id) | stored zip, not installed |
| PlayIntegrityFork | Fingerprint/props spoofing | enabled |
| TrickyStoreOSS | Keystore attestation spoofing | enabled |
| Tricky Addon | TrickyStore target-list updater | enabled |
| HMA-OSS | Hide My Applist (Zygisk) | enabled |
| VolteWifiCallingEnabler | VoLTE / Wi-Fi Calling | enabled |
| BRENE | SUSFS hiding frontend | **disabled** unless kernel has SUSFS+SUS_MOUNT |
| Specter | Integrity orchestrator, keybox fetch/check | **disabled**, enable last + open WebUI once |
| Vector | LSPosed fork (optional) | **disabled** |
| TEESimulator | Alternative attestation spoofer | **disabled**, never with TrickyStoreOSS |
| Shizuku, BunnyLock, AFWall+, AdAway | APKs | auto-install first boot |

## Flash / التفليش

1. Download the latest pack zip from Releases. / نزّل أحدث حزمة من Releases.
2. Boot PBRP, **decrypt /data** first. / ادخل PBRP وفك تشفير الداتا الأول.
3. Flash the zip, reboot. APKs install on first boot. / فلّش وريستارت.
4. Enable disabled modules **one at a time**, reboot between each. / فعّل المعطّلين واحد واحد.

## Safety rules / قواعد الأمان

- Replaced modules are **backed up** under `/data/adb/osama-stack/backup-<date>/`, never deleted.
- ZygiskNext shares NyaZygisk's module id, so it cannot co-install: its zip is stored in /data/adb/osama-stack/alternatives/. To switch, flash that zip (replaces NyaZygisk) and reboot.
- BRENE stays disabled if the kernel lacks SUSFS+SUS_MOUNT (installer checks `/proc/config.gz`).
  This is the lesson from the 2026-12-14 bootloop: never enable everything blindly.
- **No keybox secrets in this repo.** Specter/Tricky fetch keyboxes on-device at runtime.
- Official sources only (`modules.json`); pinned fallback versions if the GitHub API fails.
- STRONG Play Integrity is not guaranteed with an unlocked bootloader.
- Samsung Band Selection is Play Store only and is not included.

## How it works

`modules.json` lists each upstream repo + asset pattern + pinned fallback.
`scripts/fetch_latest.py` pulls latest releases, verifies zip magic + `module.prop` id,
hashes everything. `scripts/build_pack.py` assembles the pack and runs gates
(zip integrity, single Zygisk, duplicate-id check). GitHub Actions runs daily +
on dispatch + on push, and publishes a release only when versions actually changed.

Credits: Osama Abotammaa - blonets, and every upstream module author. This repo only
aggregates their official releases; all modules remain their authors' work.
