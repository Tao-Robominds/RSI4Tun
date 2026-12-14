# Refinement 3-4

Family: continuous
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 16.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.607800 | yes |
| `proud_residual_8mm_r010` | `baseline` | 0.618530 | yes |
| `proud_residual_10mm_r010` | `proud_residual_8mm_r010` | 0.625907 | yes |
| `proud_residual_12mm_r010` | `proud_residual_10mm_r010` | 0.630882 | yes |
| `proud_residual_14mm_r010` | `proud_residual_12mm_r010` | 0.634397 | yes |
| `proud_residual_16mm_r010` | `proud_residual_14mm_r010` | 0.636492 | yes |
| `proud_residual_18mm_r010` | `proud_residual_16mm_r010` | 0.637970 | yes |
| `proud_residual_20mm_r010` | `proud_residual_18mm_r010` | 0.639187 | yes |
| `proud_residual_24mm_r010` | `proud_residual_20mm_r010` | 0.640908 | yes |
| `proud_residual_30mm_r010` | `proud_residual_24mm_r010` | 0.641963 | yes |
| `proud_residual_34mm_r010` | `proud_residual_30mm_r010` | 0.642134 | no |
| `crop_taper_850_on_parent` | `proud_residual_30mm_r010` | 0.648369 | yes |
| `template_scale_1p03_on_taper850` | `crop_taper_850_on_parent` | 0.639767 | no |
| `crop_taper_900_on_parent` | `crop_taper_850_on_parent` | 0.637921 | no |
| `proud_residual_32mm_on_taper850` | `crop_taper_850_on_parent` | 0.648468 | no |
| `crop_taper_870_on_parent` | `crop_taper_850_on_parent` | 0.638305 | no |
| `crop_taper_830_on_parent` | `crop_taper_850_on_parent` | 0.648632 | no |
| `ga_mask_r_low_2.88` | `crop_taper_850_on_parent` | 0.651281 | yes |

## Best

- arm: `ga_mask_r_low_2.88`
- proxy: 0.651281
- baseline proxy: 0.607800
- mIoU (stage 6 post-stop): 0.649000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.647 -> 0.649).
