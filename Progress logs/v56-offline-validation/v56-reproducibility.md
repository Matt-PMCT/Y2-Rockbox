# Y2 V56 Reproducibility

Date: 2026-07-17 (Australia/Sydney)

## Result

PASS

The complete V56 package was built twice from the exact V55 ZIP and the same three
source scripts.

```text
first ZIP SHA-256:
4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7

second ZIP SHA-256:
4A2AFE83305C48666061B57DF2FF739BFEC705293C56360CB99E0C040D4089B7

ZIP hash match: true
first member count: 15
second member count: 15
member-name sets equal: true
member SHA-256 mismatches: none
```

The reproduced second archive was retained as:

`12_build_outputs/y2-v56-bootclasspath-bounded-route.zip`

Size: 363,888,898 bytes.

The reproduced archive then passed the dedicated 30/30 structural and safety checks.
