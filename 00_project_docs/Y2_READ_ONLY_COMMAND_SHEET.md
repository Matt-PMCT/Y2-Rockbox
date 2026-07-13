# Y2 Read-Only Command Sheet

Date: 2026-07-13

Status: staged only. Do not run until the Y2 is plugged in and a read-only backup session is explicitly approved.

## Purpose

This sheet converts `Y2_READ_ONLY_BACKUP_PLAN.md` into candidate commands for a future MTKClient session.

The first physical backup goal is to prove that the PC can read from the Y2 without flashing, formatting, unlocking, erasing, or writing anything.

## Physical Detection Evidence

Observed on 2026-07-13 during a powered-off button-held USB watch:

```text
MediaTek USB Port: COM8, USB\VID_0E8D&PID_0003\5&3A2575D7&0&9
MediaTek PreLoader USB VCOM (Android): COM7, USB\VID_0E8D&PID_2000\5&3A2575D7&0&9
ADB: no devices listed
```

Interpretation:

- The Y2 can expose the MediaTek preloader/VCOM interface while powered off.
- This supports read-only MTKClient detection.
- This does not provide an APK install or ADB route.

Dedicated pinhole-only watch on 2026-07-13:

```text
ADB: no devices listed
MediaTek VID_0E8D: not observed
File-CD/mass-storage: not observed
```

Current preferred physical entry for read-only MTKClient testing:

```text
Powered-off Y2 + volume-button-held USB connection
```

## Safety Rules

- Run read-only commands only: `ro`, `rs`, `r`, `rl`, `rf`, `dumppreloader`.
- Prefer `ro` raw offset reads first because this Y2 is MBR/EBR-based, not GPT-based.
- Do not run write/erase/unlock commands: `w`, `wf`, `wl`, `wo`, `e`, `es`, `ess`, `seccfg unlock`, `payload`, `plstage`.
- Do not use SP Flash Tool Download mode.
- Do not flash modified firmware.
- Stop if MTKClient asks for an unexpected auth/cert, reports unknown storage geometry, or identifies a chipset other than MT6582.

## Known Local Paths

MTKClient entrypoint:

```powershell
13_external_tools\Innioasis-Updater\mtk.py
```

Official Y2 preloader:

```powershell
Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin
```

Official Y2 scatter:

```powershell
Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\MT6582_Android_scatter.txt
```

Suggested dump folder:

```powershell
10_device_dumps\y2_readonly_20260713
```

## Preflight Commands

These can be run before the device is connected to confirm command syntax and Python dependencies:

```powershell
python "13_external_tools\Innioasis-Updater\mtk.py" --help
python "13_external_tools\Innioasis-Updater\mtk.py" r --help
python "13_external_tools\Innioasis-Updater\mtk.py" rl --help
python "13_external_tools\Innioasis-Updater\mtk.py" rs --help
python "13_external_tools\Innioasis-Updater\mtk.py" ro --help
python "13_external_tools\Innioasis-Updater\mtk.py" printgpt --help
```

Result on 2026-07-13:

```text
PASS - mtk.py --help
PASS - mtk.py r --help
PASS - mtk.py rl --help
PASS - mtk.py rs --help
PASS - mtk.py ro --help
PASS - mtk.py printgpt --help
```

## Live Session Notes From 2026-07-13

Observed during the first Stage 1 read-only attempt:

```text
MediaTek USB Port (COM8)                    VID_0E8D PID_0003
MediaTek PreLoader USB VCOM (Android) COM7  VID_0E8D PID_2000
MediaTek DA USB VCOM (Android) COM9         VID_0E8D PID_2001
```

Volume Down while connecting the powered-off Y2 was the most repeatable way to expose BROM (`PID_0003`, `COM8`).

The bundled updater MTKClient reached `Connected to stage2` with `MTK_DA_V5.bin` but stopped after `Reconnecting to stage2 with higher speed`.

The standalone `C:\Users\<user>\mtkclient\mtk.py` copy supports `--serialport DETECT` and `--noreconnect`, but its auto-selected `MTK_AllInOne_DA_mt6590.bin` failed during stage 2 upload with Windows `PermissionError(13, 'A device attached to the system is not functioning.', None, 31)`.

Next preferred Stage 1 retry is still a 512-byte `ro` read, but with the standalone MTKClient and the DA loader explicitly pinned to `MTK_DA_V5.bin`:

```powershell
python "C:\Users\<user>\mtkclient\mtk.py" ro 0x0 0x200 "10_device_dumps\y2_readonly_20260713\user_first_sector_standalone_v5.bin" --serialport DETECT --parttype user --loader "C:\Users\<user>\mtkclient\mtkclient\Loader\MTK_DA_V5.bin" --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
```

