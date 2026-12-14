# Refinement 3-5

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 29.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.534511 | yes |
| `proud8_k880` | `baseline` | 0.547295 | yes |
| `proud_residual_10mm` | `proud8_k880` | 0.552617 | yes |
| `proud_residual_12mm` | `proud_residual_10mm` | 0.556403 | yes |
| `proud_residual_14mm` | `proud_residual_12mm` | 0.558988 | yes |
| `proud_residual_16mm` | `proud_residual_14mm` | 0.560776 | yes |
| `proud_residual_18mm` | `proud_residual_16mm` | 0.561990 | yes |
| `proud_residual_20mm` | `proud_residual_18mm` | 0.563009 | yes |
| `proud_r010_24mm` | `proud_residual_20mm` | 0.564258 | yes |
| `proud_r010_32mm` | `proud_r010_24mm` | 0.565328 | yes |
| `ts1p03_on_proud32` | `proud_r010_32mm` | 0.566819 | yes |
| `taper850_proud34` | `ts1p03_on_proud32` | 0.568001 | yes |
| `ts1p04_on_taper850_proud34` | `taper850_proud34` | 0.572015 | yes |
| `ts1p05_on_taper850_proud34` | `ts1p04_on_taper850_proud34` | 0.583552 | yes |
| `ts1p06_on_taper850_proud34` | `ts1p05_on_taper850_proud34` | 0.604407 | yes |
| `ts1p07_on_taper850_proud34` | `ts1p06_on_taper850_proud34` | 0.628497 | yes |
| `ts1p08_on_taper850_proud34` | `ts1p07_on_taper850_proud34` | 0.643208 | yes |
| `ts1p09_on_ts1p08` | `ts1p08_on_taper850_proud34` | 0.661476 | yes |
| `ts1p10_continue` | `ts1p09_on_ts1p08` | 0.665282 | yes |
| `ts1p11_continue` | `ts1p10_continue` | 0.668425 | yes |
| `k860_on_ts1p11` | `ts1p11_continue` | 0.674048 | yes |
| `taper800_on_k860_ts1p11` | `k860_on_ts1p11` | 0.678818 | yes |
| `ts1p12_on_k860_taper800` | `taper800_on_k860_ts1p11` | 0.683787 | yes |
| `ts1p13_on_k860_taper800` | `ts1p12_on_k860_taper800` | 0.685438 | yes |
| `ts1p125_proud32` | `ts1p13_on_k860_taper800` | 0.688246 | yes |
| `angle_6p00_on_parent` | `ts1p125_proud32` | 0.687915 | no |
| `angle_6p24_on_parent` | `ts1p125_proud32` | 0.680670 | no |
| `extra_ring_segments_2` | `ts1p125_proud32` | 0.688246 | no |
| `taper790_on_local_best` | `ts1p125_proud32` | 0.687915 | no |
| `ab_height_3352_fill_probe` | `ts1p125_proud32` | 0.667657 | no |
| `r_low_288` | `ts1p125_proud32` | 0.680371 | yes |

## Best

- arm: `r_low_288`
- proxy: 0.680371
- baseline proxy: 0.534511
- mIoU (stage 6 post-stop): 0.629000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.615 -> 0.629).
