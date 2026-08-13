# Y2 Rockbox Mac Support Codex Handoff

Date: 2026-07-31  
Updated: 2026-08-04

Intended use: open this file in Codex on the Mac and continue the Mac support
work from here.

> **Current authority (2026-08-04):** This handoff records the original Mac
> packaging investigation. Forward development is governed by
> `Y2_CROSS_PLATFORM_DEVELOPMENT_ROADMAP_20260804.md` and immutable profiles in
> `config/build-profiles/`. Run `python3 00_tools/y2_pipeline.py all --profile
> <profile-id>` to derive both platform packages from one canonical ZIP.

## Mission statement

Make Y2 Rockbox installable from macOS through the community Innioasis Updater
without changing the proven V88 beta firmware behavior.

The goal is not to run the Windows `InnioasisUpdater_Setup_1.1.2.exe` on a Mac.
The goal is to provide a Mac-compatible Innioasis Updater package named
`rom_y2.zip`, validate that the updater detects it correctly, prove the Y2 can
be detected safely on macOS, then physically prove flash and rollback.

Mac support must stay marked unsupported until a physical Y2 flash and a stock
rollback path have passed on macOS.

## Project ownership and integration boundary

This project remains the maintained source for this Y2 Rockbox firmware. Its
goal is to continue developing, testing, documenting, and releasing Rockbox for
the Y2, then produce Windows- and Mac-compatible installation packages directly
from the same proven firmware.

The intended relationship is:

```text
Canonical tested Y2 Rockbox firmware
                 |
                 v
Project-built and project-validated installation package
                 |
                 v
Innioasis Updater / SP Flash Tool / MTKClient installs it
```

The community Innioasis Updater, MTKClient, Rockbox, and the stock Y2 firmware
are external components used by this project. They are not the home or source
of truth for this project's Y2 release.

The `y1-community/rockbox-y2-rom` repository and its `rom_y2.zip` release may be
used as packaging references or compatibility templates. A third-party
repackaging of this firmware must not become the canonical input for future
project releases. The canonical, physically tested Y2 beta firmware must remain
the firmware payload source.

The Mac-compatible `rom_y2.zip` should therefore be generated and validated by
this project from its canonical firmware. Community updater projects may link
to or install the resulting release, but this project does not need to move
into, be maintained from, or depend on another community's repackaged Y2 ROM
repository.

Any future request to "upstream" this work is separate from the Mac packaging
goal. Do not move code or releases to another project based on a vague request.
Only submit specific, relevant changes after the target project and requested
changes are clearly identified.

## Current project state

Windows beta path:

- Physically proven through InnioasisUpdater 1.1.2.
- Beta firmware base is V88.
- Public beta firmware ZIP:

```text
Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip
SHA-256: 40636D86943F6F0A1461B6D8C9285A1A50252253447B3DC7D11743533A88E4DE
Size: 366,781,486 bytes
```

V88 passed:

- normal no-button boot to Rockbox;
- Volume Up boot to stock Y2 player;
- Volume Down boot to Boot Settings;
- saved Rockbox/Stock route readback;
- playback, controls, sleep/wake, themes, internal/microSD playback;
- USB storage transfer, safe eject, disable, and Rockbox return;
- normal power off; and
- official-stock rollback.

Known beta limitations:

- Bluetooth playback is untested.
- Both-volume fastboot chord is configured but did not open fastboot during
  physical testing.
- Date/time persistence is unresolved.
- Flashing through the current Windows path is destructive and erases the
  player.

## Current Mac support finding

The Innioasis Y2 Mac updater guide points users to the community Innioasis
Updater app for macOS. The guide says the updater should work on macOS Sonoma
or later and requires Homebrew first-time setup.

Useful references:

```text
Innioasis Y2 Mac updater guide:
https://www.innioasis.com/a/docs/innioasis-y2/updater-mac

Community Innioasis Updater repo:
https://github.com/y1-community/Innioasis-Updater

MTKClient repo:
https://github.com/bkerler/mtkclient
```