If this reaches `Reconnecting to stage2 with higher speed` and exits before the read, retry the same command with `--noreconnect` only after unplugging/re-powering the Y2.

Follow-up note: the pinned `MTK_DA_V5.bin` command was started once and waited correctly, but the watch window did not catch a usable BROM reconnect. A later retry did catch BROM, but standalone MTKClient reported `No da_loader config set up` / `No valid da loader found`. This did not create a dump file and did not run any write/erase/unlock operation.

Practical result: do not use standalone MTKClient with explicit `MTK_DA_V5.bin` as the primary path. Prefer the bundled updater MTKClient for the next Stage 1 read-only attempt because that path already parsed the loader and reached stage 2.

Bundled ordered retry result: started the bundled command first, then reconnected the Y2. The watch saw PreLoader `COM7` rather than a clean BROM handshake, and MTKClient kept retrying with handshake/configuration errors. No dump file was created.

## Device Session Stage 1: Connect Without Writing

Connect the powered-off Y2 only when ready for this stage.

Do not start with `printgpt`; earlier evidence indicates this Y2 uses MBR/EBR, and `printgpt` failed after DA stage 2. Use a tiny raw read from EMMC_USER instead.

```powershell
New-Item -ItemType Directory -Force "10_device_dumps\y2_readonly_20260713"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x0 0x200 "10_device_dumps\y2_readonly_20260713\user_first_sector.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
```

Expected safe outcome:

- MT6582/eMMC style target detected.
- A 512-byte first-sector dump is created.
- No write, erase, unlock, or download operation starts.

Stop if the output does not match the Y2/MT6582 expectation.

## Device Session Stage 2: MBR/EBR Raw Readback

Only after Stage 1 succeeds.

Candidate command:

```powershell
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x0 0x200 "10_device_dumps\y2_readonly_20260713\MBR.raw.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x80000 0x200 "10_device_dumps\y2_readonly_20260713\EBR1.raw.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
```

Interpretation:

- `ro` reads byte offsets and byte lengths.
- These offsets come from the official MT6582 scatter.
- These lengths match the official `MBR` and `EBR1` file sizes so hash comparison is direct.
- Compare the readbacks against official `MBR` and `EBR1` before any larger read.

## Device Session Stage 3: Small Raw Partition Readback

Only after MBR and EBR1 match the official package.

Candidate command:

```powershell
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x1d20000 0x3b308 "10_device_dumps\y2_readonly_20260713\UBOOT.raw.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x3d80000 0x21000 "10_device_dumps\y2_readonly_20260713\SEC_RO.raw.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x4400000 0x190c1 "10_device_dumps\y2_readonly_20260713\LOGO.raw.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
```

Do not read `ANDROID`, `CACHE`, or `USRDATA` until the small partitions are confirmed good.

## Device Session Stage 4: Larger Raw Partition Readback

Only after the small readbacks are verified.

Candidate command:

```powershell
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x1d80000 0x564800 "10_device_dumps\y2_readonly_20260713\BOOTIMG.raw.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x2d80000 0x5c2800 "10_device_dumps\y2_readonly_20260713\RECOVERY.raw.bin" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x5180000 0x33400000 "10_device_dumps\y2_readonly_20260713\ANDROID.raw.img" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x38580000 0x7e00000 "10_device_dumps\y2_readonly_20260713\CACHE.raw.img" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
python "13_external_tools\Innioasis-Updater\mtk.py" ro 0x40380000 0x32000000 "10_device_dumps\y2_readonly_20260713\USRDATA.raw.img" --parttype user --preloader "Y2\y2_v3.1.7-20260601\y2_v3.1.7-20260601\preloader_eastaeon82_wet_kk.bin"
```

This may take a long time and can consume significant disk space.

Use `rl` only as a secondary convenience command after raw offset reads are proven, because automatic partition parsing may assume GPT-style metadata.

Hash comparison note:

- `BOOTIMG.raw.bin` and `RECOVERY.raw.bin` should compare directly to official `boot.img` and `recovery.img`.
- `ANDROID.raw.img`, `CACHE.raw.img`, and `USRDATA.raw.img` are raw device readbacks; compare them against raw images produced from the official sparse files with `simg2img`, not against the sparse package files directly.

## Post-Read Verification

After any readback:

```powershell
Get-FileHash "10_device_dumps\y2_readonly_20260713\*.bin" -Algorithm SHA256
Get-ChildItem "10_device_dumps\y2_readonly_20260713" -Recurse | Select-Object FullName,Length
```

Record hashes in `PROGRESS.md` before any firmware-level prototype is considered.

## Plug-In Point

The Y2 is not needed for this sheet until `Device Session Stage 1`.

Before plugging in for MTKClient work, first do the safer ADB presence checks from normal powered-on stock firmware.
