# Refinement 5-5

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.878929 | yes |
| `prompt_extrapolate_12px_fill` | `baseline` | 0.878929 | no |
| `sam_block_template_102_fill` | `baseline` | 0.878929 | no |
| `oblique_hough_30_irregular_k` | `baseline` | 0.878712 | no |
| `vertical_hough_4500_irregular_k` | `baseline` | 0.878929 | no |
| `oblique_gap70_irregular_k` | `baseline` | 0.862539 | no |

## Best

- arm: `baseline`
- proxy: 0.878929
- baseline proxy: 0.878929
- mIoU (stage 6 post-stop): 0.817000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
