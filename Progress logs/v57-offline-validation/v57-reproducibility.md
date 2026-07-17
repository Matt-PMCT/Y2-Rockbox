# Y2 V57 Reproducibility and Audit

Date: 2026-07-17 (Australia/Sydney)

Artifact:

```text
12_build_outputs/y2-v57-focus-proof-guard.zip
size=363889339
sha256=BFCB33BB733A618278F8CC9CC16FEEB72EADE9A74E608E2EE7DBEAB6C694593A
```

Three consecutive complete builds produced the same ZIP size and SHA-256. The final
independent comparison between consecutive builds additionally verified:

```text
first_member_count=15
second_member_count=15
member_names_match=true
member_hash_mismatches=0
first_bad_crc_member=none
second_bad_crc_member=none
```

The final package passed 35/35 dedicated structural and behavioral-contract checks.
The exact three embedded recovery scripts were extracted, hash-compared to their
generated sources, and parsed directly by WSL `sh -n`.

The first validator run reported 34/35 because its WSL stdin transport corrupted how
all three scripts were presented to `sh -n`. That validation method was rejected. The
validator was corrected to write the exact embedded bytes and parse those extracted
files directly; all three then returned zero with empty stderr. This was a validator
transport fault, not an accepted firmware failure.

The generic offline validator also reports:

```text
valid_y2_package_shape=true
official_reference_complete=true
sp_flash_config_ok=true
missing_required_files=none
```

The inherited Rockbox `lk.bin`, `boot.img`, `recovery.img`, and `system.img` differences
from official stock remain intentional and documented. Against exact V56, only
`recovery.img` changes. Inside recovery, only these entries change:

```text
sbin/y2v36route.sh
sbin/y2v40routeguard.sh
sbin/y2v54earlydiag.sh
```

Final recovery:

```text
size=5793792
sha256=3229F3B9F1BE822DFE0FB578C054288C382AFA0382688B6B3338D4EA58296DE2
kernel_sha256=B026B2859E9BF977ECA0B5F8506F67024143FBADB18E9C28C23F5E7B6A51118D
```

Embedded script hashes:

```text
sbin/y2v36route.sh
E2481B8C9CADC5058C2912493D9F0D03BB052D05FA4ABD7CF2FE9AA2197E1463

sbin/y2v40routeguard.sh
584D4306645B0E0313D6660EAF234F9CF0973387A0F42B163F8FA2A70CF7BCD1

sbin/y2v54earlydiag.sh
685F510BEDFDD7D57B098473E5742F78A7CCA35CBA0D6BE50E451D547F3FFCE2
```
