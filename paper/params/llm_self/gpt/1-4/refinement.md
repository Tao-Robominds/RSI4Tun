# Refinement 1-4

Family: staggered
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.887642 | yes |
| `bridge_hough_edges_30_55` | `baseline` | 0.880658 | no |
| `angle_7p52_edge_realign` | `baseline` | 0.887642 | no |
| `uniform_k_phase_snap` | `baseline` | 0.887642 | no |
| `tight_oblique_gap_35` | `baseline` | 0.886977 | no |
| `prefer_designed_k_phase` | `baseline` | 0.887642 | no |

## Best

- arm: `baseline`
- proxy: 0.887642
- baseline proxy: 0.887642
- mIoU (stage 6 post-stop): 0.776000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
