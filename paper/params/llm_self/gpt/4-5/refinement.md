# Refinement 4-5

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.746078 | yes |
| `recover_weak_vertical_seams` | `baseline` | 0.746091 | no |
| `recover_irregular_k_oblique_seams` | `baseline` | 0.746042 | no |
| `lower_binary_threshold_115` | `baseline` | 0.746078 | no |
| `prompt_extrapolate_20px` | `baseline` | 0.746078 | no |
| `vertical_seam_kernel_3x5` | `baseline` | 0.746206 | no |

## Best

- arm: `baseline`
- proxy: 0.746078
- baseline proxy: 0.746078
- mIoU (stage 6 post-stop): 0.858000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
