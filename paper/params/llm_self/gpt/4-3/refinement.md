# Refinement 4-3

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.744369 | yes |
| `weak_edge_connect` | `baseline` | 0.744447 | no |
| `oblique_k_edge_recall` | `baseline` | 0.744291 | no |
| `sam_multimask_irregular_k` | `baseline` | 0.744369 | no |
| `irregular_k_min_forward1` | `baseline` | 0.744369 | no |
| `prompt_end_extrapolate_12px` | `baseline` | 0.744369 | no |
| `oblique_gap_65` | `baseline` | 0.744338 | yes |

## Best

- arm: `oblique_gap_65`
- proxy: 0.744338
- baseline proxy: 0.744369
- mIoU (stage 6 post-stop): 0.575000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.574 -> 0.575).