The Innioasis Updater repo states that submitted ROM ZIPs must contain all
images needed by SP Flash Tool plus the Download Agent and scatter file, so the
ROM works with Innioasis Updater and its underlying tools, SP Flash Tool and
MTKClient.

For Y2 Mac support, the expected release artifact is:

```text
rom_y2.zip
```

Expected package contents include:

```text
MTK_AllInOne_DA.bin
MT6582_Android_scatter.txt
history.ini
preloader_eastaeon82_wet_kk.bin
MBR
EBR1
EBR2
lk.bin
boot.img
recovery.img
secro.img
logo.bin
system.img
cache.img
userdata.img
```

The package may also contain updater/flasher support files copied from the
community updater packaging template.

## Updater maintainer clarification received 2026-08-04

Ryan Specter provided these current integration details:

- Direct Y2 flashing inside the macOS community updater is planned for a future
  commit, but the current public updater does not enable it.
- Today, the Mac updater hands Y2 users to the separate manual flashing tool,
  which uses MTKClient.
- The future direct path is intended to flash both custom and official-stock
  packages through that same MTKClient back end.
- Ryan has not physically tested the community updater on Mac hardware because
  he currently has no working Mac. Windows and Linux Y2 validation does not
  prove the Mac path.
- MTKClient generally prefers raw images. The project-owned Mac candidate has
  raw `system.img`, `cache.img`, and `userdata.img`.
- The updater manifest can point directly to a developer's GitHub repository,
  as it does for Rockbox-Y1. A fork or contribution can change the Rockbox-Y2
  entry in `slidia_manifest.xml` to the SPYCEMAGIC release repository.

The currently inspected public updater source still contains:

```text
Y2_MTKCLIENT_INSTALLS_ENABLED = False
```

It sends Y2 Mac installs to `manufacturer_tool.dmg`. Do not enable the blocked
path locally. Wait for the future updater implementation, or test the current
manual-tool handoff under the recovery rules below.

Ryan also supplied an approximate six-partition MTKClient command:

```text
mtk.py w logo,uboot,bootimg,recovery,android,usrdata logo.bin,lk.bin,boot.img,recovery.img,system.img,userdata.img
```

This is not an exact confirmed command. The original offline validator created
a nine-payload plan containing `PRELOADER`, `UBOOT`, `BOOTIMG`, `RECOVERY`,
`SEC_RO`, `LOGO`, `ANDROID`, `CACHE`, and `USRDATA`. The manual tool's actual
plan must be captured and the missing `PRELOADER`, `SEC_RO`, and `CACHE` entries
explained before any write. Later installed-tool inspection additionally found
the scatter-selected `MBR`, `EBR1`, and `EBR2`, making 12 downloads in total.

## Package inspection result from Windows side

Two artifacts were compared locally:

```text
tmp/mac-updater-support/rom_y2.zip
tmp/mac-updater-support/Y2-Rockbox-Beta-v0.1.0-V88-InnioasisUpdater.zip
```

Downloaded `rom_y2.zip`:

```text
Source: y1-community/rockbox-y2-rom release 0.5
SHA-256: 092A5F39E2DB5FB8BE7B8C442CD713E0DB567FD69F589AACE2243AB8E7EEDEB7
Size: 433,341,038 bytes
```

High-level finding:

- The downloaded `rom_y2.zip` appears to contain the same V88 firmware content
  as the public beta ZIP.
- It is repackaged for Innioasis Updater / MTKClient compatibility.
- Most payload files are byte-identical to the beta ZIP.
- The material difference is `system.img` format.

`system.img` comparison:

```text
Beta ZIP:
  system.img = Android sparse
  size = 522,156,412 bytes

rom_y2.zip:
  system.img = raw/desparsed
  size = 859,832,320 bytes
```

Expanded content check:

```text
beta sparse system expanded SHA-256:
2FCF2D0A163AD918A2C148019C917B9307415892AE53B470D8A5D4BE9604D116

rom_y2.zip raw system SHA-256:
2FCF2D0A163AD918A2C148019C917B9307415892AE53B470D8A5D4BE9604D116

content-equivalent: yes
```

