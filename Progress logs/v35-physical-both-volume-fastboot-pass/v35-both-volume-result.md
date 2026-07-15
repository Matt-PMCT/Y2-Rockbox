# V35 Both-Volume Physical Result

Date: 2026-07-15

Build: `y2-v35-lk-dualkey-bootdiag`

Input:

```text
Start fully powered off.
Hold Volume Up and Volume Down before pressing Power.
Keep both held through the first screen change.
```

Observed result:

```text
FASTBOOT mode
```

Result: pass.

V35 tests active-low Volume Down before Volume Up, so the both-low state was expected to set `g_boot_mode=99`. This physical result confirms the priority behavior and all four possible states of the two-bit MTK keypad matrix.

The both-key fastboot route is retained in V36 as the physical bootloader escape path.
