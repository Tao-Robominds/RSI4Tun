# Refinement 1-3

Family: staggered
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 36.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.883793 | yes |
| `dark_m1400_fill` | `baseline` | 0.897718 | yes |
| `widen_radial_band_267_282` | `dark_m1400_fill` | 0.895236 | no |
| `dark_cut_m1420_fill_step` | `dark_m1400_fill` | 0.905167 | yes |
| `dark_cut_m1440_fill_step` | `dark_cut_m1420_fill_step` | 0.909793 | yes |
| `dark_cut_m1460_fill_step` | `dark_cut_m1440_fill_step` | 0.912476 | yes |
| `dark_cut_m1480_fill_step` | `dark_cut_m1460_fill_step` | 0.914356 | yes |
| `dark_cut_m1520_fill_step` | `dark_cut_m1480_fill_step` | 0.916972 | yes |
| `dark_cut_m1560_fill_step` | `dark_cut_m1520_fill_step` | 0.918556 | yes |
| `dark_cut_m1600_fill_step` | `dark_cut_m1560_fill_step` | 0.919814 | yes |
| `dark_cut_m1700_saturation_probe` | `dark_cut_m1600_fill_step` | 0.921908 | yes |
| `dark_m1800_saturation_step` | `dark_cut_m1700_saturation_probe` | 0.922114 | no |
| `proud_residual_8mm_after_dark1700` | `dark_cut_m1700_saturation_probe` | 0.926112 | yes |
| `proud_residual_10mm_after_dark1700` | `proud_residual_8mm_after_dark1700` | 0.928910 | yes |
| `proud_residual_12mm` | `proud_residual_10mm_after_dark1700` | 0.931121 | yes |
| `proud_residual_14mm` | `proud_residual_12mm` | 0.932978 | yes |
| `proud_residual_16mm_after_dark1700` | `proud_residual_14mm` | 0.934710 | yes |
| `proud_residual_18mm` | `proud_residual_16mm_after_dark1700` | 0.936314 | yes |
| `proud_residual_20mm` | `proud_residual_18mm` | 0.937452 | yes |
| `proud_residual_22mm` | `proud_residual_20mm` | 0.938099 | no |
| `smooth5_after_proud20` | `proud_residual_20mm` | 0.937691 | no |
| `proud22_smooth5_joint_gain` | `proud_residual_20mm` | 0.938354 | no |
| `angle752_proud22_phase_interaction` | `proud_residual_20mm` | 0.938099 | no |
| `outer_edge_280_after_proud20` | `proud_residual_20mm` | 0.940022 | yes |
| `outer_edge_281_after_proud20` | `outer_edge_280_after_proud20` | 0.939366 | no |
| `outer280_proud22_interaction` | `outer_edge_280_after_proud20` | 0.940985 | no |
| `dark1750_proud22_outer280` | `outer_edge_280_after_proud20` | 0.941195 | yes |
| `dark1800_proud24_joint` | `dark1750_proud22_outer280` | 0.941963 | no |
| `dark1850_proud26_joint_step` | `dark1750_proud22_outer280` | 0.942535 | yes |
| `dark1900_proud28_joint_step` | `dark1850_proud26_joint_step` | 0.943035 | no |
| `inner_edge_269_on_deep_proud_pack` | `dark1850_proud26_joint_step` | 0.942503 | no |
| `deep_proud_two_rung_step` | `dark1850_proud26_joint_step` | 0.943751 | yes |
| `deep_proud_2100_36mm` | `deep_proud_two_rung_step` | 0.944231 | no |
| `proud_radius_015_residual34_fill` | `deep_proud_two_rung_step` | 0.943959 | no |
| `proud_residual_34mm_isolated` | `deep_proud_two_rung_step` | 0.944021 | no |
| `inner_edge_271_precision_probe` | `deep_proud_two_rung_step` | 0.941098 | no |
| `aligned_k_height_1120` | `deep_proud_two_rung_step` | 0.938616 | no |
| `outer_edge_2p86_proxy_replay` | `deep_proud_two_rung_step` | 0.922660 | yes |

## Best

- arm: `outer_edge_2p86_proxy_replay`
- proxy: 0.922660
- baseline proxy: 0.883793
- mIoU (stage 6 post-stop): 0.868000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.815 -> 0.868).
