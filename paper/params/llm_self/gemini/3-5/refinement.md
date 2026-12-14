# Refinement 3-5

Family: continuous
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 29.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.534511 | yes |
| `proud_r010_8mm_k880` | `baseline` | 0.547295 | yes |
| `proud_r010_10mm_on_k880` | `proud_r010_8mm_k880` | 0.552617 | yes |
| `proud_r010_12mm_on_k880` | `proud_r010_10mm_on_k880` | 0.556403 | yes |
| `proud_r010_14mm_on_k880` | `proud_r010_12mm_on_k880` | 0.558988 | yes |
| `proud_r010_16mm_on_k880` | `proud_r010_14mm_on_k880` | 0.560776 | yes |
| `proud_r010_18mm_on_k880` | `proud_r010_16mm_on_k880` | 0.561990 | yes |
| `proud_r010_20mm_on_k880` | `proud_r010_18mm_on_k880` | 0.563009 | yes |
| `proud_r010_24mm_on_k880` | `proud_r010_20mm_on_k880` | 0.564258 | yes |
| `proud_r010_32mm_on_k880` | `proud_r010_24mm_on_k880` | 0.565328 | yes |
| `template_scale_1p03_on_proud32` | `proud_r010_32mm_on_k880` | 0.566819 | yes |
| `proud_r010_30mm_on_ts1p03_k_snap` | `template_scale_1p03_on_proud32` | 0.568001 | yes |
| `template_scale_1p04_on_proud34` | `proud_r010_30mm_on_ts1p03_k_snap` | 0.572015 | yes |
| `template_scale_1p05_on_ts1p04` | `template_scale_1p04_on_proud34` | 0.583552 | yes |
| `template_scale_1p06_on_ts1p05` | `template_scale_1p05_on_ts1p04` | 0.604407 | yes |
| `template_scale_1p07_on_ts1p06` | `template_scale_1p06_on_ts1p05` | 0.628497 | yes |
| `template_scale_1p08_on_ts1p07` | `template_scale_1p07_on_ts1p06` | 0.643208 | yes |
| `template_scale_1p09_on_ts1p08` | `template_scale_1p08_on_ts1p07` | 0.661476 | yes |
| `crop_taper_900_on_ts1p09` | `template_scale_1p09_on_ts1p08` | 0.665282 | yes |
| `template_scale_1p11_on_ts1p10` | `crop_taper_900_on_ts1p09` | 0.668425 | yes |
| `k_height_860_on_ts1p11` | `template_scale_1p11_on_ts1p10` | 0.674048 | yes |
| `crop_taper_800_on_k860` | `k_height_860_on_ts1p11` | 0.678818 | yes |
| `template_scale_1p12_on_ts1p11` | `crop_taper_800_on_k860` | 0.683787 | yes |
| `template_scale_1p13_on_ts1p12` | `template_scale_1p12_on_ts1p11` | 0.685438 | yes |
| `proud_r010_32mm_on_ts1p13_k860_taper800` | `template_scale_1p13_on_ts1p12` | 0.688246 | yes |
| `crop_taper_780_on_parent` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.687915 | no |
| `crop_taper_790_on_parent` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.687915 | no |
| `crop_taper_810_on_parent` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.680670 | no |
| `proud_r010_33mm_on_parent` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.688299 | no |
| `proud_r010_31mm_on_parent` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.688186 | no |
| `ga_mask_r_low_2.88_on_3_5` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.680371 | yes |

## Best

- arm: `ga_mask_r_low_2.88_on_3_5`
- proxy: 0.680371
- baseline proxy: 0.534511
- mIoU (stage 6 post-stop): 0.629000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.615 -> 0.629).
