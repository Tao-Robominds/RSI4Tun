# Refinement 1-3

Family: staggered
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 38.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.883793 | yes |
| `dark_cut_m1400_fill_probe` | `baseline` | 0.897718 | yes |
| `denoise_r_band_widen_2p67_2p82` | `dark_cut_m1400_fill_probe` | 0.895236 | no |
| `dark_cut_m1420_fill_probe` | `dark_cut_m1400_fill_probe` | 0.905167 | yes |
| `dark_cut_m1440_fill_probe` | `dark_cut_m1420_fill_probe` | 0.909793 | yes |
| `dark_cut_m1460_fill_probe` | `dark_cut_m1440_fill_probe` | 0.912476 | yes |
| `dark_cut_m1480_fill_probe` | `dark_cut_m1460_fill_probe` | 0.914356 | yes |
| `dark_cut_m1520_fill_probe` | `dark_cut_m1480_fill_probe` | 0.916972 | yes |
| `dark_cut_m1560_fill_probe` | `dark_cut_m1520_fill_probe` | 0.918556 | yes |
| `dark_cut_m1600_fill_probe` | `dark_cut_m1560_fill_probe` | 0.919814 | yes |
| `dark_cut_m1700_saturation_probe` | `dark_cut_m1600_fill_probe` | 0.921908 | yes |
| `dark_cut_m1800_continue` | `dark_cut_m1700_saturation_probe` | 0.922114 | no |
| `proud_residual_8mm_fill_probe` | `dark_cut_m1700_saturation_probe` | 0.926112 | yes |
| `proud_residual_10mm_fill_probe` | `proud_residual_8mm_fill_probe` | 0.928910 | yes |
| `proud_residual_12mm_fill_probe` | `proud_residual_10mm_fill_probe` | 0.931121 | yes |
| `proud_residual_14mm_fill_probe` | `proud_residual_12mm_fill_probe` | 0.932978 | yes |
| `proud_residual_16mm_fill_probe` | `proud_residual_14mm_fill_probe` | 0.934710 | yes |
| `proud_residual_18mm_fill_probe` | `proud_residual_16mm_fill_probe` | 0.936314 | yes |
| `proud_residual_20mm_fill_probe` | `proud_residual_18mm_fill_probe` | 0.937452 | yes |
| `proud_residual_22mm_fill_probe` | `proud_residual_20mm_fill_probe` | 0.938099 | no |
| `smooth_window5_fill_probe` | `proud_residual_20mm_fill_probe` | 0.937691 | no |
| `angle_7p52_refinement` | `proud_residual_20mm_fill_probe` | 0.937452 | no |
| `mask_r_high_2p82` | `proud_residual_20mm_fill_probe` | 0.941608 | yes |
| `mask_r_high_2p85` | `mask_r_high_2p82` | 0.943241 | yes |
| `mask_r_high_2p88` | `mask_r_high_2p85` | 0.944948 | yes |
| `mask_r_high_2p91` | `mask_r_high_2p88` | 0.945346 | no |
| `proud_residual_22mm_on_widen_mask` | `mask_r_high_2p88` | 0.945833 | no |
| `proud_widen_radius_0p30_residual_22mm` | `mask_r_high_2p88` | 0.945612 | no |
| `mask_r_low_2p69_fill_probe` | `mask_r_high_2p88` | 0.944063 | no |
| `proud_residual_24mm_refinement` | `mask_r_high_2p88` | 0.946514 | yes |
| `proud_residual_27mm_refinement` | `proud_residual_24mm_refinement` | 0.947257 | no |
| `dark_cut_m1800_refinement` | `proud_residual_24mm_refinement` | 0.946724 | no |
| `proud_residual_28mm_refinement` | `proud_residual_24mm_refinement` | 0.947479 | no |
| `mask_r_high_2p89` | `proud_residual_24mm_refinement` | 0.947596 | yes |
| `mask_r_high_2p90` | `mask_r_high_2p89` | 0.946770 | no |
| `proud_residual_25mm_refinement` | `mask_r_high_2p89` | 0.947878 | no |
| `proud_radius_0p15_fill_stabilization` | `mask_r_high_2p89` | 0.947460 | no |
| `proud_residual_26mm_refinement` | `mask_r_high_2p89` | 0.948122 | no |
| `dark_cut_m1750_bisect` | `mask_r_high_2p89` | 0.947806 | no |
| `detecting_gap_35_theta_split_12p4` | `mask_r_high_2p89` | 0.924706 | yes |

## Best

- arm: `detecting_gap_35_theta_split_12p4`
- proxy: 0.924706
- baseline proxy: 0.883793
- mIoU (stage 6 post-stop): 0.868000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.852 -> 0.868).