Conclusion: `system.img` differs as a container format, not firmware content.
The Mac/MTKClient-shaped package desparses `system.img` to raw form.

Historical third-party package format notes:

- `rom_y2.zip` raw/desparsed: `system.img`
- `rom_y2.zip` still sparse: `cache.img`, `userdata.img`
- beta ZIP sparse: `system.img`, `cache.img`, `userdata.img`

That comparison describes the old community package, not the current
project-owned candidate. For the project package, all three Android sparse
images have now been converted to raw. This agrees with Ryan's guidance that
MTKClient generally prefers raw images.

## Current project-owned Mac candidate

The current Mac package was built from the physically tested V88 beta without
using another project's firmware payload:

```text
artifacts/mac-v88-owned/rom_y2.zip
SHA-256: C315B43A6212A7E5EFB366C4546867EBF225E3B1FE10013C8DAE1723F4D74558
```

It has raw `system.img`, `cache.img`, and `userdata.img`, and passes offline ZIP
and partition checks. Installed-tool inspection later expanded the original
nine-payload expectation to the complete 12-download scatter plan. No
physical Mac flash or official-stock rollback has been performed.

## Historical generator note

The earlier Windows-side prototype was:

```text
00_tools/build_y2_mac_updater_rom.py
```

Purpose:

- offline packaging only;
- does not connect to a device;
- does not call SP Flash Tool;
- does not call MTKClient.

Inputs:

- known-good V88 beta ZIP;
- existing updater-compatible `rom_y2.zip` used as support-file template.

Its behavior was:

- copies updater support files from template `rom_y2.zip`;
- replaces core firmware payload files from the canonical V88 beta ZIP;
- desparses `system.img` to raw;
- leaves `cache.img` and `userdata.img` as they are;
- writes a sidecar JSON manifest.

Generated local-only output:

```text
tmp/mac-updater-support/generated/rom_y2.generated.zip
tmp/mac-updater-support/generated/rom_y2.generated.manifest.json
tmp/mac-updater-support/generated/rom_y2.generated.validation.md
tmp/mac-updater-support/generated/rom_y2.generated.validation.json
```

Generated ZIP:

```text
Size: 439,127,077 bytes
SHA-256: 985FA6E90BA681E0F6E4F94C2D27AD2B4D9C1411C6A762A1EDF33AFEE5CF5F27
```

Validation result:

```text
Template member count: 71
Generated member count: 71
Same member names/order: yes
Content mismatches: 0
Valid Y2 package shape: true
```

The generated ZIP is not byte-identical to the downloaded template ZIP because
it was recompressed locally, but member-content validation passed.

This prototype and its hash are retained only as build history. It is
superseded for Mac testing by `00_tools/build_y2_mac_rom.py` and the project-owned
candidate recorded above, which converts all three sparse Android images to
raw.

## Files to use on the Mac

This workspace is already on the Mac. Use these current files:

```text
Y2_MAC_SUPPORT_CODEX_HANDOFF_20260731.md
Y2_MAC_FLASH_NEXT_STEPS_20260731.md
00_tools/build_y2_mac_rom.py
artifacts/mac-v88-owned/rom_y2.zip
artifacts/mac-v88-owned/rom_y2.manifest.json
artifacts/mac-v88-owned/updater-offline-validation.json
```

Do not upload this package publicly yet. It is a local test candidate only.

## Required Mac software

Baseline:

```text
macOS Sonoma or later
USB-C data cable known to work with the Y2
Homebrew
Xcode Command Line Tools
Git
Python 3
GitHub CLI, optional but useful
zip/unzip
```

Install/check commands:

```bash
xcode-select --install

brew --version
brew install git gh python zip unzip

git --version
python3 --version
gh --version
```

Innioasis Updater:

- install Homebrew first;
- restart the Mac after Homebrew if following the Innioasis guide exactly;
- download the Innioasis Updater `.dmg`;
- drag the app to Applications;
- first launch may require right-click / Open because it is not from the App
  Store;
