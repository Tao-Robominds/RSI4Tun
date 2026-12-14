# Refinement 2-1

Family: staggered
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.887091 | yes |
| `proposal_failed_1` | `baseline` | 0.887091 | no |
| `proposal_failed_2` | `baseline` | 0.887091 | no |
| `proposal_failed_3` | `baseline` | 0.887091 | no |
| `proposal_failed_4` | `baseline` | 0.887091 | no |
| `proposal_failed_5` | `baseline` | 0.887091 | no |
| `fill_deep_dark_m1520_proud13_transfer` | `baseline` | 0.902815 | yes |

## Best

- arm: `fill_deep_dark_m1520_proud13_transfer`
- proxy: 0.902815
- baseline proxy: 0.887091
- mIoU (stage 6 post-stop): 0.853000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.849 -> 0.853).
