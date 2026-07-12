import re
import sys
from pathlib import Path

apk = Path(sys.argv[1])
report = Path(sys.argv[2])

targets = [
    apk / "AndroidManifest.xml",
    apk / "classes.dex",
    apk / "classes2.dex",
    apk / "resources.arsc",
]

patterns = [
    "com.innioasis",
    "android.intent.category.HOME",
    "android.intent.category.LAUNCHER",
    "ACTION_OPEN_MAIN",
    "MainActivity",
    "SplashActivity",
    "Y1Application",
    "PlayerService",
    "DatabaseRefreshService",
    "SDReceiver",
    "screenOffKey",
    "ScreenOff",
    "KeyEvent",
    "onKey",
    "keyCode",
    "KEYCODE",
    "DPAD",
    "VOLUME",
    "POWER",
    "MEDIA_",
    "lock",
    "unlock",
    "wake",
    "sleep",
    "screen",
    "storage",
    "StorageVolume",
    "sdcard",
    "external",
    "internal",
    "Music",
    "AudioPlayer",
    "MusicPlayer",
    "playlist",
    "m3u",
    "scan_path",
    "RoomDatabase",
    "MMKV",
    "theme",
    "config.json",
]

def strings(data, min_len=4):
    out = []

    # ASCII
    for m in re.finditer(rb"[\x20-\x7e]{%d,}" % min_len, data):
        out.append(m.group().decode("latin1", errors="ignore"))

    # UTF-16LE-ish
    for start in (0, 1):
        chars = []
        i = start
        while i + 1 < len(data):
            b1 = data[i]
            b2 = data[i + 1]
            if b2 == 0 and 32 <= b1 <= 126:
                chars.append(chr(b1))
            else:
                if len(chars) >= min_len:
                    out.append("".join(chars))
                chars = []
            i += 2
        if len(chars) >= min_len:
            out.append("".join(chars))

    return sorted(set(out), key=lambda s: s.lower())

lines = []

for target in targets:
    lines.append("")
    lines.append("=" * 90)
    lines.append(str(target.name))
    lines.append("=" * 90)

    if not target.exists():
        lines.append("MISSING")
        continue

    data = target.read_bytes()
    all_strings = strings(data)

    for pat in patterns:
        matches = [s for s in all_strings if pat.lower() in s.lower()]
        if not matches:
            continue

        lines.append("")
        lines.append(f"--- MATCH: {pat} ({len(matches)}) ---")
        for s in matches[:120]:
            lines.append(s)

report.write_text("\n".join(lines), encoding="utf-8", errors="replace")

print(f"Saved focused report to: {report}")
print("")
print("\n".join(lines[:500]))
