# Refinement 4-1

Family: complex
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.816293 | yes |
| `weak_edge_dilate2_t120` | `baseline` | 0.816225 | no |
| `irregular_ring_fragment_join` | `baseline` | 0.816293 | no |
| `irregular_k_oblique_recall` | `baseline` | 0.816274 | no |
| `prompt_endcap_extrap12` | `baseline` | 0.816293 | no |
| `irregular_vertical_recall_band` | `baseline` | 0.816293 | no |

## Best

- arm: `baseline`
- proxy: 0.816293
- baseline proxy: 0.816293
- mIoU (stage 6 post-stop): 0.661000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
