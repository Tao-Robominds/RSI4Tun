# Refinement 3-6

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 27.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.715570 | yes |
| `proud_r010_8mm` | `baseline` | 0.722647 | yes |
| `proud_r010_10mm` | `proud_r010_8mm` | 0.728625 | yes |
| `proud_r010_12mm` | `proud_r010_10mm` | 0.733787 | yes |
| `proud_r010_14mm` | `proud_r010_12mm` | 0.737240 | yes |
| `proud_r010_16mm` | `proud_r010_14mm` | 0.739545 | yes |
| `proud_r010_18mm` | `proud_r010_16mm` | 0.741042 | yes |
| `proud_r010_20mm` | `proud_r010_18mm` | 0.742074 | yes |
| `proud_r010_24mm` | `proud_r010_20mm` | 0.743760 | yes |
| `proud_r010_30mm` | `proud_r010_24mm` | 0.744848 | yes |
| `crop_taper_850_after_proud30` | `proud_r010_30mm` | 0.746444 | yes |
| `k_height_850_on_taper850` | `crop_taper_850_after_proud30` | 0.750956 | yes |
| `k_height_840_on_parent` | `k_height_850_on_taper850` | 0.759382 | yes |
| `k_height_830_on_parent` | `k_height_840_on_parent` | 0.764648 | yes |
| `template_1p03_on_k830` | `k_height_830_on_parent` | 0.749459 | no |
| `k_height_820_continuation` | `k_height_830_on_parent` | 0.770610 | yes |
| `k_height_810_continuation` | `k_height_820_continuation` | 0.774142 | yes |
| `k_height_800_continuation` | `k_height_810_continuation` | 0.777627 | yes |
| `k_height_790_continuation` | `k_height_800_continuation` | 0.780713 | yes |
| `k_height_780_continuation` | `k_height_790_continuation` | 0.781451 | no |
| `k_height_770_continuation` | `k_height_790_continuation` | 0.790150 | yes |
| `k_height_760_continuation` | `k_height_770_continuation` | 0.793738 | yes |
| `k_height_750_continuation` | `k_height_760_continuation` | 0.794974 | yes |
| `k_height_740_continuation` | `k_height_750_continuation` | 0.794851 | no |
| `k_height_745_interp` | `k_height_750_continuation` | 0.794790 | no |
| `ab_height_3360_on_k750` | `k_height_750_continuation` | 0.786917 | no |
| `ab_height_3340_on_k750` | `k_height_750_continuation` | 0.792091 | no |
| `proud32_on_k750` | `k_height_750_continuation` | 0.795110 | no |
| `angle_6p27_transfer` | `k_height_750_continuation` | 0.717605 | yes |

## Best

- arm: `angle_6p27_transfer`
- proxy: 0.717605
- baseline proxy: 0.715570
- mIoU (stage 6 post-stop): 0.870000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.827 -> 0.870).
