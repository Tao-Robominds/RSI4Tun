# Refinement 4-4

Family: complex
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.735721 | yes |
| `proposal_failed_1` | `baseline` | 0.735721 | no |
| `proposal_failed_2` | `baseline` | 0.735721 | no |
| `proposal_failed_3` | `baseline` | 0.735721 | no |
| `proposal_failed_4` | `baseline` | 0.735721 | no |
| `proposal_failed_5` | `baseline` | 0.735721 | no |
| `refine_k_height_oblique_proud_4_4` | `baseline` | 0.768212 | yes |

## Best

- arm: `refine_k_height_oblique_proud_4_4`
- proxy: 0.768212
- baseline proxy: 0.735721
- mIoU (stage 6 post-stop): 0.830000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.819 -> 0.830).
