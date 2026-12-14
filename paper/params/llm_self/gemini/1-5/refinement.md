# Refinement 1-5

Family: staggered
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Source: laptop refinement rebuild restored into this folder.
Stop: restored tip (no local episode on this host).

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `proud_residual_22mm_on_dark1700_best` | `None` | 0.939238 | yes |

## Best

- arm: `proud_residual_22mm_on_dark1700_best`
- proxy: 0.939238
- baseline proxy: 0.939238
- mIoU (stage 6 post-stop): 0.903000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
