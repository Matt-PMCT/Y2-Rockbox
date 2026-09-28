# Beta V2.5 final release wrapper

Date: 2026-09-28 (Australia/Sydney)

Status: **PRIVATE RELEASE CANDIDATE — exact-wrapper final verification required**

## Scope

This is a deterministic metadata-only rewrap of the exact Beta V2.5 RC6
firmware payload that passed clean Stock 3.2 installation and full runtime
qualification on macOS and Windows. It is a Class A state-preserving update.

## Files

- macOS manual-selection filename:
  `Y2-Rockbox-Beta-v0.2.5-UPDATE-ONLY.zip`
- Windows manual-selection filename:
  `Y2-Rockbox-Beta-v0.2.5-Windows-UPDATE-ONLY.zip`
- Size: `361551680` bytes
- SHA-256:
  `de15535d9eb82fdcfa1215bae5c59ae01142a33b3a8a8e615668b851ae5fc7f2`
- The two files are byte-identical.

These are flat ZIP archives with exactly eight ordered root members:

1. `MT6582_Android_scatter.txt`
2. `lk.bin`
3. `boot.img`
4. `recovery.img`
5. `logo.bin`
6. `system.img`
7. `UPDATE-MANIFEST.json`
8. `SHA256SUMS.txt`

The archive must not be renamed to `rom_y2.zip`. That name is currently routed
through the generic public full-ROM installer rather than the guarded Class A
five-target path.

## Equivalence proof

The physically passed RC6 qualification archive is 361,551,368 bytes with
SHA-256
`8fe4d258ad70994f89113a873356402712b0c8ef258f4c1f6c6d372e510bfc54`.

Every flashable member in the final wrapper is byte-identical to that archive:

| Member | SHA-256 |
|---|---|
| `MT6582_Android_scatter.txt` | `dc2f0769ed4697fe16846fab092a2d7fd91f6ea117957c9ec4b8ef5eca83e658` |
| `lk.bin` | `bd001af26174188ab34bb908b5b99e2bc128aa71299905c27353c67bb84d9664` |
| `boot.img` | `c223594c18619d78ff9b4ce89851444ad86399e6fe5e3bbc793c47dc23dab70c` |
| `recovery.img` | `f209a491400aa33fc928c45c0644a3cee55c25386bc3f027dff9c27e97d500b4` |
| `logo.bin` | `b1d37ff6c4b4868fe62fb97e662fba768699d0c27219e2199ee816bf643a1a2d` |
| `system.img` | `6dd013b90be3f3ee2c8b5d109f37dbd513c2b68e1ce0fbc72c827c4551bd4098` |

Only the embedded release manifest and checksum sidecar differ. The scatter
enables exactly UBOOT, BOOTIMG, RECOVERY, LOGO and ANDROID. It does not permit
Format All, whole-user erase, omitted-partition cleaning, preloader, partition
table, security, cache or userdata writes.

Two independent builds are byte-identical. The release validator passes 23/23,
covering inventory, paths, modes, CRC, image formats, scatter targets,
known-bad denial, checksums, platform alias identity and RC6 payload equality.

## Guarded updater pin

Both guarded updater routes now require the exact final wrapper identity above.
The macOS route also pins this offline-validated arm64 helper:

- release asset: `Y2MacClassAHelper-v0.2.5-macOS-arm64-final`
- size: `19378432` bytes
- SHA-256:
  `3aee749ed7c2b923ede74163011f04843423a4df62dc18571ae49e1f2f4cece5`

The helper passed both `--validate-only` and `--import-check` against the final
wrapper without device access. The combined updater regression suite passes
46/46. The locally installed helper has the same pinned identity; the previous
helper was archived before replacement.

## Remaining gate

Manually select the exact wrapper and complete the final exact-hash installation
confirmation. If its bytes change for any reason, this result is void and the
gate restarts. Publish only the exact hash above after that pass.
