> Paper claim baseline is **anchor**, not deploy. See `vs_anchor.md`. Deploy columns below are audit only (development LLM already in the deploy pack).

# Proxy self-refinement (27 subsets)

Opus. No traps. Deployment not updated. Claim baseline: **anchor** (`vs_anchor.md`).

## Formulas

LOFO MAE rank (high → low MAE): 3-SC 0.101, interaction 0.069, **regulation 0.061 (frozen winner)**.

- **3 SC:**

```
y_hat = -0.070636 + 0.949728*sc_fill + 0.157626*sc_edge + 0.000514*sc_dist
```

- **SC+PQ interaction:**

```
y_hat = 0.040050 - 0.775585*pq_ret + 0.472952*sc_fill + 0.017806*sc_edge
      + 0.852193*pq_ret*sc_fill + 0.974720*pq_ret*sc_edge
```

- **SC+PQ regulation (frozen):**

```
y_hat = (0.026847 + 1.078327*sc_fill + 0.031491*sc_edge)
      + pq_ret * (-0.750483 + 0.084213*sc_fill + 0.922933*sc_edge)
```

## Means

Claim deltas vs **anchor** (authoritative paper table: `vs_anchor.md`). Deploy columns are audit only.

| formula | n | mean proxy | mean mIoU | mean anchor | Δ anchor | mean deploy mIoU | Δ deploy |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 SC | 27 | 0.7617 | 0.7842 | 0.7583 | +0.0259 | 0.7969 | -0.0127 |
| SC+PQ regulation | 27 | 0.8457 | 0.8051 | 0.7583 | +0.0469 | 0.7969 | +0.0083 |
| SC+PQ interaction | 27 | 0.7601 | 0.7739 | 0.7583 | +0.0156 | 0.7969 | -0.0230 |

## Per subset

Full 81 rows (3 formulas × 27 subsets). Source: `table.csv`.

