# Refinement 2-5

Family: staggered
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 22.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.908822 | yes |
| `hough_gap_bridge_replay` | `baseline` | 0.893263 | no |
| `fill_retain_dark1400_proud7` | `baseline` | 0.912185 | yes |
| `radial_fill_269_280` | `fill_retain_dark1400_proud7` | 0.914589 | yes |
| `dark_m1420_fill_step` | `radial_fill_269_280` | 0.915198 | no |
| `dark1440_proud8_fill_step` | `radial_fill_269_280` | 0.917209 | yes |
| `proud_residual_9mm_fill_step` | `dark1440_proud8_fill_step` | 0.918774 | yes |
| `dark1460_proud10_fill_step` | `proud_residual_9mm_fill_step` | 0.920414 | yes |
| `dark1480_proud11_fill_step` | `dark1460_proud10_fill_step` | 0.921898 | yes |
| `dark1500_proud12_fill_step` | `dark1480_proud11_fill_step` | 0.923181 | yes |
| `dark1520_proud13_fill_step` | `dark1500_proud12_fill_step` | 0.924351 | yes |
| `dark1540_proud14_fill_step` | `dark1520_proud13_fill_step` | 0.925406 | yes |
| `dark1560_proud15_fill_step` | `dark1540_proud14_fill_step` | 0.926310 | no |
| `dark1580_proud16_skip_rung` | `dark1540_proud14_fill_step` | 0.927042 | yes |
| `dark1600_proud17_fill_step` | `dark1580_proud16_skip_rung` | 0.927680 | no |
| `dark1640_proud19_skip_plateau` | `dark1580_proud16_skip_rung` | 0.928701 | yes |
| `dark1680_proud21_skip_rung` | `dark1640_proud19_skip_plateau` | 0.929458 | no |
| `proud22_at_dark1640` | `dark1640_proud19_skip_plateau` | 0.929745 | yes |
| `proud24_dark1640_fill` | `proud22_at_dark1640` | 0.930234 | no |
| `smooth5_on_dark1640_proud22` | `proud22_at_dark1640` | 0.927705 | no |
| `angle_7p52_phase_refine` | `proud22_at_dark1640` | 0.929745 | no |
| `dark1660_proud23_ridge` | `proud22_at_dark1640` | 0.930020 | no |
| `proud26_fill_saturation_probe` | `proud22_at_dark1640` | 0.930571 | no |

## Best

- arm: `proud22_at_dark1640`
- proxy: 0.929745
- baseline proxy: 0.908822
- mIoU (stage 6 post-stop): 0.904000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
