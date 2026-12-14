# Refinement 2-1

Family: staggered
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 28.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.887091 | yes |
| `fill_retain_dark1400_proud7` | `baseline` | 0.891414 | yes |
| `fill_widen_mask_2p69_2p80` | `fill_retain_dark1400_proud7` | 0.894652 | yes |
| `fill_retain_dark1440_proud8` | `fill_widen_mask_2p69_2p80` | 0.897718 | yes |
| `fill_proud_residual_9mm` | `fill_retain_dark1440_proud8` | 0.899188 | yes |
| `fill_dark_m1460_proud10` | `fill_proud_residual_9mm` | 0.900728 | yes |
| `fill_dark_m1480_proud11` | `fill_dark_m1460_proud10` | 0.902117 | yes |
| `fill_dark1500_proud12` | `fill_dark_m1480_proud11` | 0.903324 | yes |
| `fill_dark1520_proud13` | `fill_dark1500_proud12` | 0.904311 | no |
| `fill_dark1540_proud14_accum` | `fill_dark1500_proud12` | 0.905302 | yes |
| `proud16_isolated` | `fill_dark1540_proud14_accum` | 0.906944 | yes |
| `proud18_fill_step` | `proud16_isolated` | 0.908385 | yes |
| `proud20_fill_step` | `proud18_fill_step` | 0.909582 | yes |
| `proud24_fill_accum` | `proud20_fill_step` | 0.910971 | yes |
| `proud28_fill_accum` | `proud24_fill_accum` | 0.911647 | no |
| `outer_edge_2p82_on_proud24` | `proud24_fill_accum` | 0.913070 | yes |
| `outer_edge_2p85_fill_step` | `outer_edge_2p82_on_proud24` | 0.913299 | no |
| `proud28_on_outer282` | `outer_edge_2p82_on_proud24` | 0.914004 | no |
| `proud30_fill_accum` | `outer_edge_2p82_on_proud24` | 0.914343 | yes |
| `proud34_fill_accum` | `proud30_fill_accum` | 0.914809 | no |
| `outer283_proud32_fill` | `proud30_fill_accum` | 0.915742 | yes |
| `outer284_proud34_ridge` | `outer283_proud32_fill` | 0.911923 | no |
| `outer284_isolated_proud32` | `outer283_proud32_fill` | 0.911653 | no |
| `outer_edge_2p825_bisect` | `outer283_proud32_fill` | 0.917248 | yes |
| `outer_edge_2p8225_fine_probe` | `outer_edge_2p825_bisect` | 0.916119 | no |
| `proud33_on_outer2825` | `outer_edge_2p825_bisect` | 0.917373 | no |
| `dark_m1560_on_outer2825_proud32` | `outer_edge_2p825_bisect` | 0.917292 | no |
| `block_scale_1p01_fill` | `outer_edge_2p825_bisect` | 0.917248 | no |
| `stage3_dense_fill_012` | `outer_edge_2p825_bisect` | 0.794096 | no |
| `deep_fill_proud13` | `outer_edge_2p825_bisect` | 0.902815 | yes |

## Best

- arm: `deep_fill_proud13`
- proxy: 0.902815
- baseline proxy: 0.887091
- mIoU (stage 6 post-stop): 0.854000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.849 -> 0.854).