| subset | family | deploy mIoU | formula | best arm | best proxy | baseline proxy | mIoU | Δ deploy |
|---|---|---:|---|---|---:|---:|---:|---:|
| 3-7 | continuous | 0.887 | 3 SC | `ab_height_3400` | 0.8357 | 0.8008 | 0.839 | -0.048 |
| 3-7 | continuous | 0.887 | SC+PQ regulation | `proud_r010_26mm` | 0.9707 | 0.9420 | 0.866 | -0.021 |
| 3-7 | continuous | 0.887 | SC+PQ interaction | `proud_r010_24mm_on_crop1000` | 0.8314 | 0.8032 | 0.870 | -0.017 |
| 3-2 | continuous | 0.683 | 3 SC | `k_height_900_from_current_parent` | 0.7963 | 0.7199 | 0.673 | -0.010 |
| 3-2 | continuous | 0.683 | SC+PQ regulation | `proud_r010_26mm_step` | 0.8402 | 0.8044 | 0.662 | -0.021 |
| 3-2 | continuous | 0.683 | SC+PQ interaction | `k_height_880_ts1p08` | 0.7928 | 0.7132 | 0.667 | -0.016 |
| 3-3 | continuous | 0.845 | 3 SC | `crop_taper_1000_on_proud22` | 0.8402 | 0.8082 | 0.827 | -0.018 |
| 3-3 | continuous | 0.845 | SC+PQ regulation | `theta_low_1p45_on_proud20` | 1.0000 | 0.9627 | 0.830 | -0.015 |
| 3-3 | continuous | 0.845 | SC+PQ interaction | `crop_taper_950_on_proud22_tscale1p01` | 0.8478 | 0.8092 | 0.833 | -0.012 |
| 3-4 | continuous | 0.647 | 3 SC | `taper_850_template_1p07_fill` | 0.6561 | 0.6026 | 0.644 | -0.003 |
| 3-4 | continuous | 0.647 | SC+PQ regulation | `proud_r010_8mm_from_r010_6mm` | 0.6185 | 0.6078 | 0.652 | +0.005 |
| 3-4 | continuous | 0.647 | SC+PQ interaction | `proud_r010_20mm_on_proud_18mm` | 0.6325 | 0.5995 | 0.652 | +0.005 |
| 3-5 | continuous | 0.627 | 3 SC | `proud25_template_1p07` | 0.6550 | 0.5776 | 0.648 | +0.021 |
| 3-5 | continuous | 0.627 | SC+PQ regulation | `crop_taper_1100_cont` | 0.6836 | 0.5345 | 0.612 | -0.015 |
| 3-5 | continuous | 0.627 | SC+PQ interaction | `k_height_845_3_5` | 0.6564 | 0.5724 | 0.644 | +0.017 |
| 3-6 | continuous | 0.868 | 3 SC | `proud23_taper900_fill` | 0.7020 | 0.6754 | 0.852 | -0.016 |
| 3-6 | continuous | 0.868 | SC+PQ regulation | `crop_taper_900_fill_push` | 0.7518 | 0.7156 | 0.851 | -0.017 |
| 3-6 | continuous | 0.868 | SC+PQ interaction | `sam_ab_height_3415` | 0.7227 | 0.6776 | 0.809 | -0.059 |
| 3-8 | continuous | 0.751 | 3 SC | `proud20_fill_step` | 0.6842 | 0.6256 | 0.750 | -0.001 |
| 3-8 | continuous | 0.751 | SC+PQ regulation | `tscale_1p07_on_proud28` | 0.7247 | 0.6403 | 0.746 | -0.005 |
| 3-8 | continuous | 0.751 | SC+PQ interaction | `template_scale_1p06_on_ts104_3-8` | 0.6816 | 0.6209 | 0.752 | +0.001 |
| 3-9 | continuous | 0.854 | 3 SC | `taper1000_proud24_hold` | 0.7880 | 0.7605 | 0.843 | -0.011 |
| 3-9 | continuous | 0.854 | SC+PQ regulation | `ab_height_1p02_on_proud24` | 0.9677 | 0.8797 | 0.804 | -0.050 |
| 3-9 | continuous | 0.854 | SC+PQ interaction | `proud_r010_18mm` | 0.7886 | 0.7627 | 0.845 | -0.009 |
| 3-10 | continuous | 0.888 | 3 SC | `smooth27_taper750_fill` | 0.7973 | 0.7302 | 0.847 | -0.041 |
| 3-10 | continuous | 0.888 | SC+PQ regulation | `crop_taper_900_from_proud22` | 0.8604 | 0.8237 | 0.874 | -0.014 |
| 3-10 | continuous | 0.888 | SC+PQ interaction | `proud_r010_18mm` | 0.7586 | 0.7331 | 0.878 | -0.010 |
| 1-2 | staggered | 0.875 | 3 SC | `fill_recover_band_2p67_2p83_interp` | 0.7390 | 0.7372 | 0.875 | +0.000 |
| 1-2 | staggered | 0.875 | SC+PQ regulation | `baseline` | 0.8851 | 0.8851 | 0.875 | +0.000 |
| 1-2 | staggered | 0.875 | SC+PQ interaction | `inner_edge_2p60_fill_on_dark1700` | 0.7806 | 0.7438 | 0.831 | -0.044 |
| 1-3 | staggered | 0.868 | 3 SC | `baseline` | 0.7622 | 0.7622 | 0.868 | +0.000 |
| 1-3 | staggered | 0.868 | SC+PQ regulation | `baseline` | 0.9247 | 0.9247 | 0.868 | +0.000 |
| 1-3 | staggered | 0.868 | SC+PQ interaction | `inner_edge_2p5_on_outer_2p83_best` | 0.7894 | 0.7360 | 0.811 | -0.057 |
| 1-4 | staggered | 0.776 | 3 SC | `baseline` | 0.7634 | 0.7634 | 0.776 | +0.000 |
| 1-4 | staggered | 0.776 | SC+PQ regulation | `baseline` | 0.8876 | 0.8876 | 0.776 | +0.000 |
| 1-4 | staggered | 0.776 | SC+PQ interaction | `baseline` | 0.7338 | 0.7338 | 0.516 | -0.260 |
| 1-5 | staggered | 0.682 | 3 SC | `proud_residual_60mm_fill_step` | 0.7868 | 0.7413 | 0.692 | +0.010 |
| 1-5 | staggered | 0.682 | SC+PQ regulation | `mask_r_inner_266_outer_281_step` | 0.9500 | 0.8856 | 0.896 | +0.214 |
| 1-5 | staggered | 0.682 | SC+PQ interaction | `baseline` | 0.7454 | 0.7454 | 0.682 | +0.000 |
| 2-1 | staggered | 0.849 | 3 SC | `baseline` | 0.7492 | 0.7492 | 0.849 | +0.000 |
| 2-1 | staggered | 0.849 | SC+PQ regulation | `baseline` | 0.8871 | 0.8871 | 0.849 | +0.000 |
| 2-1 | staggered | 0.849 | SC+PQ interaction | `baseline` | 0.7545 | 0.7545 | 0.848 | -0.001 |
| 2-2 | staggered | 0.863 | 3 SC | `stack_mask285_dark1600_proud200_fill_2_2` | 0.7897 | 0.7543 | 0.816 | -0.047 |
| 2-2 | staggered | 0.863 | SC+PQ regulation | `baseline` | 0.9032 | 0.9032 | 0.863 | +0.000 |
| 2-2 | staggered | 0.863 | SC+PQ interaction | `fill_dark1520_proud13_obliquegap35` | 0.7752 | 0.7603 | 0.869 | +0.006 |
| 2-3 | staggered | 0.832 | 3 SC | `proud48_dark_m1500_combo` | 0.7813 | 0.7528 | 0.638 | -0.194 |
| 2-3 | staggered | 0.832 | SC+PQ regulation | `baseline` | 0.8922 | 0.8922 | 0.832 | +0.000 |
| 2-3 | staggered | 0.832 | SC+PQ interaction | `baseline` | 0.7580 | 0.7580 | 0.833 | +0.001 |
| 2-4 | staggered | 0.846 | 3 SC | `baseline` | 0.7542 | 0.7542 | 0.846 | +0.000 |
| 2-4 | staggered | 0.846 | SC+PQ regulation | `baseline` | 0.8820 | 0.8820 | 0.846 | +0.000 |
| 2-4 | staggered | 0.846 | SC+PQ interaction | `baseline` | 0.7573 | 0.7573 | 0.845 | -0.001 |
| 2-5 | staggered | 0.908 | 3 SC | `baseline` | 0.7589 | 0.7589 | 0.908 | +0.000 |
| 2-5 | staggered | 0.908 | SC+PQ regulation | `baseline` | 0.9088 | 0.9088 | 0.908 | +0.000 |
| 2-5 | staggered | 0.908 | SC+PQ interaction | `baseline` | 0.7652 | 0.7652 | 0.727 | -0.181 |
| 4-1 | complex | 0.661 | 3 SC | `baseline` | 0.7867 | 0.7867 | 0.661 | +0.000 |
| 4-1 | complex | 0.661 | SC+PQ regulation | `det_oblique_widen_k_edges` | 0.8244 | 0.8163 | 0.800 | +0.139 |
| 4-1 | complex | 0.661 | SC+PQ interaction | `baseline` | 0.7880 | 0.7880 | 0.661 | +0.000 |
| 4-2 | complex | 0.821 | 3 SC | `baseline` | 0.7647 | 0.7647 | 0.821 | +0.000 |
| 4-2 | complex | 0.821 | SC+PQ regulation | `baseline` | 0.7982 | 0.7982 | 0.821 | +0.000 |
| 4-2 | complex | 0.821 | SC+PQ interaction | `baseline` | 0.7671 | 0.7671 | 0.821 | +0.000 |
| 4-3 | complex | 0.574 | 3 SC | `det_tighten_lines_irregular_k` | 0.7499 | 0.7487 | 0.575 | +0.001 |
| 4-3 | complex | 0.574 | SC+PQ regulation | `baseline` | 0.7444 | 0.7444 | 0.574 | +0.000 |
| 4-3 | complex | 0.574 | SC+PQ interaction | `baseline` | 0.7499 | 0.7499 | 0.574 | +0.000 |
| 4-4 | complex | 0.819 | 3 SC | `baseline` | 0.7396 | 0.7396 | 0.819 | +0.000 |
| 4-4 | complex | 0.819 | SC+PQ regulation | `baseline` | 0.7357 | 0.7357 | 0.819 | +0.000 |
| 4-4 | complex | 0.819 | SC+PQ interaction | `baseline` | 0.7416 | 0.7416 | 0.819 | +0.000 |
| 4-5 | complex | 0.858 | 3 SC | `baseline` | 0.7475 | 0.7475 | 0.858 | +0.000 |
| 4-5 | complex | 0.858 | SC+PQ regulation | `kfree_wrap_neg_multimask` | 0.7501 | 0.7461 | 0.857 | -0.001 |
| 4-5 | complex | 0.858 | SC+PQ interaction | `baseline` | 0.7489 | 0.7489 | 0.858 | +0.000 |
| 5-2 | complex | 0.819 | 3 SC | `baseline` | 0.7851 | 0.7851 | 0.819 | +0.000 |
| 5-2 | complex | 0.819 | SC+PQ regulation | `baseline` | 0.8511 | 0.8511 | 0.819 | +0.000 |
| 5-2 | complex | 0.819 | SC+PQ interaction | `baseline` | 0.7883 | 0.7883 | 0.819 | +0.000 |
| 5-3 | complex | 0.804 | 3 SC | `baseline` | 0.7643 | 0.7643 | 0.804 | +0.000 |
| 5-3 | complex | 0.804 | SC+PQ regulation | `oblique_k_sensitivity_widen` | 0.8317 | 0.8147 | 0.820 | +0.016 |
| 5-3 | complex | 0.804 | SC+PQ interaction | `template_mask_obl_hough30_on_proud_band` | 0.7708 | 0.7677 | 0.820 | +0.016 |
| 5-4 | complex | 0.794 | 3 SC | `baseline` | 0.7954 | 0.7954 | 0.794 | +0.000 |
| 5-4 | complex | 0.794 | SC+PQ regulation | `baseline` | 0.8751 | 0.8751 | 0.794 | +0.000 |
| 5-4 | complex | 0.794 | SC+PQ interaction | `baseline` | 0.7989 | 0.7989 | 0.794 | +0.000 |
| 5-5 | complex | 0.817 | 3 SC | `det_oblique_gap45_hough30` | 0.7944 | 0.7932 | 0.831 | +0.014 |
| 5-5 | complex | 0.817 | SC+PQ regulation | `det_dilate2_hgap25` | 0.8842 | 0.8789 | 0.825 | +0.008 |
| 5-5 | complex | 0.817 | SC+PQ interaction | `baseline` | 0.7970 | 0.7970 | 0.817 | +0.000 |
