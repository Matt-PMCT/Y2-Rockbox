# P21 — V2.5 public full-ROM 3.2FM gate

Date: 2026-09-29

Branch: `release/v2.5-public-full-3.2fm`

Publication status: **PASSED — exact archive authorized for publication**

## Why the release wrapper changed

The five-partition V2.5 archive is safe only with the locally qualified guarded
update-only writer. The untouched public Updater CE Y2 route at commit
`310dd54a29952dbfa7b549256bd5f1bd0f74d40b` runs SP Flash Tool Format All +
Download on Windows, while its macOS flow hands `rom_y2.zip` to the Innioasis
Y2 Install Tool. Publishing an incomplete five-image archive under that public
filename would erase partitions for which the package supplies no replacement.

The public package must therefore be a complete full-ROM.

## Inputs

Official Innioasis Y2 Stock 3.2FM baseline:

- `V2.5/baselines/stock-3.2/Y2-STOCK-3.2-FULL.zip`
- SHA-256 `98773bfcce878bb890d1e3be43508098cda10d6fa566216fb76aa72dab958f72`

Physically qualified V2.5 five-image archive:

- archived as `V2.5/archive/guarded-five-partition-qualified-db10/rom_y2.zip`
- SHA-256 `db10f5cd138f6587bf070ed5b467620a730012eb9fdade9ce212442293371b24`

## Composition rule

Retain from official Stock 3.2FM:

- MBR, EBR1, EBR2
- `MT6582_Android_scatter.txt`
- `preloader_eastaeon82_wet_kk.bin`
- `secro.img`, `cache.img`, `userdata.img`

Replace with exact V2.5-qualified bytes:

- `lk.bin`, `boot.img`, `recovery.img`, `logo.bin`, `system.img`

The two scatter files have identical indices, filenames, addresses, sizes, and
regions. Their only differences are seven `is_download` values. The public
full-ROM deliberately uses the official Stock 3.2FM scatter with all packaged
images enabled.

## Candidate

- Filename: `rom_y2.zip`
- Size: 361,644,736 bytes
- SHA-256: `bbdd139a9a52f90570ef04dec4aeb143a361a1d28a90f7be6d37d44c554bee9a`
- Build tool: `00_tools/build_y2_v25_public_full_rom.py`
- Installation class: clean full-ROM; userdata and cache reset

## Offline results

- ZIP CRC and 13-file inventory: PASS.
- Retained Stock 3.2FM image hashes: PASS.
- Replaced V2.5 image hashes: PASS.
- Independent deterministic rebuild hash: PASS.
- Untouched upstream parser/ROM-list generation: PASS.
- Generated write plan contains all 12 expected images: PASS.
- Critical Y2 indices EBR2=14, ANDROID=16, CACHE=17, USRDATA=18: PASS.

## Physical qualification

The exact candidate hash passed both public installation paths on 2026-09-29.

### macOS

- Untouched Updater CE `310dd54` handed `rom_y2.zip` to the public Innioasis
  Y2 Install Tool as designed.
- The complete write and MBR/EBR readbacks passed.
- A subsequent cold boot reached a clean title at 25 seconds and responsive
  Rockbox root at 28 seconds with MacClassic-Dark and no upper artifacts.
- Timeout/wake, USB Storage/safe eject/return, Stock 3.2FM and the complete
  Stock-to-Rockbox route round trip passed.

### Windows

- A clean checkout of Updater CE `310dd54` performed the full Format All +
  Download from a freshly restored Stock 3.2FM baseline.
- SP Flash Tool sent all 529.72 MiB and reported `Download Succeeded`,
  `All command exec done!`, and `Disconnect!`.
- The clean public route required one powered-off USB connection. Updater CE
  2.0.4 failed to recognize the successful transcript and left its graphical
  status on “Loading firmware” before showing an error; this is an upstream
  completion-parser/UX defect, not a firmware write failure.
- Cold boot reached a clean dark title and responsive Rockbox root at 28
  seconds with MacClassic-Dark and no upper artifacts.
- Timeout/wake, USB Storage/safe eject/return, Stock 3.2FM and the complete
  Stock-to-Rockbox route round trip passed.

## Release authorization

Publish only the exact 361,644,736-byte archive at SHA-256
`bbdd139a9a52f90570ef04dec4aeb143a361a1d28a90f7be6d37d44c554bee9a`
under the required name `rom_y2.zip`. Do not rebuild or repack it.
