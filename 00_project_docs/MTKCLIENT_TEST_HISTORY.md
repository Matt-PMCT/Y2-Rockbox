# MTKClient Test History

Newest updates go at the top of this file.

## 2026-07-13 - Live Read-Only Stage 1 Attempt

Command family tested:

```text
ro 0x0 0x200 <dump-file> --parttype user --preloader <official Y2 preloader>
```

Safety result:

- No write, flash, erase, unlock, format, or SP Flash Tool command was run.
- No dump file was created.
- The attempted read size remained 512 bytes from `EMMC_USER` offset `0x0`.

Observed USB states:

```text
MediaTek USB Port (COM8)                    USB\VID_0E8D&PID_0003\5&3A2575D7&0&9
MediaTek PreLoader USB VCOM (Android) COM7  USB\VID_0E8D&PID_2000\5&3A2575D7&0&9
MediaTek DA USB VCOM (Android) COM9         USB\VID_0E8D&PID_2001\5&3A2575D7&0&9
```

Physical entry notes:

- Volume Down while connecting powered-off Y2 repeatably exposed BROM as `VID_0E8D&PID_0003` on `COM8`.
- No-button and PreLoader-only paths were less useful for the read-only MTKClient session.

Bundled updater MTKClient result:

- Entrypoint: `13_external_tools\Innioasis-Updater\mtk.py`
- Loader selected in log: `MTK_DA_V5.bin`
- Reached:
  - BROM handshake
  - security bypass
  - DRAM init with official Y2 preloader
  - stage 2 upload
  - `Connected to stage2`
- Stopped after:

```text
DALegacy - Reconnecting to stage2 with higher speed
```

No stderr was recorded and no 512-byte readback was created.

Standalone MTKClient result:

- Entrypoint: `C:\Users\<user>\mtkclient\mtk.py`
- Auto-selected loader in failing run: `MTK_AllInOne_DA_mt6590.bin`
- Reached BROM handshake and DA upload start.
- Failed during stage 2 upload with:

```text
serial.serialutil.SerialException: Cannot configure port, something went wrong.
Original message: PermissionError(13, 'A device attached to the system is not functioning.', None, 31)
```

Current interpretation:

- BROM access and Y2 identification are still good.
- The current blocker is DA loader / Windows COM reconnect behavior.
- Next read-only attempt should keep the same 512-byte `ro` target but explicitly pin `MTK_DA_V5.bin`, because that loader path got farther than the standalone auto-selected loader.
- A follow-up pinned `MTK_DA_V5.bin` standalone attempt started and waited, but the watch window did not catch a usable BROM reconnect and no readback file was created.
- A later both-volume retry did catch BROM on `COM8` with standalone MTKClient and explicit `MTK_DA_V5.bin`, but failed before DA upload:

```text
DAconfig - [LIB]: No da_loader config set up
DALegacy - [LIB]: No valid da loader found... aborting.
DaHandler - [LIB]: Failed to upload da.
```

This means the standalone client cannot use that V5 loader path directly. The bundled updater MTKClient remains the better candidate because it previously parsed `MTK_DA_V5.bin` and reached stage 2.

Bundled ordered retry after unplug/reconnect:

- Entrypoint: `13_external_tools\Innioasis-Updater\mtk.py`
- Command target: 512-byte `ro` from `EMMC_USER` offset `0x0`
- Tool was started first, then the Y2 was reconnected.
- Windows exposed `MediaTek PreLoader USB VCOM (Android) (COM7)`.
- Log repeated:

```text
Preloader - [LIB]: Status: Handshake failed, retrying...
DeviceClass - [LIB]: Couldn't get device configuration.
```

No dump file was created. The command was stopped after the watch window.

## 2026-07-12 - Progress Log Review

Source logs reviewed:

