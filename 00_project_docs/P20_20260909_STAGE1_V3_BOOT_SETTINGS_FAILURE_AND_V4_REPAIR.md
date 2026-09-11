# P20 Stage 1 V3 Boot Settings Failure and V4 Repair

Date: 2026-09-09 (Australia/Sydney)

Status: **V3 FAILED; V4 OFFLINE PASS; PHYSICAL RETEST REQUIRED**

Publication: **BLOCKED**

Rockbox FM work: **BLOCKED until Stock 3.2 Gate 1 and native Stock FM pass**

## Physical V3 result

The exact frozen Stage 1 V3 package was written with the guarded five-target
writer. UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID passed full post-write
readback. PRELOADER, partition tables, SEC_RO, CACHE, USRDATA and protected
state were not written.

The first cold boot took about 40 seconds because Android performed one-time
package reconciliation. The second cold boot restored the accepted Beta V2
presentation: SPYCE first, correct animation timing, Rockbox root in 28
seconds, no upper artifacts, screen timeout, Centre wake and Power sleep.

Playback, pause/resume, volume, previous/next, seeking, long-volume track skip,
context navigation and the complete Rockbox USB Storage cycle passed. Stock
selection in Boot Settings exposed a release-blocking failure:

- `Save & Restart` stayed disabled;
- the button read `Finishing startup...`;
- Back displayed the unsaved-change confirmation, but attempting to save
  returned `Finishing startup. Please wait`;
- `sys.boot_completed=1`, Rockbox and its provider processes were alive, and
  the effective route was `settings`;
- `y2.boot_save.ready` was empty.

V3 must not be published or used as the Stage 1 baseline.

## Exact root cause

Boot ID:

`9a8c3927-1c1f-4281-89eb-374f6e27f569`

The root presentation guard remained alive and repeatedly invoked the accepted
Beta V2 broker. Its log recorded:

```text
event=presentation-release route=settings reason=settings-foreground
guard=presentation-complete persistent_system_broker=armed route=settings
system_broker=unavailable helper-ready-failed exit=4 output=
```

Kernel and Android logs showed every broker-owned `content` process failing in
Dalvik before reaching the provider:

```text
ERROR: must specify non-'.' bootclasspath
CreateJavaVM failed: dvmClassStartup failed
JNI_CreateJavaVM failed
```

The V3 first-boot repair correctly removed Android's command-line content
client from the presentation-critical path, but its later init-owned broker
process did not inherit a usable Stock 3.2 `BOOTCLASSPATH`. Consequently its
three readiness mailbox queries returned exit 4 forever and the current-boot
save-ready property was never published.

This explains why the Rockbox runtime and USB tests passed while Boot Settings
could not save. It is not an eMMC, route-map, provider, APK, Rockbox core or
Stock 3.2 filesystem failure.

## Live read-only diagnosis and bounded proof

ADB was used only after the failure. No firmware operation was active. The
provider returned `No result found` normally from an interactive shell, proving
that the app/provider path was alive. A deliberately invalid classpath
reproduced the broker failure. Supplying the exact classpath exported by the
installed Stock 3.2 init environment allowed all three readiness queries and
the broker's current-boot ready event to complete.

That final diagnostic published `y2.boot_save.ready` for the current boot and
may have enabled the button temporarily. It does not repair the installed
firmware and was not used to claim a pass. The device was unplugged without a
firmware operation. V3 remains failed.

## V4 correction

V4 starts from the exact V3 package:

`38269ad1e8788c3223ffeec2c5375b092335a76cf5b89a5bc4fd6404d887cd36`

It changes only `sbin/y2v40routeguard.sh` inside `boot.img` and
`recovery.img`. The guard binds the exact Stock 3.2 Android boot classpath only
to the broker's `ready` and `poll` child processes. The presentation-critical
path still performs no Android content query, and system.img, the accepted
Beta V2 APK/native core, LK, logo and scatter remain byte-identical to V3.

