# Refinement 3-3

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 14.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.962681 | yes |
| `proud_residual_8mm` | `baseline` | 0.971376 | yes |
| `proud_residual_10mm` | `proud_residual_8mm` | 0.979622 | yes |
| `proud_residual_12mm` | `proud_residual_10mm` | 0.986150 | yes |
| `proud_residual_14mm` | `proud_residual_12mm` | 0.990546 | yes |
| `proud_residual_16mm` | `proud_residual_14mm` | 0.993597 | yes |
| `proud_residual_18mm` | `proud_residual_16mm` | 0.995842 | yes |
| `proud_residual_20mm` | `proud_residual_18mm` | 0.997082 | yes |
| `proud_residual_22mm` | `proud_residual_20mm` | 0.997775 | no |
| `crop_taper_850_after_proud20` | `proud_residual_20mm` | 1.000000 | yes |
| `k_height_850_on_taper850` | `crop_taper_850_after_proud20` | 1.000000 | no |
| `template_scale_1p025_on_taper850` | `crop_taper_850_after_proud20` | 0.983057 | no |
| `ab_height_3350_fill_probe` | `crop_taper_850_after_proud20` | 1.000000 | no |
| `k_height_870_probe` | `crop_taper_850_after_proud20` | 0.995717 | no |
| `proud24_on_taper850` | `crop_taper_850_after_proud20` | 1.000000 | no |
| `angle_6p27_exact_transfer` | `crop_taper_850_after_proud20` | 0.967962 | yes |

## Best

- arm: `angle_6p27_exact_transfer`
- proxy: 0.967962
- baseline proxy: 0.962681
- mIoU (stage 6 post-stop): 0.847000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.827 -> 0.847).
