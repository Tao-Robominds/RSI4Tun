# Refinement 4-4

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 7.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.735721 | yes |
| `adaptive_k_pair_prompts` | `baseline` | 0.735721 | no |
| `recover_irregular_k_obliques` | `baseline` | 0.754361 | yes |
| `oblique_hough_27_recall` | `recover_irregular_k_obliques` | 0.754293 | no |
| `oblique_minlen60_irregular_k` | `recover_irregular_k_obliques` | 0.754361 | no |
| `broaden_irregular_k_oblique_angles` | `recover_irregular_k_obliques` | 0.754361 | no |
| `oblique_prompt_extrapolate_10px` | `recover_irregular_k_obliques` | 0.754361 | no |
| `sam_block_template_102_fill` | `recover_irregular_k_obliques` | 0.754361 | no |

## Best

- arm: `recover_irregular_k_obliques`
- proxy: 0.754361
- baseline proxy: 0.735721
- mIoU (stage 6 post-stop): 0.845000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
