# Refinement 3-9

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 23.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.879682 | yes |
| `proud_r010_8mm` | `baseline` | 0.886803 | yes |
| `proud_r010_10mm` | `proud_r010_8mm` | 0.893283 | yes |
| `proud_r010_12mm` | `proud_r010_10mm` | 0.898697 | yes |
| `proud_r010_14mm` | `proud_r010_12mm` | 0.902805 | yes |
| `proud_r010_16mm` | `proud_r010_14mm` | 0.905312 | yes |
| `proud_r010_18mm` | `proud_r010_16mm` | 0.906922 | yes |
| `proud_r010_20mm` | `proud_r010_18mm` | 0.908054 | yes |
| `crop_taper_850_on_r20` | `proud_r010_20mm` | 0.915314 | yes |
| `template_scale_1p025_on_taper850` | `crop_taper_850_on_r20` | 0.901279 | no |
| `k_height_850_on_taper850` | `crop_taper_850_on_r20` | 0.916523 | yes |
| `k_height_840_on_taper850` | `k_height_850_on_taper850` | 0.919159 | yes |
| `k_height_830_on_taper850` | `k_height_840_on_taper850` | 0.920845 | yes |
| `k_height_828_microstep` | `k_height_830_on_taper850` | 0.920845 | no |
| `proud_r010_24mm_on_k830` | `k_height_830_on_taper850` | 0.922529 | yes |
| `proud_r010_30mm_on_k830` | `proud_r010_24mm_on_k830` | 0.923526 | no |
| `proud_r010_32mm_on_k830` | `proud_r010_24mm_on_k830` | 0.923643 | yes |
| `proud_r010_36mm_on_k830` | `proud_r010_32mm_on_k830` | 0.923737 | no |
| `crop_taper_855_microstep` | `proud_r010_32mm_on_k830` | 0.925659 | yes |
| `crop_taper_857p5` | `crop_taper_855_microstep` | 0.925659 | no |
| `crop_taper_860_next_bin` | `crop_taper_855_microstep` | 0.925659 | no |
| `ab_height_3357_selective_fill` | `crop_taper_855_microstep` | 0.924548 | no |
| `proud_r009_on_parent` | `crop_taper_855_microstep` | 0.925654 | no |
| `proud_r011_on_parent` | `crop_taper_855_microstep` | 0.925654 | no |
| `angle_6p27` | `crop_taper_855_microstep` | 0.887138 | yes |

## Best

- arm: `angle_6p27`
- proxy: 0.887138
- baseline proxy: 0.879682
- mIoU (stage 6 post-stop): 0.854000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.837 -> 0.854).
