# Y2 Mac Development Environment

Created: 2026-08-04 11:45:26 AEST (+1000)  
Last verified: 2026-08-04 13:36 AEST (+1000)  
Host: macOS 26.4.1 (25E253), Apple Silicon arm64, 32 GB RAM  
Workspace: `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox`

## Status

This Mac now holds the source history, verified firmware inputs, recovery
images, updater dependency, Mac packaging tool, and legacy Android compiler
archives needed to continue Y2 development without the Windows project volume.

The current source state is V93 at parent commit
`934100da301c854979cd524f3f99d813ce4eaf44` with Rockbox commit
`c10ef527d64a1c60081d4c70471174607650505d`. V93 passed 21/21 offline checks
on Windows but has not passed a physical device test. V88 remains the only
physically accepted public beta base.

No device was connected, written, or flashed while preparing this Mac.

## Installed Software

- Homebrew 6.0.13
- Docker Desktop 4.71 / engine 29.4.1
- Android platform-tools
- Homebrew `e2fsprogs`, `coreutils`, `gnu-sed`, `dos2unix`, `rsync`, `make`
- Homebrew OpenJDK 17 and Python 3.10
- `/Applications/InnioasisUpdater.app` 1.1.7

The installed updater app is arm64, signed by Team ID `B3CB9YD44P`, notarized
by Apple, and accepted by Gatekeeper. It was installed from the current manual
tool URL embedded in the community updater. The app was not launched.

## Legacy Build Boundary

Rockbox Android still requires Java 8, Android API 19, build-tools 19.1.0, and
NDK r10e. Those x86_64-era components run in the pinned Docker image
`y2-legacy-android:20260804`; modern Java 17 is used only by `sdkmanager` while
building the image.

Cached archives:

```text
/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox-toolchains/downloads/android-ndk-r10e-linux-x86_64.zip
SHA-256 ee5f405f3b57c4f5c3b3b8b5d495ae12b660e03d2112e4ed5c728d349f1e520c

/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox-toolchains/downloads/commandlinetools-linux-11076708_latest.zip
SHA-256 2d2d50857e4eb553af5a6dc3ad507a17adf43d115264b1afc116f95c92e5e258

/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox-preservation/y2-legacy-android-20260804.tar.gz
Size 2,977,535,187 bytes
SHA-256 844d14ca69cd1599c31781732e42ae5297146e376f6ffe8dae6b20894c9530a8
```

The final image ID is
`sha256:dfe9af045e53960c39d5db6d8ba2b873a095c3a4365f6a16a85882703f37d2c7`.
Restore it offline with `docker load` from the preserved archive.

Build or verify the container:

```bash
00_tools/bootstrap_y2_mac_dev.sh
00_tools/run_y2_v93_container.sh preflight
```

Run the full V93 compile, system-image assembly, Windows ZIP assembly, and
offline validation:

```bash
00_tools/run_y2_v93_container.sh build-v93
```

The V93 chain was ported away from stale WSL-relative base and libsparse paths.
It now consumes the verified local V88 release and discovers `simg2img` and
`img2simg` from the active Linux environment.

This command completed on 2026-08-04 and passed 21/21 offline checks. The
Mac-built development output was:

```text
APK SHA-256:    2E416CF1C79F225F11D5FAB6AEFE91D7AACEC983D63210C1626064D0C9B48AD6
system SHA-256: 50ABEE6CAFE9036986931AB945018EAB94DC8B0E98F2D54D2610701889D0887C
Windows SHA-256:B42AE2B9B8ABF1404F8C9EE8F234A91BA8AE747FEF526D54CF2D17ACB6AD2E41
```

These are valid development rebuilds, not byte-identical reproductions of the
historical V93 outputs. `classes.dex` is byte-identical, but the rebuilt
`librockbox.so`, nested Rockbox resources, APK signature, and therefore the
filesystem image differ. The exact historical APK private key and incremental
native object state were not present in the Windows folder. The only keystore
found there was preserved locally and checksum-locked for consistent future
development builds:

