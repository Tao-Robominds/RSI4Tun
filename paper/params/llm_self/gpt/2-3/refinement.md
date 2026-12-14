# Refinement 2-3

Family: staggered
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 7.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.892239 | yes |
| `fill_retain_dark1400_proud7` | `baseline` | 0.896652 | yes |
| `fill_widen_mask_2p69_2p80` | `fill_retain_dark1400_proud7` | 0.901090 | yes |
| `proposal_failed_3` | `fill_widen_mask_2p69_2p80` | 0.901090 | no |
| `proposal_failed_4` | `fill_widen_mask_2p69_2p80` | 0.901090 | no |
| `proposal_failed_5` | `fill_widen_mask_2p69_2p80` | 0.901090 | no |
| `proposal_failed_6` | `fill_widen_mask_2p69_2p80` | 0.901090 | no |
| `proposal_failed_7` | `fill_widen_mask_2p69_2p80` | 0.901090 | no |

## Best

- arm: `fill_widen_mask_2p69_2p80`
- proxy: 0.901090
- baseline proxy: 0.892239
- mIoU (stage 6 post-stop): 0.833000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
