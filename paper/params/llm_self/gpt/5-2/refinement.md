# Refinement 5-2

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.851063 | yes |
| `oblique_k_recall_32_70` | `baseline` | 0.851063 | no |
| `horizontal_ring_recall_32_20` | `baseline` | 0.851063 | no |
| `detect_dilate2_seam_recall` | `baseline` | 0.851129 | no |
| `detect_binary120_weak_seams` | `baseline` | 0.851063 | no |
| `sam_block_scale_102_fill` | `baseline` | 0.851063 | no |

## Best

- arm: `baseline`
- proxy: 0.851063
- baseline proxy: 0.851063
- mIoU (stage 6 post-stop): 0.819000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