- first launch may open Terminal and ask for the Mac password while it performs
  setup.

Optional low-level tooling for investigation:

```text
MTKClient
libusb
pyusb / pyserial / pycryptodome and other Python dependencies from MTKClient
```

Do not use MTKClient write/flash commands directly unless a separate explicit
test plan is written. The first goal is to use the Innioasis Updater path.

## Mac development roadmap

### Phase 0 - Safety stance

Do not flash first.

Initial work on the Mac should be:

- app install/setup;
- package detection;
- local file recognition;
- no Y2 connected.

Only connect the Y2 after package detection is understood.

### Phase 1 - Mac app install and environment record

Record:

```text
Mac model:
CPU: Intel or Apple Silicon
macOS version:
Homebrew version:
Innioasis Updater version/build:
USB cable used:
Y2 firmware state before testing:
```

Useful commands:

```bash
sw_vers
uname -m
brew --version
python3 --version
```

### Phase 2 - Package selection and manual-tool handoff, no Y2 connected

Goal: prove the Mac updater selects Y2 correctly, determine how it hands off to
the manual tool, and confirm whether the project-owned local `rom_y2.zip` can be
selected without any device attached.

Steps:

1. Use `artifacts/mac-v88-owned/rom_y2.zip`.
2. Confirm its SHA-256 against the value recorded above.
3. Put it where the updater expects local ROMs, or in the working directory if
   the updater supports local detection from its app folder/current directory.
4. Launch Innioasis Updater.
5. Check whether the updater lists Y2 Rockbox / local ROM / installable
   software.
6. Capture screenshots and logs.

Do not connect the Y2 yet.

Questions to answer:

- Does the app launch cleanly?
- Does first-time setup complete?
- Where does it cache/download ROM files?
- Does it detect local `rom_y2.zip`?
- Does it reject the package name, ZIP layout, `history.ini`, scatter, or DA?
- Does it silently download another ROM instead of using the local file?

### Phase 3 - Inspect updater local paths

If local package detection is unclear, inspect the updater installation and
working files.

Likely places to check:

```bash
ls -la ~/Downloads
ls -la ~/Applications
ls -la ~/Library/Application\ Support
ls -la ~/.cache
find ~ -iname '*rom_y2*' 2>/dev/null
find ~ -iname '*Innioasis*' 2>/dev/null
```

Do not delete caches until their contents are documented.

### Phase 4 - Device detection only

Only after package detection is understood:

1. Start with the Y2 powered off.
2. Use a known-good USB-C data cable.
3. Follow the updater’s on-screen device detection instructions.
4. Stop before any write/flash confirmation.

Record:

- whether the Y2 is detected;
- exact updater messages;
- whether macOS prompts for permissions;
- any Terminal/MTKClient output;
- whether the device appears/disappears in System Information USB.

If the app exposes a log, save it.

No flash in this phase.

### Phase 5 - Preflight package validation on Mac

Before physical flashing, validate the package on the Mac:

```bash
shasum -a 256 rom_y2.zip
unzip -l rom_y2.zip | head -100
```

Expected project-owned test candidate hash:

```text
C315B43A6212A7E5EFB366C4546867EBF225E3B1FE10013C8DAE1723F4D74558
```

Expected important files:

```text
MTK_AllInOne_DA.bin
MT6582_Android_scatter.txt
history.ini
system.img
cache.img
userdata.img
preloader_eastaeon82_wet_kk.bin
```

If Codex on Mac has the full repo and Python available, run or port the local
validator before flashing.

### Phase 6 - Physical Mac flash test

Only do this after Phases 1-5 are clean.

Requirements:

- Y2 charged.
- Music/settings backed up.
- Official stock recovery path available.
- `rom_y2.zip` hash recorded.
- Updater package detection confirmed.
- Device detection confirmed.
- No unexpected package substitution by the updater.
- The original six-versus-nine comparison and the final 12-download plan are
  reconciled and recorded.
- The exact manual-tool/MTKClient write plan has been recorded.

