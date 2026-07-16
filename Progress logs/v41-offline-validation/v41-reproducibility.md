# Y2 V41 Reproducibility

Result: `PASS`

The deterministic V41 packaging script was run twice against the same verified V41
system image and V40 firmware baseline. Both complete ZIPs produced:

```text
SHA-256 83D5DB334C569290DA2FF2EEEE13149E6094402352976A1E2FFDC2011B3790E2
```

The second build therefore matched the first byte-for-byte.
