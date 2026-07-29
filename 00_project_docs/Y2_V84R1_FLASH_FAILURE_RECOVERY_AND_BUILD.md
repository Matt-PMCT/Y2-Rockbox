# Y2 V84R1 Flash Failure, Recovery, and Build Handoff

Date: 2026-07-28 (Australia/Sydney)

Status: V84 three-partition package rejected for InnioasisUpdater; device
requires official-stock recovery; V84R1 full package reproduced and passed
12/12 offline checks plus generic validation

## What happened

The installed InnioasisUpdater 1.1.2 did not honor the V84 Download Only
contract. Offline inspection of its packaged `app.flash_service` shows the
Windows command uses:

```text
flash_tool.exe -c format-download -s <scatter> -d <DA> -t without -r
```

The SP Flash Tool session independently proves the behavior:

```text
DLPlugFmtAll Command::Create
Format_ALL(0x0, 0x1d2880000)
100% of flash has been formatted
```

That range is 7,827,095,552 bytes (7.29 GiB), the complete eMMC. The updater
then wrote only the three images present in the selective package and ended
with error 6104. The retry appeared as raw BROM `0E8D:0003`, not the preloader
port, and failed with 5054:

```text
S_DL_GET_DRAM_SETTING_FAIL
[EMI] Obtain DRAM Failed
```

The firmware settings code did not execute and is not implicated. This is a
package/frontend flash-mode mismatch.

The detailed retry log makes the missing recovery input explicit:

```text
EMIBloaderInfoParser::LoadBloaderFile(): file_length(0) is NOT valid
DACmdV4::SyncWithDA(): EMI setting () is not ready
```

The V84R1 and official-stock full packages select the exact official
120,384-byte Y2 preloader instead of presenting an empty preloader source.

## Preserved evidence

```text
evidence/v84-targeted-format-download-failure-20260728/
12 original SP Flash Tool log files
1,744,765 bytes
SHA-256 mismatches: 0
```

Sessions:

- 23:13: official-stock full package, successful;
- 23:17: selective V84, full format then error 6104;
- 23:20: raw-BROM retry, DRAM/EMI error 5054.

Relevant installed-tool hashes:

```text
InnioasisUpdater.exe
640009644358705B48835A6AB3A2FDEB2FEB3847245FC642B1DF69522F97BF6B

flash_tool.exe
7327C819A21D19C9069B81CC7714BA3A3552873C2CDA287D7B390103137ED183

console_mode.xsd
008310EC6F35E3A64AF2A31B68918C41CE752718CF64E801CA604DB0ADAE6677

MTK_AllInOne_DA.bin
866F41ABFEDF45EC56C937701F6370329219FCD150614AC9D8CA1923E5A930B2
```

The bundled schema defines `format-download` and `download-only` as separate
commands. The updater chose the former.

## Immediate recovery decision

Keep the Y2 disconnected and do not retry the selective V84 ZIP.

The verified first recovery package is:

```text
Y2 - Stock/y2_v3.1.7-20260601.rar
326,156,573 bytes
SHA-256 55BDFDE4DC034C945699DFF47FB6C0E7BA132687C4FFDFD58F0DCC12499CD46D
```

Its 24 extracted files match the verified stock reference exactly. The 23:13
log proves this package selected the official preloader, initialized DRAM,
wrote the complete restore set, and completed successfully through the same
updater. A real recovery write still requires explicit approval.

After recovery, require a normal stock boot before any V84 test.

## V84R1 packaging correction

```text
build-intermediates/y2-v84r1-innioasis-updater-full.zip
366,783,952 bytes
SHA-256 5E503D03E4615F14AE4EE307DBED14172A2240379CBD1AD89418F35DFE78A263
```

V84R1 changes packaging only. The V84 boot-settings code and image bytes are
unchanged. The ZIP uses the official full scatter and contains all 12 selected
restore images. These are exact official-stock bytes:

- preloader;
- MBR, EBR1, and EBR2;
- secro;
- cache;
- userdata.

The intended V84 changes remain in LK, boot, recovery, logo, and system.

Offline results:

```text
Dedicated packaging checks: 12/12 PASS
Generic Y2 package shape: PASS
Second complete build: byte-for-byte identical
```

Reports:

```text
Progress logs/v84r1-offline-validation/validation.json
Progress logs/v84r1-offline-validation/validation-summary.txt
Progress logs/v84r1-offline-validation/v84r1-generic-validation.json
Progress logs/v84r1-offline-validation/v84r1-generic-validation.md
Progress logs/v84r1-offline-validation/v84r1-official-stock-validation.json
Progress logs/v84r1-offline-validation/v84r1-official-stock-validation.md
```

## Physical gate

Follow `V84R1_RECOVERY_AND_PHYSICAL_GATE_CHECKLIST.md`.

V84R1 is not release-approved. The next physical action is stock recovery,
not a blind retry of V84R1. Only after stock boots should the operator choose
between a separately proven genuine Download Only lane and the full V84R1
combined restore/test package.
