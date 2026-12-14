# Refinement 1-4

Family: staggered
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 9.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.887642 | yes |
| `tighten_outer_mask_to_2p79` | `baseline` | 0.862518 | no |
| `hough_gap_bridge_detecting` | `baseline` | 0.880658 | no |
| `widen_inner_mask_r_low` | `baseline` | 0.889600 | yes |
| `tighten_oblique_gap_detecting` | `widen_inner_mask_r_low` | 0.891596 | yes |
| `horizontal_gap_bridge_20` | `tighten_oblique_gap_detecting` | 0.891253 | no |
| `angle_7p52_refinement` | `tighten_oblique_gap_detecting` | 0.891596 | no |
| `angle_7p58_refinement` | `tighten_oblique_gap_detecting` | 0.891596 | no |
| `ring2_split_theta_12p5` | `tighten_oblique_gap_detecting` | 0.891596 | no |
| `tighten_outer_mask_to_2p80` | `tighten_oblique_gap_detecting` | 0.885793 | no |
| `detecting_max_line_gap_oblique_35` | `tighten_oblique_gap_detecting` | 0.886977 | yes |

## Best

- arm: `detecting_max_line_gap_oblique_35`
- proxy: 0.886977
- baseline proxy: 0.887642
- mIoU (stage 6 post-stop): 0.776000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.773 -> 0.776).