V4 package:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v4-TEST.zip`

SHA-256:

`5a2b40a90df7b9888d2abfdd4854ea8c561b174d7471e2f46a65fbad7ab4ff10`

Supporting identities:

- repaired guard: `80a64742d5f55a79d663f60ac542485d5c2a7e9bdb3857aeeee7b1cb72342c4a`
- boot image: `8506b6e2d4e2f9d085b1686ba08e01ce15e4c1fa7691458ff31effb9ffa43718`
- recovery image: `bc3cc4e282c58593864fe4dff3b689a13d9a5751ec0ccd3f331979b9dc30f017`
- writer manifest: `25121e553b8f6a6b3b761bf9b501216c9b309d4f5260a083d0220b1cda310416`
- guarded writer binding: `ff1b679277aafa95f8d56d4c917bf2ccea850dc15050e34dcdf161e19fb9e0c1`
- execution wrapper: `8c528d6e78d3124e566591083bf25c6c8d888806d27a9c54ccc2e4b1d9556d81`
- unchanged decoded Android image: `bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`

## Offline qualification

- deterministic rebuild: byte-for-byte PASS;
- build provenance pinned to clean V3 source commit
  `74ffcdb71f0145311e692d3347591a906a107368`, never live HEAD;
- ZIP CRC, inventory, order and checksums: PASS;
- V4 payload delta from V3: only boot.img and recovery.img;
- each ramdisk delta: only `sbin/y2v40routeguard.sh`;
- kernels, second stage, DT and MTK wrapper fields: unchanged;
- exact Stock 3.2 classpath is applied to broker ready and poll only;
- shell syntax: PASS;
- five-target state-preserving writer plan: PASS;
- read-only MBR, EBR1 and EBR2 prewrite identity probes retained;
- full UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID readback retained;
- entry through generic `python3` re-executes the hash-pinned Python 3.10.20
  updater runtime before loading updater bytecode;
- whole-user erase, format, protected writes and automatic retry blocked;
- publication remains blocked.

## Next physical gate

1. Power the current V3 device off normally while unplugged.
2. Leave the diagnostic SD inserted.
3. Run the V4 guarded writer and connect the powered-off Y2 once at its live
   USB wait.
4. Require all identity probes, five writes and five complete readbacks to
   pass naturally.
5. Unplug, pinhole once, then cold boot normally. Require SPYCE first, no upper
   artifacts and Rockbox root within 30 seconds.
6. Verify screen timeout, Centre wake and Power sleep.
7. Power off, boot while holding Volume Down, and require Boot Settings to
   leave `Finishing startup...` automatically.
8. Save Y2 Stock and require automatic restart into responsive Stock 3.2.
9. Only after that pass, test native Stock 3.2 FM with wired headphones.

Do not resume Rockbox FM integration until these gates pass.

## V4 physical write and first two cold boots — 2026-09-10

The guarded five-target write completed with the MBR/EBR identity probes and
complete UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID readbacks passing. Two
subsequent cold boots both reached a responsive Rockbox root with no upper
artifacts; screen timeout, Centre wake and Power sleep passed. The operator
measured approximately 33 seconds from pressing Power to Rockbox root on each
boot, so the external 30-second observation was initially held as a failure
pending evidence review.

The diagnostic SD record shows that this was not a V4 code-path regression:

- accepted V3 presentation release: uptime `27.24` seconds;
- V4 presentation release: uptime `27.37` seconds;
- measured internal delta: `+0.13` seconds.

The remaining difference between the device uptime and the operator's
approximately 33-second wall-clock observation is the pre-Android power and
bootloader interval, which the Android uptime clock does not represent. Prior
28-second operator measurements were approximate. V4 therefore preserves the
accepted V3 Android presentation timing, but this does not waive the remaining
functional gate: the repaired Boot Settings broker must still become ready,
save Y2 Stock and restart successfully.

Archived SD evidence:

`build-intermediates/beta-v2.5-stock-3.2.0-baseline-v4/physical-boot-20260910-sd-evidence`

## V4 Stage 1 route and Stock-version qualification

After the SD evidence was archived, the installed V4 device was cold-booted
into Boot Settings. The repaired readiness gate completed: `Save & Restart`
was enabled rather than remaining at `Finishing startup...`. Selecting Y2
Stock saved successfully and restarted automatically. Stock reached its root
UI, the expected storage-change popup appeared, screen timeout worked, and
wheel/button input was responsive. Settings -> About reported `System version
3.2.0`.

This passes the Stage 1 objective: accepted Beta V2 behavior coexists with an
operational Stock 3.2.0 route. The exact physically exercised local candidate
remains SHA-256
`5a2b40a90df7b9888d2abfdd4854ea8c561b174d7471e2f46a65fbad7ab4ff10`.
It remains a TEST-labelled, publication-blocked artifact until a production
package is generated from these exact payloads and that exact production
artifact receives its required release checks.

The Stock 3.2 FM application opened and could change frequency, but only static
was heard. That observation is not sufficient to blame the V4 integration or
the Y2 hardware. The next control is a pristine restore of the complete
official Stock 3.2 archive, followed by the same wired-headphone FM test. If
pristine Stock also produces only static, FM must not be claimed for Beta V2.5
and the receiver/antenna work moves to V3. If pristine Stock receives normally,
the V4 integration remains the cause and Beta V2.5 publication stays blocked.

Pristine control package (local physical test only):

`build-intermediates/y2-official-stock-v3.2.0-20260813-full-TEST.zip`

SHA-256:

`98773bfcce878bb890d1e3be43508098cda10d6fa566216fb76aa72dab958f72`

The control contains the 12 downloadable official payloads byte-for-byte,
performs no whole-user format or auxiliary protected reset, requires the exact
known Y2 CID/geometry, and writes the official preloader last. Cache and
userdata are official Stock payloads, so Stock setup state will be reset.

The earlier FM analysis warned against writing the FM-build preloader to the
original/non-FM hardware without first reconciling the hardware revision. A
byte-level comparison completed before physical authorization found that the
3.2.0 FM, 3.2.1 non-FM and 3.1.7 preloaders differ only in the printed build
timestamp at `0x17c74..0x17c7d` and the trailing signed/checksum block at
`0x1d520..0x1d63f`; their remaining bytes are identical. MBR, EBR1, EBR2, LK,
logo, SEC_RO, cache and userdata are also byte-identical between 3.1.7 and the
3.2.0 FM package. With the exact Y2 CID/geometry gate, no protected writes,
preloader-last order and no automatic retry, the 12-target control therefore
replicates the official clean update while keeping the diagnostic SD removed.

## Pristine official Stock 3.2 FM control result — 2026-09-10

The guarded 12-target control completed naturally against the exact known Y2.
MBR, EBR1 and EBR2 sample readbacks passed before the final preloader write;
the official preloader was written to EMMC_BOOT_1 last. The device was then
unplugged, pinhole-reset and cold-booted with no SD card installed.

The clean first boot showed the Innioasis static logo, Media Scan popup and
language-selection screen. After English was selected, the Stock root UI was
responsive and Settings -> About reported `System version 3.2.0`. This
confirms that the control reproduced a clean official Stock 3.2.0 install,
including reset Stock userdata, rather than exercising the hybrid V4 Stock
route.

With wired headphones connected, native Stock FM opened and produced only
very quiet static. Automatic channel scan completed with `No frequency
available`. Manual tuning to 104.9 MHz and waiting did not produce programme
audio; the quiet static remained and was only readily audible near full
volume.

This control rules out the V4 Rockbox/Stock integration as the cause of the FM
reception failure. The exact official clean Stock 3.2.0 build exhibits the
same failure on this physical Y2. The evidence is consistent with the prior
firmware analysis: the tuner software path opens, but this original Y2 does
not deliver a usable RF/antenna signal. Beta V2.5 must therefore make no
Rockbox FM claim. FM receiver/antenna investigation is deferred to V3 and is
not a Beta V2.5 release gate.

Next, reinstall the exact V4 candidate with the preserved diagnostic SD,
repeat the concise Beta V2 regression and Stock 3.2 route checks, then derive
the production Beta V2.5 package from the physically proven payloads. Do not
publish until that production artifact passes its release-integrity gates.

## Clean-Stock first-boot V4 failure and V5 correction — 2026-09-10

After the pristine Stock 3.2 control, the exact V4 five-target candidate was
written again. All five complete post-write readbacks matched. Its first cold
boot did not release the native SPYCE animation after 90 seconds, despite
multiple haptics. A pinhole reset was required. The immediately following
cold boot passed at 28 seconds with no upper artifacts.

The diagnostic evidence proves that Rockbox was healthy underneath the stuck
animation on the failed boot:

- route dispatch: approximately 18.6 seconds uptime;
- title ready: approximately 21.1 seconds uptime;
- Rockbox root ready and one-shot haptic: approximately 23.7 seconds uptime;
- `Y2RouteShieldService` received root-ready and released its wake lock;
- the init-owned presentation guard log contains only its startup record and
  never records title release or its 45-second hard fail-open.

The exact cause is an Android init lifecycle race. The guard is explicitly
started after `post-fs-data`, but it is a `late_start`, `oneshot` service.
Stock 3.2 first-boot framework reconciliation invokes
`class_reset late_start`, which kills the guard. Once reaped, a oneshot service
is disabled, so the later `class_start late_start` cannot bring it back. Normal
subsequent boots do not take this first-boot reset path, explaining why the
second boot passed.

V5 is the minimal isolated correction. It remains byte-for-byte V4 except for
`factory_init.rc` and/or `init.rc` inside boot and recovery. Those files now
issue `restart y2v40routeguard` after each of the two framework-restart
triggers. The service class, oneshot behavior, post-filesystem start, guard
script, Rockbox, Stock 3.2 system, LK and logo are unchanged.

V5 local TEST artifact:

`build-intermediates/Y2-Rockbox-Beta-v0.2.5-beta-v2.5-stock-3.2.0-baseline-v5-TEST.zip`

SHA-256:

`bec7b97737c3f6ef1e4594540116fb38f41bb5837cfeb34d86a7cc0d153302f8`

Offline gates passed:

- deterministic rebuild produced the same package hash twice;
- only `boot.img` and `recovery.img` differ from frozen, read-back V4;
- ramdisk deltas are limited to `boot.img:factory_init.rc`,
  `boot.img:init.rc` and `recovery.img:init.rc`;
- each changed rc contains exactly two reviewed restart hooks;
- presentation-guard bytes, kernels, second stages, device trees and MTK
  wrappers are unchanged;
- five-target, no-format, no-whole-user-erase, no-protected-write and
  no-automatic-retry contracts remain intact;
- publication remains blocked.

The decisive physical gate is another clean Stock 3.2 data reset followed by
the V5 five-target write. The very first V5 cold boot must show SPYCE first,
have no upper artifacts, and reach a responsive Rockbox root within the Beta
V2 timing gate. Passing an ordinary subsequent boot alone is insufficient.

## Cross-platform release qualification contract

The final user-path gate must exercise both Windows and macOS before
publication. Beta V2.5 must never be named `rom_y2.zip`: that name enters the
legacy generic/full-format route and is not a Class A update.

The two platform inputs are byte-identical copies of one deterministic Class A
archive:

- `Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip`;
- `Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip`.

Candidate SHA-256:

`7d2877c6e23ba4afd3a43156ba876c2d8f23811b5656596ef17cf27f79938cfe`

Candidate size: `361546978` bytes.

Both assets contain exactly scatter, LK, boot, recovery, logo, sparse system,
the production-schema manifest and its payload checksum inventory. All six
firmware payloads are byte-exact to V5. The decoded Android image is
`859832320` bytes with SHA-256
`bab415841cf4e9b1be91b62c098db84794fd0bbd44510ad5a45cf01011dc0bb1`.
The archive rebuild is deterministic and publication remains blocked in its
manifest.

The T470 received an isolated clone of the previously qualified V28 Community
Updater stage over pinned local-only SSH. It was rebound to only Stock 3.2.0
and the exact V2.5 Windows candidate. On Windows Python 3.12, all patched
sources compiled, all 25 orchestration/readback tests passed, and a fresh
offline semantic audit generated and re-audited exactly five Download Only
targets and five readback ranges (`8, 9, 10, 13, 16`) with no format, erase or
automatic retry. No device was accessed.

Required order:

1. Start from a verified, responsive Stock 3.2.0 baseline.
2. Use the isolated Windows Community Updater GUI and exact Windows Class A
   asset. Require the MBR identity probe, five writes and five readbacks.
3. Pass the first-clean-data boot gate and concise Beta V2 regression, then
   verify the Stock route still reports 3.2.0.
4. Restore Stock 3.2.0 again through a separately audited safe full-Stock GUI
   path; do not assume the generic legacy `rom_y2.zip` path is safe.
5. Use the exact byte-identical macOS Class A asset through the guarded Mac
   updater route, then repeat readback, boot, regression and Stock-route gates.
6. Stop before publication for final evidence and asset audit.

## Rejected manufacturer-updater attempt — 2026-09-10

The frozen macOS Class A candidate was mistakenly supplied directly to
`/Applications/InnioasisUpdater.app`, the manufacturer full-ROM installer.
This was the wrong pairing. The archive itself retained the correct exact
five-target Class A inventory and SHA-256 above, but the installer ignored its
update-only contract and entered its generic legacy full-ROM policy.

The preserved log records that the installer:

- parsed and wrote only `UBOOT`, `BOOTIMG`, `RECOVERY`, `LOGO` and `ANDROID`;
- classified the operation as `safe_full_flash=on`;
- cleaned `PROTECT_F`, `PROTECT_S`, `SECCFG` and `EXPDB`, despite those ranges
  being omitted and forbidden by the Class A contract;
- completed the five image writes, then failed because its generic final
  verifier demanded writable MBR/EBR payloads that a Class A archive must not
  contain; and
- never completed the mandatory five-target full-readback gate.

The first boot therefore failed qualification: the static logo was too long,
Rockbox root arrived at 33 seconds, and upper-screen artifacts appeared. This
does not change the candidate payload identity, but it rejects the
manufacturer updater as its macOS transport. Do not retry that pairing and do
not rename the candidate to `rom_y2.zip`.

Local evidence:

`build-intermediates/beta-v2.5-mac-updater-physical-20260910/flash_gk5z9l6s.log`

Log SHA-256:

`02a192af90107f2f098217d51536973c17d4aaa2ac1d25d9fac02e10dae69c26`

The corrected macOS route is now hash-bound to the exact frozen candidate and
inherits the proven V5 focused writer. Its offline plan permits no auxiliary
reset, whole-USER erase, omitted-partition erase, preloader/table write,
format, or retry. It performs read-only MBR/EBR identity probes before writing
and complete readback of all five written targets afterward. Eight offline
integrity and execution-boundary gates pass; physical qualification remains
blocked until Stock 3.2 is restored cleanly again.

## Beta V2.5 updater release-gate acknowledgement — 2026-09-10

- Mandatory gate read: `BETA_RELEASE_UPDATER_PACKAGE_SAFETY_GATE.md`.
- Gate SHA-256 at review: `70ae0ba0f62e603d4324d9df2a271b2baf9b4263e2c2411436c361bcf742963b`.
- Reviewer: Codex release agent, Australia/Sydney.
- Intended installation class: **Class A — state-preserving Rockbox update**.
- Required starting baseline: exact official Stock 3.2.0.
- Release platforms: macOS Community Updater and Windows Community Updater.
- Frozen firmware identity: SHA-256
  `7d2877c6e23ba4afd3a43156ba876c2d8f23811b5656596ef17cf27f79938cfe`.
- Required updater behavior: exact five targets only; no whole-device/USER
  format, no omitted-partition cleanup, no preloader or partition-table write,
  no automatic retry, and complete post-write readback verification of all five
  targets.
- Publication remains blocked until the exact platform-specific Community
  Updater paths and exact frozen archive pass their physical gates.

## V5/V6 pristine-first-boot failures and V7 correction — 2026-09-11

V5 and V6 each passed the guarded Mac five-target write and complete readback
but failed the first boot performed directly over restored, never-booted Stock
3.2 userdata. V5 repeatedly restarted the presentation guard and remained
behind the animation. V6 removed those restart hooks and kept one presentation
guard in the `core` class. Its animation released around the 45-second hard
bound, but Rockbox never appeared and the resulting surface was black.

The changed V6 symptom isolates the second reset victim: the actual
`y2v36route.sh` dispatcher remained a disabled, oneshot `late_start` service.
Stock 3.2 pristine Package Manager reconciliation resets that class before the
dispatcher can resolve and launch Rockbox. V6's surviving guard can therefore
release presentation, but it cannot replace the terminated launch path.

V7 keeps the already-correct V6 presentation guard and changes only the class
of the three explicitly started route-dispatch service definitions from
`late_start` to `core`. Disabled/oneshot behavior, the singular `post-fs-data`
starts, dispatcher and guard scripts, system image, Rockbox runtime, LK, logo,
kernels, device trees and MTK wrappers remain unchanged. V5 and V6 are
rejected and publication remains blocked pending another restored-Stock first
boot test of V7.
