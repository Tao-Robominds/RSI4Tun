# Refinement 3-10

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 29.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.823684 | yes |
| `proud_residual_8mm` | `baseline` | 0.831700 | yes |
| `proud_r010_10mm` | `proud_residual_8mm` | 0.837819 | yes |
| `proud_r010_12mm` | `proud_r010_10mm` | 0.842987 | yes |
| `proud_r010_14mm` | `proud_r010_12mm` | 0.846620 | yes |
| `proud_r010_16mm` | `proud_r010_14mm` | 0.849048 | yes |
| `proud_r010_18mm` | `proud_r010_16mm` | 0.850587 | yes |
| `proud_r010_20mm` | `proud_r010_18mm` | 0.851659 | yes |
| `proud_r010_24mm_on_parent` | `proud_r010_20mm` | 0.853368 | yes |
| `proud_r010_30mm` | `proud_r010_24mm_on_parent` | 0.854341 | no |
| `crop_taper_850_after_proud24` | `proud_r010_24mm_on_parent` | 0.857897 | yes |
| `k_height_850_on_taper850` | `crop_taper_850_after_proud24` | 0.861941 | yes |
| `k_height_840_on_parent` | `k_height_850_on_taper850` | 0.863372 | yes |
| `k_height_830_on_parent` | `k_height_840_on_parent` | 0.864022 | no |
| `template_scale_1p03_on_k840` | `k_height_840_on_parent` | 0.845395 | no |
| `ab_height_3360_on_k840` | `k_height_840_on_parent` | 0.861607 | no |
| `k830_proud30_joint` | `k_height_840_on_parent` | 0.865022 | yes |
| `proud32_on_k830` | `k830_proud30_joint` | 0.865138 | no |
| `k825_on_proud30` | `k830_proud30_joint` | 0.864788 | no |
| `k825_proud33_joint` | `k830_proud30_joint` | 0.864953 | no |
| `k835_on_proud30` | `k830_proud30_joint` | 0.864840 | no |
| `template_scale_1p015_on_k830_proud30` | `k830_proud30_joint` | 0.875958 | yes |
| `template_scale_1p02_on_k830_proud30` | `template_scale_1p015_on_k830_proud30` | 0.865022 | no |
| `template_scale_1p016` | `template_scale_1p015_on_k830_proud30` | 0.873107 | no |
| `template_scale_1p0145` | `template_scale_1p015_on_k830_proud30` | 0.878708 | yes |
| `template_scale_1p014` | `template_scale_1p0145` | 0.878471 | no |
| `template_scale_1p0143` | `template_scale_1p0145` | 0.878664 | no |
| `segment_width_1205_on_tuned_parent` | `template_scale_1p0145` | 0.878708 | no |
| `ab_height_3350_microstep` | `template_scale_1p0145` | 0.860406 | no |
| `proud31_on_ts10145` | `template_scale_1p0145` | 0.878762 | no |
| `angle_6p27` | `template_scale_1p0145` | 0.827793 | yes |

## Best

- arm: `angle_6p27`
- proxy: 0.827793
- baseline proxy: 0.823684
- mIoU (stage 6 post-stop): 0.890000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.871 -> 0.890).
