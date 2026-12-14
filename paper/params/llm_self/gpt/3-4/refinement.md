# Refinement 3-4

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 17.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.607800 | yes |
| `proud_r010_8mm` | `baseline` | 0.618530 | yes |
| `proud_r010_10mm` | `proud_r010_8mm` | 0.625907 | yes |
| `proud_r010_12mm` | `proud_r010_10mm` | 0.630882 | yes |
| `proud_r010_14mm` | `proud_r010_12mm` | 0.634397 | yes |
| `proud_r010_16mm` | `proud_r010_14mm` | 0.636492 | yes |
| `proud_r010_18mm` | `proud_r010_16mm` | 0.637970 | yes |
| `proud_r010_20mm` | `proud_r010_18mm` | 0.639187 | yes |
| `proud_r010_24mm` | `proud_r010_20mm` | 0.640908 | yes |
| `proud_r010_30mm` | `proud_r010_24mm` | 0.641963 | yes |
| `proud_r010_32mm_only` | `proud_r010_30mm` | 0.642057 | no |
| `template_scale_1p015` | `proud_r010_30mm` | 0.634391 | no |
| `crop_taper_850_on_proud30` | `proud_r010_30mm` | 0.648369 | yes |
| `crop_taper_900_on_proud30` | `crop_taper_850_on_proud30` | 0.637921 | no |
| `crop_taper_840_refine` | `crop_taper_850_on_proud30` | 0.648369 | no |
| `crop_taper_860_refine` | `crop_taper_850_on_proud30` | 0.638305 | no |
| `extra_ring_segments_2` | `crop_taper_850_on_proud30` | 0.648369 | no |
| `crop_taper_855_refine` | `crop_taper_850_on_proud30` | 0.638305 | no |
| `mask_r_low_2p88` | `crop_taper_850_on_proud30` | 0.651281 | yes |

## Best

- arm: `mask_r_low_2p88`
- proxy: 0.651281
- baseline proxy: 0.607800
- mIoU (stage 6 post-stop): 0.649000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.647 -> 0.649).
