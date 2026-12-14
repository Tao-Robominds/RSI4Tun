# Post-promote improved subsets

Same-family tip transfer beats over self-refine (historical apply).
Means after promote: gpt **0.805**, gemini **0.805** (vs self-only 0.797 / 0.802).

Both **proxy** and **mIoU** are recorded before (self-refine tip) and after (promoted tip).
Before proxy = parent of the promoted tip in the refinement parent chain.

## GPT (11 / 27)

| subset | arm before → after | proxy before | proxy after | Δ proxy | mIoU before | mIoU after | Δ mIoU |
|---|---|---:|---:|---:|---:|---:|---:|
| 1-3 | `deep_proud_two_rung_step` → `outer_edge_2p86_proxy_replay` | 0.9438 | 0.9227 | -0.0211 | 0.815 | 0.868 | +0.053 |
| 2-1 | `outer_edge_2p825_bisect` → `deep_fill_proud13` | 0.9172 | 0.9028 | -0.0144 | 0.849 | 0.854 | +0.005 |
| 3-10 | `template_scale_1p0145` → `angle_6p27` | 0.8787 | 0.8278 | -0.0509 | 0.871 | 0.890 | +0.019 |
| 3-3 | `crop_taper_850_after_proud20` → `angle_6p27_exact_transfer` | 1.0000 | 0.9680 | -0.0320 | 0.827 | 0.847 | +0.020 |
| 3-4 | `crop_taper_850_on_proud30` → `mask_r_low_2p88` | 0.6484 | 0.6513 | +0.0029 | 0.647 | 0.649 | +0.002 |
| 3-5 | `ts1p125_proud32` → `r_low_288` | 0.6882 | 0.6804 | -0.0079 | 0.615 | 0.629 | +0.014 |
| 3-6 | `k_height_750_continuation` → `angle_6p27_transfer` | 0.7950 | 0.7176 | -0.0774 | 0.827 | 0.870 | +0.043 |
| 3-7 | `ab_height_3386p8` → `angle_6p27` | 1.0000 | 0.9467 | -0.0533 | 0.853 | 0.888 | +0.035 |
| 3-8 | `proud30_ts1p118_joint` → `grad019` | 0.7567 | 0.7555 | -0.0012 | 0.717 | 0.718 | +0.001 |
| 3-9 | `crop_taper_855_microstep` → `angle_6p27` | 0.9257 | 0.8871 | -0.0385 | 0.837 | 0.854 | +0.017 |
| 4-3 | `baseline` → `oblique_gap_65` | 0.7444 | 0.7443 | -0.0000 | 0.574 | 0.575 | +0.001 |

Mean Δ proxy on improved: **-0.0267**; mean Δ mIoU: **+0.0191**

## GEMINI (16 / 27)

| subset | arm before → after | proxy before | proxy after | Δ proxy | mIoU before | mIoU after | Δ mIoU |
|---|---|---:|---:|---:|---:|---:|---:|
| 1-3 | `mask_r_high_2p89` → `detecting_gap_35_theta_split_12p4` | 0.9476 | 0.9247 | -0.0229 | 0.852 | 0.868 | +0.016 |
| 1-4 | `tighten_oblique_gap_detecting` → `detecting_max_line_gap_oblique_35` | 0.8916 | 0.8870 | -0.0046 | 0.773 | 0.776 | +0.003 |
| 2-1 | `baseline` → `fill_deep_dark_m1520_proud13_transfer` | 0.8871 | 0.9028 | +0.0157 | 0.849 | 0.853 | +0.004 |
| 2-3 | `baseline` → `detecting_max_line_gap_oblique_35` | 0.8922 | 0.8964 | +0.0042 | 0.832 | 0.833 | +0.001 |
| 2-5 | `proud_residual_18mm_on_dark1540` → `hough_gap_bridge_fill_subset_2_5` | 0.9281 | 0.9126 | -0.0155 | 0.906 | 0.907 | +0.001 |
| 3-10 | `baseline` → `ga_angle_6.27_on_3_10` | 0.8237 | 0.8278 | +0.0041 | 0.888 | 0.890 | +0.002 |
| 3-3 | `baseline` → `ga_angle_6.27_on_3-3` | 0.9627 | 0.9680 | +0.0053 | 0.845 | 0.847 | +0.002 |
| 3-4 | `crop_taper_850_on_parent` → `ga_mask_r_low_2.88` | 0.6484 | 0.6513 | +0.0029 | 0.647 | 0.649 | +0.002 |
| 3-5 | `proud_r010_32mm_on_ts1p13_k860_taper800` → `ga_mask_r_low_2.88_on_3_5` | 0.6882 | 0.6804 | -0.0079 | 0.615 | 0.629 | +0.014 |
| 3-6 | `baseline` → `ga_angle_6.27_on_3_6` | 0.7156 | 0.7176 | +0.0020 | 0.868 | 0.870 | +0.002 |
| 3-7 | `baseline` → `ga_mask_r_low_2.88_on_3-7` | 0.9420 | 0.9423 | +0.0004 | 0.887 | 0.891 | +0.004 |
| 3-8 | `k_height_830_on_parent` → `refine_grad_threshold_3_8` | 0.7618 | 0.7555 | -0.0063 | 0.703 | 0.718 | +0.015 |
| 4-1 | `baseline` → `detect_oblique_75_k_height_1200` | 0.8163 | 0.7909 | -0.0254 | 0.661 | 0.668 | +0.007 |
| 4-3 | `baseline` → `oblique_gap_65_k_height_1200` | 0.7444 | 0.7404 | -0.0040 | 0.574 | 0.575 | +0.001 |
| 4-4 | `baseline` → `refine_k_height_oblique_proud_4_4` | 0.7357 | 0.7682 | +0.0325 | 0.819 | 0.830 | +0.011 |
| 5-3 | `baseline` → `complex_max_line_gap_oblique_65` | 0.8147 | 0.8318 | +0.0171 | 0.804 | 0.820 | +0.016 |

Mean Δ proxy on improved: **-0.0002**; mean Δ mIoU: **+0.0063**

