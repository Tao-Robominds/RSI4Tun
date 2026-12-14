# Refinement 4-1

Family: complex
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.816293 | yes |
| `detect_irregular_k_rows` | `baseline` | 0.816293 | no |
| `detect_irregular_k_rows_with_tolerance` | `baseline` | 0.816293 | no |
| `detect_irregular_k_rows_tight_tolerance` | `baseline` | 0.816293 | no |
| `sam_wrap_theta` | `baseline` | 0.816293 | no |
| `detect_irregular_k_pattern` | `baseline` | 0.816293 | no |
| `detect_oblique_75_k_height_1200` | `baseline` | 0.790867 | yes |

## Best

- arm: `detect_oblique_75_k_height_1200`
- proxy: 0.790867
- baseline proxy: 0.816293
- mIoU (stage 6 post-stop): 0.668000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.661 -> 0.668).
