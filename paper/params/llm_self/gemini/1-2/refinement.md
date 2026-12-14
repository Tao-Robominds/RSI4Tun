# Refinement 1-2

Family: staggered
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 5.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.885111 | yes |
| `proposal_failed_1` | `baseline` | 0.885111 | no |
| `proposal_failed_2` | `baseline` | 0.885111 | no |
| `proposal_failed_3` | `baseline` | 0.885111 | no |
| `proposal_failed_4` | `baseline` | 0.885111 | no |
| `proposal_failed_5` | `baseline` | 0.885111 | no |

## Best

- arm: `baseline`
- proxy: 0.885111
- baseline proxy: 0.885111
- mIoU (stage 6 post-stop): 0.875000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