```text
local-inputs/toolchains/y2-android-debug.keystore
SHA-256 94da319b65c2514e84daaa6315eef0fac8eaec33ed8ee4d4d330d0ff09f4d232
```

## Mac Package

The project-owned unified entry point and Mac package builder are:

```text
00_tools/y2_pipeline.py
00_tools/build_y2_mac_rom.py
```

Immutable profiles under `config/build-profiles/` bind stock, inherited
integration base, Rockbox revision, SPYCE revision, canonical ZIP hash,
packaging names, and qualification. Run:

```bash
python3 00_tools/y2_pipeline.py all --profile <profile-id>
```

The pipeline creates or verifies the canonical firmware ZIP, emits it unchanged
as the Windows artifact, and then builds `rom_y2.zip` from that exact emitted
Windows file. The Mac builder adds the Download Agent and history file,
converts `system.img`, `cache.img`, and `userdata.img` from Android sparse to
raw, and validates partition fit. It does not use a third-party Y2 ROM.

The same builder was run twice against the preserved SPYCEMAGIC V93 Windows
ZIP. Both results were byte-identical:

```text
artifacts/mac-v93-offline/rom_y2.zip
Size: 423,545,472 bytes
SHA-256: 53AD1BE4621A2043A87C0582F7A0F79E1126F2D9C0279AD5D1C0CDFB35956F3F
```

All 12 untransformed source payloads are byte-identical to V93; the three
sparse filesystem images pass raw conversion, hash recording, and partition
bounds. V93 still has no physical acceptance.

The current Mac-hosted V93 source build is separately locked as
`y2-v93-development`. Its Windows ZIP SHA-256 is
`B42AE2B9B8ABF1404F8C9EE8F234A91BA8AE747FEF526D54CF2D17ACB6AD2E41`,
and the derived Mac ROM SHA-256 is
`05E4432608306AAE0B3EBA08B35E8A1685F692C357077B21BA5D5AB4D340C31C`.

## Current Mac Flash Finding

The community updater's current source still sets
`Y2_MTKCLIENT_INSTALLS_ENABLED = False`. Its Mac flow downloads and opens the
separate signed InnioasisUpdater 1.1.7 tool.

Offline inspection of that tool's bundled `app.flash_service` shows that the
Mac LEGACY path:

- parses the supplied MT6582 scatter;
- converts Android sparse images to raw;
- includes the full scatter-selected firmware set;
- uses segmented writes for user-area partitions;
- moves preloader to the end; and
- retains retry, readback, layout, and BROM recovery safeguards.

The old approximate six-partition command is therefore not the implementation
used by this app. The official scatter selects nine firmware payload partitions
plus the `MBR`, `EBR1`, and `EBR2` partition-table images, for 12 downloads in
total. The app uses Download Only semantics, preserves protected partitions,
verifies the legacy partition-table writes, and moves preloader last. This still
requires a captured live write plan and a supervised physical stock rollback
before Mac support or experimental flashing can proceed.

## Preserved Inputs

Untracked large inputs live under `local-inputs/`; their authoritative hashes
and source commits are recorded in `config/y2-mac-inputs-v93.json`. Git bundles
live in `/Users/bryce/Developer/GitHub/RockBox Y2/y2-rbox-preservation` for the parent project,
Rockbox submodule, inspected updater revision `58c79b3`, and current updater
main revision `ce4db57` as observed on 2026-08-04.

Run the environment audit at any time:

```bash
python3 00_tools/check_y2_mac_dev_environment.py
```

A weekly report-only LaunchAgent checks the Innioasis Y2 label, Y1-specific
Rockbox branch, official Rockbox stable/master, and community updater. It
writes `local-state/upstream-checks/latest.md` and cannot download, modify,
build, or flash anything. Run it manually with:

```bash
python3 00_tools/check_y2_upstreams.py
```

## Next Safe Work

1. Complete `Y2_MAC_STOCK_RECOVERY_GATE_20260804.md` using the locked
   `y2-stock-3-1-7-recovery` profile: readback first, Mac stock restore, V88
   reinstall, and a second Mac stock restore.
2. Keep V93 on the development track until stock recovery and its separate
   runtime physical gate pass; do not substitute it for the released beta.
