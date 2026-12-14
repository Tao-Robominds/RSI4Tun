# Refinement 4-3

Family: complex
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.744369 | yes |
| `sam_wrap_theta` | `baseline` | 0.744369 | no |
| `sam_template_mask_prompt` | `baseline` | 0.744369 | no |
| `align_ring_spacing_1800` | `baseline` | 0.744369 | no |
| `ignore_k_row_pattern` | `baseline` | 0.744369 | no |
| `irregular_k_tolerance` | `baseline` | 0.744369 | no |
| `oblique_gap_65_k_height_1200` | `baseline` | 0.740353 | yes |

## Best

- arm: `oblique_gap_65_k_height_1200`
- proxy: 0.740353
- baseline proxy: 0.744369
- mIoU (stage 6 post-stop): 0.575000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.574 -> 0.575).
