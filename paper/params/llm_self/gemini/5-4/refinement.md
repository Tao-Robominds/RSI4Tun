# Refinement 5-4

Family: complex
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.875072 | yes |
| `prefer_designed_spacing_only` | `baseline` | 0.875072 | no |
| `sam_template_mask_and_wrap` | `baseline` | 0.875072 | no |
| `sam_multimask_irregular_k` | `baseline` | 0.875072 | no |
| `detect_irregular_k_ignore` | `baseline` | 0.875072 | no |
| `detect_irregular_k_tolerance` | `baseline` | 0.875072 | no |

## Best

- arm: `baseline`
- proxy: 0.875072
- baseline proxy: 0.875072
- mIoU (stage 6 post-stop): 0.794000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
