# Refinement 4-2

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.798246 | yes |
| `relax_oblique_k_seams` | `baseline` | 0.798230 | no |
| `horizontal_ring_remerge_20px` | `baseline` | 0.798246 | no |
| `sam_min6_forward_blocks` | `baseline` | 0.798246 | no |
| `lower_binary_threshold_118` | `baseline` | 0.798246 | no |
| `prompt_extrapolate_12px` | `baseline` | 0.798246 | no |

## Best

- arm: `baseline`
- proxy: 0.798246
- baseline proxy: 0.798246
- mIoU (stage 6 post-stop): 0.821000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
