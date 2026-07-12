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

keywords = [
    "com.", "launcher", "home", "main", "activity", "service", "receiver",
    "intent", "permission", "media", "music", "audio", "video", "photo",
    "bluetooth", "storage", "sdcard", "external", "internal", "filemanager",
    "key", "keycode", "onkey", "keyevent", "dpad", "volume", "power",
    "lock", "unlock", "wake", "sleep", "screen", "backlight",
    "nowplaying", "now playing", "theme", "config", "mmkv", "ijk",
    "flac", "ape", "mp3", "playlist", "m3u", "database", "scan",
    "folder", "artist", "album", "genre", "lyrics"
]

def ascii_strings(data, min_len=4):
    return [m.group().decode("latin1", errors="ignore") for m in re.finditer(rb"[\x20-\x7e]{%d,}" % min_len, data)]

def utf16le_strings(data, min_len=4):
    found = []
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
                    found.append("".join(chars))
                chars = []
            i += 2
        if len(chars) >= min_len:
            found.append("".join(chars))
    return found

all_lines = []

for target in targets:
    if not target.exists():
        all_lines.append(f"\n===== MISSING: {target.name} =====\n")
        continue

    data = target.read_bytes()
    strings = set(ascii_strings(data) + utf16le_strings(data))

    useful = []
    for s in strings:
        low = s.lower()
        if any(k in low for k in keywords):
            useful.append(s)

    useful = sorted(useful, key=lambda x: (x.lower(), x))

    all_lines.append(f"\n===== {target.name} =====")
    all_lines.append(f"Total relevant strings: {len(useful)}")

    for s in useful[:700]:
        all_lines.append(s)

report.write_text("\n".join(all_lines), encoding="utf-8", errors="replace")
print(f"Saved string report to: {report}")
print("")
print("\n".join(all_lines[:320]))
