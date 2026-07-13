# Y2 Updater / Installer Research

Date: 2026-07-13

## 2026-07-13 Decision Update - Use This As The Primary Path

The project should now proceed on the Y1-style firmware-package path for Y2.

Reason:

```text
The official Innioasis Y2 firmware package and support recovery PDF are now the recovery basis.
```

This means hidden ADB / PackageInstaller discovery is no longer the main blocker. Continue to document ADB if it appears, but stop spending primary effort there.

The first modified package should still be conservative:

```text
probe system-app prototype first
Rockbox package second
button-selection/dual-launch later
```

Current validated first prototype:

```text
12_build_outputs/y2-probe-system-prototype
```

Expected diff:

```text
system.img only
```

Critical files must remain identical to official stock:

```text
preloader_eastaeon82_wet_kk.bin
MBR
EBR1
lk.bin
boot.img
recovery.img
secro.img
```

The Y1 method should be copied only as a method class: a full firmware/ROM package installed via the MediaTek low-level restore lane. Do not copy Y1 payload files.

## Question

Can we build a Y2 updater or installer like the Y1 uses to install Rockbox?

Short answer:

```text
Yes, we can probably build tooling around the Y2 updater/restore process.
No, we should not build or run a Y2 Rockbox firmware installer until we have a verified Y2 Rockbox payload and a tested restore/readback plan.
```

The Y1 installer model is not a simple APK sideload path. It is mostly a firmware flashing/orchestration path, with ADB/update helpers used only after the device is already prepared.

## What The Y1 Process Actually Does

Public Y1 sources show two different install/update modes:

1. Full install / restore:
   - User selects Rockbox or factory software in Innioasis Updater.
   - Updater downloads or accepts a `rom.zip`.
   - `rom.zip` contains a full firmware image set.
   - Updater runs SP Flash Tool / MTKClient style flashing against a powered-off MediaTek device.

2. Fast update:
   - Used after Rockbox or a prepared firmware is already installed.
   - Uses `update.zip`.
   - Can use USB storage or ADB/Wi-Fi ADB depending on device state.
   - This is not the first-install path on an unprepared stock device.

Current Rockbox-Y1 release assets confirm this split:

```text
rockbox.apk
rom.zip
rom_type_b.zip
update.zip
```

The Y1 `rockbox.apk` exists, but public instructions still recommend Y1 Helper / Innioasis Updater / SP Flash Tool for normal installation. Manual APK installation assumes ADB and often root/system changes.

## What A Y1 `rom.zip` Must Contain

The Innioasis Updater README says ROM packages must include all images needed by SP Flash Tool plus the Download Agent and scatter file.

The local updater code confirms the full install path requires at least:

```text
lk.bin
boot.img
recovery.img
system.img
userdata.img
```

SP Flash Tool configs additionally include:

```text
preloader
MBR
EBR1
secro.img
logo.bin
cache.img
```

This is a complete firmware package model. It is not just an APK installer.

## Y1 SP Flash Tool Config

The Y1 config in `13_external_tools/Innioasis-Updater/install_rom_sp.xml` uses:

```text
chip-name: MT6572
scatter: MT6572_Android_scatter.txt
preloader: preloader_g368_nyx.bin
connection: BromUSB
command: format-download
auto-format-flag: FormatAll
```

Enabled writes include:

```text
preloader
MBR
EBR1
lk.bin
boot.img
recovery.img
secro.img
logo.bin
system.img
cache.img
userdata.img
```

This explains why the Y1 path can install Rockbox even when stock UI is locked down: it replaces the relevant firmware images from outside Android.

## Existing Y2 Updater Clues

The cloned Innioasis Updater source already contains Y2 support:

```text
install_rom_sp_y2.xml
MT6582_Android_scatter_def.txt
history_y2_def.ini
preloader_eastaeon82_wet_kk.bin
Y2 model detection logic
rom_y2.zip asset handling
```

The Y2 SP Flash Tool config uses:

```text
chip-name: MT6582
scatter: MT6582_Android_scatter.txt
preloader: preloader_eastaeon82_wet_kk.bin
connection: BromUSB
command: format-download
auto-format-flag: FormatAll
```

This matches our official Y2 firmware package:

```text
MT6582_Android_scatter.txt
preloader_eastaeon82_wet_kk.bin
boot.img
recovery.img
system.img
cache.img
userdata.img
MBR
EBR1
lk.bin
logo.bin
secro.img
```

## Y2 MTKClient Path In The Updater Source

The updater source contains Y2-specific MTKClient logic because the Y2 uses an MBR/EBR/PMT style layout rather than a simple GPT partition-name write path.

For Y2, the updater builds a script that writes by scatter physical offsets. The intended Y2 write plan is:

```text
preloader -> boot1
preloader -> boot2
MBR
EBR1
lk.bin
boot.img
recovery.img
secro.img
logo.bin
system.img
cache.img
userdata.img
```

This aligns with our earlier MTKClient finding:

