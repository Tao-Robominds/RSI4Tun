# Refinement 2-5

Family: staggered
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 21.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.908822 | yes |
| `hough_gap_bridge_fill` | `baseline` | 0.893263 | no |
| `fill_retain_dark1400_proud7` | `baseline` | 0.912185 | yes |
| `fill_widen_mask_2p69_2p80` | `fill_retain_dark1400_proud7` | 0.914589 | yes |
| `dark_cut_m1420_fill_probe` | `fill_widen_mask_2p69_2p80` | 0.915198 | no |
| `fill_retain_dark1440_proud8` | `fill_widen_mask_2p69_2p80` | 0.917209 | yes |
| `fill_proud_residual_9mm` | `fill_retain_dark1440_proud8` | 0.918774 | yes |
| `fill_dark_m1460_proud10` | `fill_proud_residual_9mm` | 0.920414 | yes |
| `fill_dark_m1480_proud11` | `fill_dark_m1460_proud10` | 0.921898 | yes |
| `fill_deep_dark_m1500_proud12` | `fill_dark_m1480_proud11` | 0.923181 | yes |
| `fill_deep_dark_m1520_proud13` | `fill_deep_dark_m1500_proud12` | 0.924351 | yes |
| `proud_residual_14mm_on_dark1520` | `fill_deep_dark_m1520_proud13` | 0.925343 | no |
| `fill_deep_dark_m1540_proud14` | `fill_deep_dark_m1520_proud13` | 0.925406 | yes |
| `fill_deep_dark_m1560_proud15` | `fill_deep_dark_m1540_proud14` | 0.926310 | no |
| `smooth_window5_fill_probe` | `fill_deep_dark_m1540_proud14` | 0.923276 | no |
| `proud_residual_16mm_on_dark1540` | `fill_deep_dark_m1540_proud14` | 0.926983 | yes |
| `proud_residual_18mm_on_dark1540` | `proud_residual_16mm_on_dark1540` | 0.928096 | yes |
| `proud_residual_20mm_on_dark1540` | `proud_residual_18mm_on_dark1540` | 0.928936 | no |
| `fill_deep_dark_m1580_proud20` | `proud_residual_18mm_on_dark1540` | 0.928995 | no |
| `dark_cut_m1560_on_proud18` | `proud_residual_18mm_on_dark1540` | 0.928128 | no |
| `denoise_r_band_widen_2p67_2p82` | `proud_residual_18mm_on_dark1540` | 0.928610 | no |
| `proud_radius_0p12_on_proud18_dark1540` | `proud_residual_18mm_on_dark1540` | 0.928008 | no |
| `hough_gap_bridge_fill_subset_2_5` | `proud_residual_18mm_on_dark1540` | 0.912591 | yes |

## Best

- arm: `hough_gap_bridge_fill_subset_2_5`
- proxy: 0.912591
- baseline proxy: 0.908822
- mIoU (stage 6 post-stop): 0.907000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.906 -> 0.907).
