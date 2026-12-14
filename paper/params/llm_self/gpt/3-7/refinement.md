# Refinement 3-7

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 27.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.941968 | yes |
| `proud_r010_8mm_on_parent` | `baseline` | 0.948544 | yes |
| `proud_r010_10mm` | `proud_r010_8mm_on_parent` | 0.954285 | yes |
| `proud_r010_12mm` | `proud_r010_10mm` | 0.958573 | yes |
| `proud_r010_14mm` | `proud_r010_12mm` | 0.961884 | yes |
| `proud_r010_16mm` | `proud_r010_14mm` | 0.964442 | yes |
| `proud_r010_18mm` | `proud_r010_16mm` | 0.966579 | yes |
| `proud_r010_20mm` | `proud_r010_18mm` | 0.968152 | yes |
| `proud_r010_22mm` | `proud_r010_20mm` | 0.969145 | no |
| `crop_taper_850_after_proud20` | `proud_r010_20mm` | 0.973298 | yes |
| `k_height_850_on_taper850` | `crop_taper_850_after_proud20` | 0.972847 | no |
| `k_height_870_on_taper850` | `crop_taper_850_after_proud20` | 0.968183 | no |
| `proud_r010_21mm_on_taper850` | `crop_taper_850_after_proud20` | 0.973869 | no |
| `proud_r010_24mm_on_taper850` | `crop_taper_850_after_proud20` | 0.975291 | yes |
| `proud_r010_28mm_on_taper850` | `proud_r010_24mm_on_taper850` | 0.976164 | no |
| `template_scale_1p025` | `proud_r010_24mm_on_taper850` | 0.959801 | no |
| `proud_r010_32mm_on_taper850` | `proud_r010_24mm_on_taper850` | 0.976443 | yes |
| `proud_r010_40mm_on_taper850` | `proud_r010_32mm_on_taper850` | 0.976540 | no |
| `block_scale_1p002` | `proud_r010_32mm_on_taper850` | 0.976443 | no |
| `ab_height_3356p8` | `proud_r010_32mm_on_taper850` | 0.984960 | yes |
| `ab_height_3366p8` | `ab_height_3356p8` | 0.988399 | yes |
| `ab_height_3376p8` | `ab_height_3366p8` | 0.990958 | yes |
| `ab_height_3386p8` | `ab_height_3376p8` | 1.000000 | yes |
| `ab_height_3396p8` | `ab_height_3386p8` | 1.000000 | no |
| `segment_width_1210` | `ab_height_3386p8` | 1.000000 | no |
| `ab_height_3391p8_microstep` | `ab_height_3386p8` | 1.000000 | no |
| `ab_height_3406p8_probe` | `ab_height_3386p8` | 1.000000 | no |
| `proud_r010_36mm_after_ab3386` | `ab_height_3386p8` | 1.000000 | no |
| `angle_6p27` | `ab_height_3386p8` | 0.946688 | yes |

## Best

- arm: `angle_6p27`
- proxy: 0.946688
- baseline proxy: 0.941968
- mIoU (stage 6 post-stop): 0.888000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.853 -> 0.888).