Flash test acceptance:

- updater completes successfully;
- Y2 boots;
- no-button boot reaches Rockbox;
- playback works;
- controls work;
- Volume Down reaches Boot Settings;
- USB storage enable/disable/return works;
- normal power off works.

### Phase 7 - Official stock rollback from Mac

Do not mark Mac support as beta-supported until rollback is proven.

Rollback acceptance:

- official stock package selected intentionally;
- updater completes successfully;
- Y2 boots official stock normally;
- no Rockbox route remains active.

If the Mac updater cannot restore stock, document the exact supported recovery
route before public Mac support is claimed.

### Phase 8 - Public docs and release

Only after flash and rollback pass:

- add README macOS install section;
- add release note section;
- publish final `rom_y2.zip` hash;
- explain that flashing erases the player;
- distinguish Windows updater path from Mac updater path;
- list macOS as beta-supported only for the tested updater version and macOS
  version class.

## Immediate next task for Codex on Mac

The original detection task below has been completed offline with the installed,
signed InnioasisUpdater 1.1.7. Inspection confirms nine firmware payloads plus
`MBR`, `EBR1`, and `EBR2`, for 12 downloads with preloader last. The next physical task is to
capture that plan again with the real device workflow stopped before writing,
then separately approve the V88 Mac flash and stock rollback gate.

Original task:

```text
Goal: prove the current Innioasis Updater on macOS can launch, select Y2, and
hand off to the manual tool; then capture the tool's package and partition plan
without writing to the Y2.
```

Do not flash.

Concrete checklist:

1. Install or open Innioasis Updater on the Mac.
2. Complete first-time setup.
3. Use `artifacts/mac-v88-owned/rom_y2.zip` and verify its recorded hash.
4. Confirm how the manual tool receives or selects `rom_y2.zip`.
5. Determine where the updater expects ROM ZIPs.
6. Confirm whether the local package is listed/detected.
7. Capture the proposed partition list and stop before any write.
8. Save screenshots/logs and report exact results into a new local doc:

```text
00_project_docs/Y2_MAC_UPDATER_MAC_DETECTION_NOTES_YYYYMMDD.md
```

## Do not do these yet

- Do not push this branch.
- Do not edit GitHub releases.
- Do not publish `rom_y2.zip`.
- Do not tell users Mac support works.
- Do not connect and flash the Y2 before package detection is understood.
- Do not run direct MTKClient write commands outside the updater path.
- Do not assume Ryan's six-partition example is the final command.
- Do not change V88 firmware behavior to satisfy packaging.

## Related local docs

```text
SPYCE_Y2_RBOX_ARCHITECTURE.md
Y2_MAC_FLASH_NEXT_STEPS_20260731.md
Y2_RBOX_MAC_FUTURE_FEASIBILITY_HANDOFF_20260803.md
00_project_docs/Y2_MAC_UPDATER_SUPPORT_MILESTONE.md
00_project_docs/Y2_MAC_UPDATER_PACKAGE_INSPECTION_20260730.md
00_project_docs/Y2_ROCKBOX_BETA_V0.1.0_RELEASE.md
00_project_docs/FUTURE_FEATURES.md
00_project_docs/ROADMAP.md
```

## Short summary for a fresh Codex session

We are adding Mac install support for Y2 Rockbox. The firmware itself is the
physically tested V88 beta. Windows flashing works through InnioasisUpdater
1.1.2. The project-owned Mac `rom_y2.zip` exists, has raw `system`, `cache`, and
`userdata` images, and validates offline. The current community updater does not
flash Y2 directly on Mac; it hands users to the separate MTKClient-based manual
tool. Direct flashing is planned for a future commit and has not been tested by
Ryan on Mac hardware. Installed InnioasisUpdater 1.1.7 inspection resolves the
offline package-selection question in favor of 12 scatter-selected downloads;
the exact live plan must still be captured and stopped before any write.
Flashing and official-stock rollback remain unproven. The SPYCEMAGIC repository
remains the firmware source of truth and can later be linked directly from the
updater manifest.
