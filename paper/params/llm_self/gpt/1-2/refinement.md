# Refinement 1-2

Family: staggered
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 29.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.885111 | yes |
| `dark_cut_m1400_fill_probe` | `baseline` | 0.888968 | yes |
| `dark_cut_m1420_fill_step` | `dark_cut_m1400_fill_probe` | 0.891559 | yes |
| `dark_cut_m1440_fill_step` | `dark_cut_m1420_fill_step` | 0.893680 | yes |
| `dark_cut_m1460_fill_step` | `dark_cut_m1440_fill_step` | 0.895564 | yes |
| `dark_cut_m1480_fill_step` | `dark_cut_m1460_fill_step` | 0.897544 | yes |
| `dark_cut_m1500_fill_step` | `dark_cut_m1480_fill_step` | 0.899547 | yes |
| `dark_cut_m1520_fill_step` | `dark_cut_m1500_fill_step` | 0.901150 | yes |
| `dark_cut_m1540_fill_step` | `dark_cut_m1520_fill_step` | 0.902306 | yes |
| `dark_cut_m1560_fill_step` | `dark_cut_m1540_fill_step` | 0.902938 | no |
| `proud_residual_8mm_fill_step` | `dark_cut_m1540_fill_step` | 0.906201 | yes |
| `proud_residual_10mm_fill_step` | `proud_residual_8mm_fill_step` | 0.909033 | yes |
| `proud_residual_12mm_fill_step` | `proud_residual_10mm_fill_step` | 0.911220 | yes |
| `proud_residual_14mm` | `proud_residual_12mm_fill_step` | 0.912928 | yes |
| `proud_residual_16mm_fill_step` | `proud_residual_14mm` | 0.914264 | yes |
| `proud_residual_18mm_fill_step` | `proud_residual_16mm_fill_step` | 0.915278 | yes |
| `proud_residual_22mm_accumulation` | `proud_residual_18mm_fill_step` | 0.916435 | yes |
| `outer_edge_2p82_fill_probe` | `proud_residual_22mm_accumulation` | 0.924825 | yes |
| `outer_edge_2p85_fill_step` | `outer_edge_2p82_fill_probe` | 0.924050 | no |
| `proud_residual_24mm_on_outer282` | `outer_edge_2p82_fill_probe` | 0.925534 | no |
| `proud_residual_26mm_accumulation` | `outer_edge_2p82_fill_probe` | 0.926091 | yes |
| `outer_edge_2p83_on_proud26` | `proud_residual_26mm_accumulation` | 0.927496 | yes |
| `outer_edge_2p84_bisect` | `outer_edge_2p83_on_proud26` | 0.924464 | no |
| `proud_residual_30mm_accumulation` | `outer_edge_2p83_on_proud26` | 0.928297 | no |
| `proud_residual_32mm_accumulation` | `outer_edge_2p83_on_proud26` | 0.928589 | yes |
| `proud_residual_36mm_accumulation` | `proud_residual_32mm_accumulation` | 0.929022 | no |
| `k_height_1120_geometry_probe` | `proud_residual_32mm_accumulation` | 0.925502 | no |
| `stage3_upsample_12mm_fill` | `proud_residual_32mm_accumulation` | 0.790225 | no |
| `proud_residual_40mm_accumulation` | `proud_residual_32mm_accumulation` | 0.929303 | no |
| `proud_residual_48mm_accumulation` | `proud_residual_32mm_accumulation` | 0.929579 | no |

## Best

- arm: `proud_residual_32mm_accumulation`
- proxy: 0.928589
- baseline proxy: 0.885111
- mIoU (stage 6 post-stop): 0.855000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
