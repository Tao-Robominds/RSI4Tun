# Refinement 5-3

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 6.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.814663 | yes |
| `detect_dilate2_fill` | `baseline` | 0.831656 | yes |
| `detect_dilate3_fill_step` | `detect_dilate2_fill` | 0.831490 | no |
| `detect_binary120_fill_probe` | `detect_dilate2_fill` | 0.831656 | no |
| `oblique_hough32_irregular_k` | `detect_dilate2_fill` | 0.831616 | no |
| `oblique_fragment_rejoin_k` | `detect_dilate2_fill` | 0.831631 | no |
| `prompt_extrapolate_10px_fill` | `detect_dilate2_fill` | 0.831656 | no |

## Best

- arm: `detect_dilate2_fill`
- proxy: 0.831656
- baseline proxy: 0.814663
- mIoU (stage 6 post-stop): 0.820000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
