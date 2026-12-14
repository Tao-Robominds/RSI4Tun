# Opus tip scores under alternate proxies

**Not a paper claim table.** Scores the older Opus tip list under exploratory proxy names (`compact`, `PQ-reg3`, `PQ-reg4`) that are **not** the three paper formulas (3 SC / SC+PQ interaction / SC+PQ regulation). Do not cite beside [`05_opus_proxy/vs_anchor.md`](../05_opus_proxy/vs_anchor.md). Paper Opus regulation mean is **0.805** on the kept tip set.

Formulas from user (clip to [0,1]). Compact = frozen pooled_lad.
Features from Opus `*_result.json`. `sc_dist` from current deployment only when tip arm is intact `baseline`.
Excluded collapsed/wiped tip artifacts: ['1-4', '1-5', '2-2'].

| subset | family | arm | tip mIoU | compact | 3 SC | PQ-reg4 | PQ-reg3 |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| `3-7` | continuous | `baseline` | 0.887 | 0.942 | 0.801 | 0.803 | 0.816 |
| `3-2` | continuous | `proud_r010_20mm_on_best` | 0.664 | 0.798 |  |  | 0.749 |
| `3-3` | continuous | `baseline` | 0.845 | 0.963 | 0.808 | 0.809 | 0.823 |
| `3-4` | continuous | `proud_residual_30mm_r010` | 0.646 | 0.630 |  |  | 0.642 |
| `3-5` | continuous | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.615 | 0.674 |  |  | 0.676 |
| `3-6` | continuous | `baseline` | 0.868 | 0.716 | 0.675 | 0.678 | 0.695 |
| `3-8` | continuous | `template_scale_1p11_on_parent` | 0.693 | 0.735 |  |  | 0.688 |
| `3-9` | continuous | `baseline` | 0.854 | 0.880 | 0.761 | 0.763 | 0.778 |
| `3-10` | continuous | `baseline` | 0.888 | 0.824 | 0.730 | 0.733 | 0.747 |
| `1-2` | staggered | `baseline` | 0.875 | 0.885 | 0.737 | 0.743 | 0.753 |
| `1-3` | staggered | `dark_cut_m1520_on_band_2p65_2p85` | 0.865 | 0.924 |  |  | 0.775 |
| `1-4`† | staggered | `baseline` | 0.780 | 0.830 |  |  | 0.741 |
| `1-5`† | staggered | `proud_residual_22mm_on_dark1700_best` | 0.903 |  |  |  |  |
| `2-1` | staggered | `baseline` | 0.849 | 0.887 | 0.749 | 0.755 | 0.765 |
| `2-2`† | staggered | `fill_deep_dark_m1520_proud13` | 0.869 |  |  |  |  |
| `2-3` | staggered | `baseline` | 0.832 | 0.892 | 0.753 | 0.759 | 0.768 |
| `2-4` | staggered | `baseline` | 0.846 | 0.882 | 0.754 | 0.759 | 0.769 |
| `2-5` | staggered | `hough_gap_bridge_fill` | 0.900 | 0.907 |  |  | 0.771 |
| `4-1` | complex | `baseline` | 0.661 | 0.804 | 0.784 | 0.785 | 0.768 |
| `4-2` | complex | `baseline` | 0.821 | 0.798 | 0.765 | 0.767 | 0.755 |
| `4-3` | complex | `baseline` | 0.574 | 0.735 | 0.747 | 0.747 | 0.734 |
| `4-4` | complex | `baseline` | 0.819 | 0.736 | 0.740 | 0.742 | 0.727 |
| `4-5` | complex | `baseline` | 0.858 | 0.746 | 0.748 | 0.749 | 0.733 |
| `5-2` | complex | `baseline` | 0.819 | 0.851 | 0.785 | 0.788 | 0.776 |
| `5-3` | complex | `baseline` | 0.804 | 0.815 | 0.764 | 0.768 | 0.756 |
| `5-4` | complex | `baseline` | 0.794 | 0.860 | 0.792 | 0.795 | 0.783 |
| `5-5` | complex | `baseline` | 0.817 | 0.879 | 0.793 | 0.797 | 0.784 |

† collapsed/wiped — tip features unavailable or not comparable.

## Agreement with Opus tip mIoU (non-collapsed only)

| Proxy | n | mean score | MAE | bias |
| --- | ---: | ---: | ---: | ---: |
| compact | 24 | 0.823 | 0.065 | +0.028 |
| 3 SC | 18 | 0.760 | 0.090 | -0.057 |
| PQ-reg4 (additive) | 18 | 0.763 | 0.087 | -0.054 |
| PQ-reg3 (no sc_dist) | 24 | 0.751 | 0.079 | -0.044 |
