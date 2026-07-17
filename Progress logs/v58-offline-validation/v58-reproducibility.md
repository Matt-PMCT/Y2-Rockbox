# Y2 V58 Reproducibility

Date: 2026-07-17

## Result

Three consecutive complete builds of
`12_build_outputs/y2-v58-inline-focus-takeover.zip` produced identical output:

| Build | ZIP bytes | ZIP SHA-256 | recovery.img SHA-256 | stderr |
|---|---:|---|---|---:|
| 1 | 363,890,009 | `E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662` | `266D633AF87034330C30B115C88639439BD8B7F5DB5E090B94351266299AE51D` | 0 |
| 2 | 363,890,009 | `E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662` | `266D633AF87034330C30B115C88639439BD8B7F5DB5E090B94351266299AE51D` | 0 |
| 3 | 363,890,009 | `E9EAB2FDD8945E7D5CCF4A9C63DCB51976291EB95E3CBEEC03C72A5EA67BC662` | `266D633AF87034330C30B115C88639439BD8B7F5DB5E090B94351266299AE51D` | 0 |

The final ZIP sidecar contains the same hash. Python `ZipFile.testzip()` returned no
bad member after the final rebuild.

## Final ZIP members

The final ZIP contains exactly 15 unique members:

| Member | Bytes | SHA-256 |
|---|---:|---|
| `EBR1` | 512 | `0ECA0F26847FFD17426FFD7C9E976A7E28017CF6BC454D6478C68D3B2C52A64E` |
| `EBR2` | 512 | `699E1E33054E944E7B1776A539CD41551F4A066ABC51535CCFC3D50B44C4FFC7` |
| `MBR` | 512 | `4BE9C92BE18BA4169D4B050E18811C6650EAB27A487F1C67F4A49EFA01CD32A1` |
| `MT6582_Android_scatter.txt` | 7,666 | `E5FE03E9F3219CC9B5EAD27892F2DDB722ACC16ADCE3306D27FEB87893CD977E` |
| `boot.img` | 5,799,936 | `0ACF5C819084B1C1996473D5507AFE8D5A2EF5EC4FA39B67AD633C4CD071E65F` |
| `cache.img` | 6,316,180 | `4AAF54D75EB29FD157C8D796BB8434FEF94F8117B9D5C2736BC81AB4A1A6A76A` |
| `lk.bin` | 242,440 | `C17FCD4F010F856CE6D0CA11F0D6E886DBAC1A996659C22E51F7B295E0C55E45` |
| `logo.bin` | 102,593 | `028D12AFEFEF0A9B3B24879BBC95A6DFB179E55955625474D9528FD5263B105D` |
| `preloader_eastaeon82_wet_kk.bin` | 120,384 | `4621B206B4211BF6F4BC14B7A52564A54EC87B0386FED0E3F6679F3F34CAA1E7` |
| `recovery.img` | 5,795,840 | `266D633AF87034330C30B115C88639439BD8B7F5DB5E090B94351266299AE51D` |
| `secro.img` | 135,168 | `ACAF48DE55477D23437A81E27241EC4CFB59186369919FDD942EAE41BC262FB6` |
| `system.img` | 519,022,972 | `479D3F98E06B431579BDF16B1F975EAF234075715964700749420F8EE862E34E` |
| `userdata.img` | 15,290,768 | `552E325ECF2FAFFEB9351022147BBFDA3B7CEBE25DF491B2D732E85C5C68F27C` |
| `y2-v58-inline-focus-takeover.json` | 6,993 | `EB187EEE36F061742D8CD7820C39FB784E9D26F197C6698A8E72D3EF62FAF20F` |
| `y2-v58-inline-focus-takeover.md` | 375 | `0BC41FCA2B166535FBBBDF58564D000AF27E105EB7DF42016B04F63DC098EB67` |

Identical complete-ZIP hashes prove every member, member order, metadata, compressed
stream, and packaged report is identical across the three builds.

## Exact embedded scripts

The validator extracted the final recovery CPIO entries and verified them against the
deterministic generated payloads:

| CPIO entry | Bytes | SHA-256 |
|---|---:|---|
| `sbin/y2v36route.sh` | 25,308 | `A3CFB848352B6B2123FB23B1DAC4E3578D91562F7E5EEE7A31D33C6EF66EC713` |
| `sbin/y2v40routeguard.sh` | 6,928 | `725D1D27565CF004F508DE13C83AC449F21B76CEA40926CDB990036F1FE234C0` |
| `sbin/y2v54earlydiag.sh` | 6,614 | `F444E1D6508251EF5E0575C5D4F0872355EF138B6F0DB264F761FB9797F66866` |

All three exact extracted scripts pass `sh -n` under Ubuntu WSL.

## Final validation

- Dedicated structural/safety validation: 38/38 PASS.
- Generic complete Y2 package shape: PASS.
- Official comparison reference complete: PASS.
- Expected Y2 SP Flash configuration: PASS.
- Missing required firmware members: none.
- Firmware delta against exact V57: `recovery.img` only.
- Recovery CPIO delta: exactly the three scripts above.
- Recovery kernel, static boot-image fields, MediaTek `RECOVERY` label, init files,
  environment, USB guard, and all unrelated CPIO entries: exact V57.
- All images fit their scatter partitions.
- Inherited sparse system image structure: valid, no fill chunks.