```text
printgpt fails because the Y2 is not GPT-based.
```

## Existing Y2 Stock Package Publication

GitHub release inspection found a current stock-ROM asset:

```text
repo: y1-community/y1-stock-rom
tag: 3.1.7
asset: rom_y2.zip
size: 354,780,496 bytes
```

This appears to correspond to the official Y2 3.1.7 firmware package we already have locally.

## Can We Build A Y2 Updater?

There are three possible meanings.

### 1. Y2 Stock Restore Updater

Feasible:

```text
Yes.
```

We already have:

- official Y2 firmware package
- scatter
- preloader
- updater source with Y2 config
- prior proof that BROM/preloader/DA handshake can work with the Y2 official preloader

Risk:

```text
Medium to high, because it flashes firmware and formats/writes userdata/cache/system.
```

This would be a recovery/restore tool, not a Rockbox installer.

### 2. Y2 APK Installer

Feasible:

```text
Only if ADB, PackageInstaller, or a reachable stock Android install trigger is found.
```

The Y1 updater can do ADB/Smart Drop/Fast Update work after preparation, but this does not solve the current Y2 blocker by itself.

Risk:

```text
Low if it uses normal ADB install after USB debugging is enabled.
Blocked today because Y2 ADB and PackageInstaller are not reachable from stock UI.
```

### 3. Y2 Rockbox Firmware Installer

Feasible later:

```text
Probably, but not yet.
```

To make this, we would need to produce a Y2-specific `rom_y2_rockbox.zip` or equivalent full firmware package. That means modifying at least one Android image, most likely `system.img` and possibly `userdata.img`, to include a Y2-safe Rockbox APK and required `.rockbox` resources.

Risk:

```text
High until we have a readback/restore plan and a validated Y2 Rockbox build.
```

## Do We Need To Replicate The Y1 Process?

If Innioasis support gives us ADB or a normal APK sideload route:

```text
No. Use the app-first path. Install the harmless probe first, then a Y2-patched Rockbox APK later.
```

If stock Y2 remains locked down and no ADB/PackageInstaller route exists:

```text
Yes, the Y1-style full firmware package path may become the realistic first-install path.
```

But replicating the Y1 process means building a firmware image installer, not a simple app installer.

## What A Safe Y2 Installer Plan Would Look Like

Do not start by flashing Rockbox.

Recommended staged plan:

1. Build a Y2 updater research harness that only validates packages offline:
   - confirms required files
   - confirms MT6582 scatter
   - confirms official preloader name
   - confirms image hashes
   - refuses Y1 packages

2. Build a stock-restore-only dry-run installer:
   - reads `rom_y2.zip`
   - prepares SP Flash Tool / MTKClient commands
   - prints exact actions
   - performs no writes

3. Do a read-only Y2 dump plan before any custom firmware write:
   - MBR/EBR-aware
   - verify partition offsets
   - preserve stock images from the physical device

4. Build and test a Y2-patched Rockbox APK outside firmware first if possible.

5. Only if app install remains impossible, create a minimal modified firmware package:
   - start from official Y2 3.1.7
   - modify the smallest safe surface
   - prefer adding a non-HOME probe/Rockbox app before launcher replacement
   - keep original boot, recovery, preloader, MBR/EBR, lk, secro, logo unchanged unless there is a concrete reason

6. Only after recovery is proven, consider launcher or boot-switching integration.

## Dual Launch Implication

The desired behavior:

```text
normal power-on -> stock
power-on with MENU held -> Rockbox
```

is deeper than the first Y2 installer.

The Y1 public stock-to-Rockbox chord appears to be installed-system behavior after Rockbox firmware is already present. It is not proof that Y1 changed the low-level bootloader to dual-boot at power-on.

For Y2, power-on button-chord boot selection would likely require one of:

- stock launcher/init-level key detection after Android starts
- a modified stock app that switches launcher/app mode
- boot image/init changes
- lk/preloader-level work

The last two options are much higher risk and should remain deferred.

## Current Recommendation

Do not build a flashing Rockbox installer yet.

Do build a Y2 updater/package research tool next if we want to move toward the Y1-style path. It should be dry-run only and should answer:

- Does a given zip look like a valid Y2 package?
- Would it flash only Y2 files?
- Which partitions would be written?
- Which files differ from official stock?
- Can we produce a stock restore package and command plan without touching the device?

This gives us useful forward motion without crossing into unsafe firmware writes.

## Sources

- Innioasis Updater README: https://github.com/y1-community/Innioasis-Updater
- Innioasis Updater troubleshooting / install flow: https://innioasis.app/Troubleshooting/
- Innioasis official downloads page: https://www.innioasis.com/pages/download
- Rockbox-Y1 README and release assets: https://github.com/rockbox-y1/rockbox
- Y1 stock-ROM release assets: https://github.com/y1-community/y1-stock-rom/releases/latest
- Local updater source clone: `13_external_tools/Innioasis-Updater`
