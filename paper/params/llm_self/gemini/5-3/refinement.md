# Refinement 5-3

Family: complex
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.814663 | yes |
| `proposal_failed_1` | `baseline` | 0.814663 | no |
| `proposal_failed_2` | `baseline` | 0.814663 | no |
| `proposal_failed_3` | `baseline` | 0.814663 | no |
| `proposal_failed_4` | `baseline` | 0.814663 | no |
| `proposal_failed_5` | `baseline` | 0.814663 | no |
| `complex_max_line_gap_oblique_65` | `baseline` | 0.831778 | yes |

## Best

- arm: `complex_max_line_gap_oblique_65`
- proxy: 0.831778
- baseline proxy: 0.814663
- mIoU (stage 6 post-stop): 0.820000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.804 -> 0.820).
