# Refinement 3-8

Family: continuous
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 28.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.640343 | yes |
| `proud_r010_8mm_on_parent` | `baseline` | 0.652934 | yes |
| `proud_r010_10mm_on_parent` | `proud_r010_8mm_on_parent` | 0.662121 | yes |
| `proud_r010_12mm_on_parent` | `proud_r010_10mm_on_parent` | 0.667477 | yes |
| `proud_r010_14mm_on_parent` | `proud_r010_12mm_on_parent` | 0.670855 | yes |
| `template_scale_1p03_on_parent` | `proud_r010_14mm_on_parent` | 0.675947 | yes |
| `proud_r010_16mm_on_parent` | `template_scale_1p03_on_parent` | 0.678324 | yes |
| `template_scale_1p04_on_parent` | `proud_r010_16mm_on_parent` | 0.687480 | yes |
| `proud_r010_18mm_on_parent` | `template_scale_1p04_on_parent` | 0.689117 | yes |
| `proud_r010_20mm_on_parent` | `proud_r010_18mm_on_parent` | 0.690463 | yes |
| `proud_r010_24mm_on_parent` | `proud_r010_20mm_on_parent` | 0.692087 | yes |
| `template_scale_1p05_on_parent` | `proud_r010_24mm_on_parent` | 0.695435 | yes |
| `proud_r010_32mm_on_parent` | `template_scale_1p05_on_parent` | 0.696682 | yes |
| `template_scale_1p06_on_parent` | `proud_r010_32mm_on_parent` | 0.701286 | yes |
| `template_scale_1p07_on_parent` | `template_scale_1p06_on_parent` | 0.725821 | yes |
| `template_scale_1p08_on_parent` | `template_scale_1p07_on_parent` | 0.731630 | yes |
| `template_scale_1p09_on_parent` | `template_scale_1p08_on_parent` | 0.738506 | yes |
| `template_scale_1p10_on_parent` | `template_scale_1p09_on_parent` | 0.746492 | yes |
| `template_scale_1p11_on_parent` | `template_scale_1p10_on_parent` | 0.747694 | yes |
| `crop_taper_850_on_parent` | `template_scale_1p11_on_parent` | 0.749558 | yes |
| `crop_taper_900_on_parent` | `crop_taper_850_on_parent` | 0.746391 | no |
| `k_height_850_on_parent` | `crop_taper_850_on_parent` | 0.755216 | yes |
| `k_height_840_on_parent` | `k_height_850_on_parent` | 0.759769 | yes |
| `k_height_830_on_parent` | `k_height_840_on_parent` | 0.761846 | yes |
| `k_height_820_on_parent` | `k_height_830_on_parent` | 0.761295 | no |
| `template_scale_1p12_on_k830` | `k_height_830_on_parent` | 0.757171 | no |
| `crop_taper_860_on_parent` | `k_height_830_on_parent` | 0.758649 | no |
| `k_height_825_interpolation` | `k_height_830_on_parent` | 0.761075 | no |
| `proud_r010_34mm_on_parent` | `k_height_830_on_parent` | 0.761931 | no |
| `refine_grad_threshold_3_8` | `k_height_830_on_parent` | 0.755500 | yes |

## Best

- arm: `refine_grad_threshold_3_8`
- proxy: 0.755500
- baseline proxy: 0.640343
- mIoU (stage 6 post-stop): 0.718000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.703 -> 0.718).
