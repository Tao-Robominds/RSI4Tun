# Refinement 2-2

Family: staggered
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Source: laptop refinement rebuild restored into this folder.
Stop: restored tip (no local episode on this host).

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `fill_deep_dark_m1520_proud13` | `None` | 0.919689 | yes |

## Best

- arm: `fill_deep_dark_m1520_proud13`
- proxy: 0.919689
- baseline proxy: 0.919689
- mIoU (stage 6 post-stop): 0.870000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
