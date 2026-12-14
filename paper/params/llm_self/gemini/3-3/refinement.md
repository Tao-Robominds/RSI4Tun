# Refinement 3-3

Family: continuous
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.962681 | yes |
| `proposal_failed_1` | `baseline` | 0.962681 | no |
| `proposal_failed_2` | `baseline` | 0.962681 | no |
| `proposal_failed_3` | `baseline` | 0.962681 | no |
| `proposal_failed_4` | `baseline` | 0.962681 | no |
| `proposal_failed_5` | `baseline` | 0.962681 | no |
| `ga_angle_6.27_on_3-3` | `baseline` | 0.967962 | yes |

## Best

- arm: `ga_angle_6.27_on_3-3`
- proxy: 0.967962
- baseline proxy: 0.962681
- mIoU (stage 6 post-stop): 0.847000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.845 -> 0.847).