```text
Progress logs/y2_brom_success_log.txt
Progress logs/y2_printgpt_dram_fail_log.txt
Progress logs/y2_official_preloader_dram_success_stage2_fail.txt
Progress logs/y2_official_preloader_noreconnect_printgpt.txt
```

## Confirmed True

- BROM mode is reachable on the Y2.
- Working BROM USB identity is `0E8D:0003`.
- Working BROM COM port observed in logs is `COM8`.
- MTKClient can handshake in BROM mode.
- Chip family is detected as `MT6582/MT6574/MT8382`.
- Hardware code is `0x6582`.
- Hardware subcode is `0x8a00`.
- Hardware version is `0xca01`.
- Software version is `0x1`.
- ME_ID is `54A4AC63E3DA01065B4757637356A2EE`.
- Target config is `0x0`.
- MTKClient reports:
  - `SBC enabled: False`
  - `SLA enabled: False`
  - `DAA enabled: False`
  - `SWJTAG enabled: False`
  - `Root cert required: False`
  - `Mem read auth: False`
  - `Mem write auth: False`
  - `Cmd 0xC8 blocked: False`
- MTKClient considers the device unprotected in BROM mode.
- With the official Y2 preloader supplied, DRAM init can succeed.
- Successful DRAM init reported:
  - `EMI-Version 0xc`
  - `RAM-Length: 0xbc`
  - `M_EXT_RAM_RET: 0`
  - `M_EXT_RAM_TYPE: 0x2`
  - `M_EXT_RAM_CHIP_SELECT: 0x0`
  - `M_EXT_RAM_SIZE: 0x40000000`
- Stage 2 upload can complete successfully with the official preloader.
- Stage 2 connection can complete successfully with the official preloader.
- eMMC info can be read after successful stage 2.
- eMMC facts reported:
  - `m_emmc_ret = 0x0`
  - `m_emmc_boot1_size = 0x400000`
  - `m_emmc_boot2_size = 0x400000`
  - `m_emmc_rpmb_size = 0x80000`
  - `m_emmc_ua_size = 0x1d2000000`
  - `m_emmc_cid = 4e58324d15010046e0f5444d42063522`
  - `m_emmc_fwver = 0600000000000000`

## Failed / Superseded Attempts

- `gettargetconfig` succeeded after waiting for BROM and connecting to `COM8`.
- `printgpt` without the correct Y2 preloader reached DA stage 1 but failed DRAM init:
  - `EMI-Version 0x15`
  - `RAM-Length: 0x0`
- A later official-preloader `printgpt` attempt improved DRAM init:
  - `EMI-Version 0xc`
  - `RAM-Length: 0xbc`
  - `M_EXT_RAM_SIZE: 0x40000000`
- One official-preloader attempt failed during stage 2 upload with a Windows serial error:
  - `PermissionError(13, 'A device attached to the system is not functioning.', None, 31)`
- A later official-preloader attempt uploaded and connected to stage 2 successfully, read eMMC info, then failed at GPT reading:
  - `Error reading gpt, please read whole flash using "mtk rf flash.bin".`

## Current Interpretation

The old "DRAM init fails" blocker is superseded when the official Y2 preloader is supplied. The current confirmed state is:

```text
BROM handshake works.
Official Y2 preloader enables DRAM init.
DA stage 2 can upload and connect.
eMMC info can be read.
MTKClient printgpt fails because this Y2 uses MBR/EBR, not GPT.
```

The correct next MTKClient direction is not more `printgpt`. It is MBR/EBR-aware read-only analysis or a carefully planned read-only dump. Do not run any dump or readback command against the real Y2 unless the user explicitly approves it.

## Safety Notes

- These logs do not justify flashing, formatting, erasing, unlocking, or writing partitions.
- MTKClient saying the device is unprotected only means access is technically possible; it does not make write operations safe.
- Do not run `mtk rf flash.bin` automatically. It is read-oriented but large and real-device-touching, so it needs explicit approval and a storage/time plan.
