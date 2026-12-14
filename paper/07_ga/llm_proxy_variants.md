# LLM tip scores under alternate proxies

**Not a paper claim table.** Scores the older Opus/GPT/Gemini tip list under exploratory proxy names (`compact`, `PQ-reg3`, `PQ-reg4`) that are **not** the three paper formulas. Do not cite beside [`05_opus_proxy/vs_anchor.md`](../05_opus_proxy/vs_anchor.md) or [`06_llm/consistency_gpt_gemini.md`](../06_llm/consistency_gpt_gemini.md). Paper means: Opus regulation **0.805**, post-promote GPT/Gemini **0.805**.

Collapsed `1-4`/`1-5`/`2-2` live ledgers are **excluded** (quota-blocked redeploy wipe).
Tip mIoU for those three still comes from the authentic pre-wipe tip table.
Proxy scores require non-collapsed tip `*_result.json` (wiped for those three).

## opus

| subset | arm | tip mIoU | compact | 3 SC | PQ-reg4 | PQ-reg3 | note |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `3-7` | `baseline` | 0.887 | 0.942 | 0.801 | 0.803 | 0.816 | tip_result+deploy_sc_dist |
| `3-2` | `proud_r010_20mm_on_best` | 0.664 | 0.798 |  |  | 0.749 | tip_result |
| `3-3` | `baseline` | 0.845 | 0.963 | 0.808 | 0.809 | 0.823 | tip_result+deploy_sc_dist |
| `3-4` | `proud_residual_30mm_r010` | 0.646 | 0.630 |  |  | 0.642 | tip_result |
| `3-5` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.615 | 0.674 |  |  | 0.676 | tip_result |
| `3-6` | `baseline` | 0.868 | 0.716 | 0.675 | 0.678 | 0.695 | tip_result+deploy_sc_dist |
| `3-8` | `template_scale_1p11_on_parent` | 0.693 | 0.735 |  |  | 0.688 | tip_result |
| `3-9` | `baseline` | 0.854 | 0.880 | 0.761 | 0.763 | 0.778 | tip_result+deploy_sc_dist |
| `3-10` | `baseline` | 0.888 | 0.824 | 0.730 | 0.733 | 0.747 | tip_result+deploy_sc_dist |
| `1-2` | `baseline` | 0.875 | 0.885 | 0.737 | 0.743 | 0.753 | tip_result+deploy_sc_dist |
| `1-3` | `dark_cut_m1520_on_band_2p65_2p85` | 0.865 | 0.924 |  |  | 0.775 | tip_result |
| `1-4` | `proud_ladder_054_21mm` | 0.780 |  |  |  |  | wiped_tip_tree |
| `1-5` | `proud_residual_22mm_on_dark1700_best` | 0.903 |  |  |  |  | wiped_tip_tree |
| `2-1` | `baseline` | 0.849 | 0.887 | 0.749 | 0.755 | 0.765 | tip_result+deploy_sc_dist |
| `2-2` | `fill_deep_dark_m1520_proud13` | 0.869 |  |  |  |  | wiped_tip_tree |
| `2-3` | `baseline` | 0.832 | 0.892 | 0.753 | 0.759 | 0.768 | tip_result+deploy_sc_dist |
| `2-4` | `baseline` | 0.846 | 0.882 | 0.754 | 0.759 | 0.769 | tip_result+deploy_sc_dist |
| `2-5` | `hough_gap_bridge_fill` | 0.900 | 0.907 |  |  | 0.771 | tip_result |
| `4-1` | `baseline` | 0.661 | 0.804 | 0.784 | 0.785 | 0.768 | tip_result+deploy_sc_dist |
| `4-2` | `baseline` | 0.821 | 0.798 | 0.765 | 0.767 | 0.755 | tip_result+deploy_sc_dist |
| `4-3` | `baseline` | 0.574 | 0.735 | 0.747 | 0.747 | 0.734 | tip_result+deploy_sc_dist |
| `4-4` | `baseline` | 0.819 | 0.736 | 0.740 | 0.742 | 0.727 | tip_result+deploy_sc_dist |
| `4-5` | `baseline` | 0.858 | 0.746 | 0.748 | 0.749 | 0.733 | tip_result+deploy_sc_dist |
| `5-2` | `baseline` | 0.819 | 0.851 | 0.785 | 0.788 | 0.776 | tip_result+deploy_sc_dist |
| `5-3` | `baseline` | 0.804 | 0.815 | 0.764 | 0.768 | 0.756 | tip_result+deploy_sc_dist |
| `5-4` | `baseline` | 0.794 | 0.860 | 0.792 | 0.795 | 0.783 | tip_result+deploy_sc_dist |
| `5-5` | `baseline` | 0.817 | 0.879 | 0.793 | 0.797 | 0.784 | tip_result+deploy_sc_dist |

## gpt

| subset | arm | tip mIoU | compact | 3 SC | PQ-reg4 | PQ-reg3 | note |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `3-7` | `ab_height_3386p8` | 0.853 | 1.000 |  |  | 0.850 | tip_result |
| `3-2` | `crop_taper_850_on_proud20` | 0.665 | 0.849 |  |  | 0.759 | tip_result |
| `3-3` | `crop_taper_850_after_proud20` | 0.827 | 1.000 |  |  | 0.853 | tip_result |
| `3-4` | `crop_taper_850_on_proud30` | 0.647 | 0.648 |  |  | 0.647 | tip_result |
| `3-5` | `ts1p125_proud32` | 0.615 | 0.688 |  |  | 0.679 | tip_result |
| `3-6` | `k_height_750_continuation` | 0.827 | 0.795 |  |  | 0.734 | tip_result |
| `3-8` | `proud30_ts1p118_joint` | 0.717 | 0.757 |  |  | 0.700 | tip_result |
| `3-9` | `crop_taper_855_microstep` | 0.837 | 0.926 |  |  | 0.809 | tip_result |
| `3-10` | `template_scale_1p0145` | 0.871 | 0.879 |  |  | 0.780 | tip_result |
| `1-2` | `proud_residual_32mm_accumulation` | 0.855 | 0.929 |  |  | 0.786 | tip_result |
| `1-3` | `deep_proud_two_rung_step` | 0.815 | 0.944 |  |  | 0.798 | tip_result |
| `1-4` | `unfold_vertical_filter_4p0_edge` | 0.479 |  |  |  |  | wiped_tip_tree |
| `1-5` | `—` | 0.610 |  |  |  |  | wiped_tip_tree |
| `2-1` | `outer_edge_2p825_bisect` | 0.849 | 0.917 |  |  | 0.786 | tip_result |
| `2-2` | `—` | 0.861 |  |  |  |  | wiped_tip_tree |
| `2-3` | `fill_widen_mask_2p69_2p80` | 0.833 | 0.901 |  |  | 0.773 | tip_result |
| `2-4` | `baseline` | 0.846 | 0.882 | 0.754 | 0.759 | 0.769 | tip_result+deploy_sc_dist |
| `2-5` | `proud22_at_dark1640` | 0.904 | 0.930 |  |  | 0.789 | tip_result |
| `4-1` | `baseline` | 0.661 | 0.816 | 0.787 | 0.788 | 0.771 | tip_result+deploy_sc_dist |
| `4-2` | `baseline` | 0.821 | 0.798 | 0.765 | 0.767 | 0.755 | tip_result+deploy_sc_dist |
| `4-3` | `baseline` | 0.574 | 0.744 | 0.749 | 0.750 | 0.736 | tip_result+deploy_sc_dist |
| `4-4` | `recover_irregular_k_obliques` | 0.845 | 0.754 |  |  | 0.731 | tip_result |
| `4-5` | `baseline` | 0.858 | 0.746 | 0.748 | 0.749 | 0.733 | tip_result+deploy_sc_dist |
| `5-2` | `baseline` | 0.819 | 0.851 | 0.785 | 0.788 | 0.776 | tip_result+deploy_sc_dist |
| `5-3` | `detect_dilate2_fill` | 0.820 | 0.832 |  |  | 0.760 | tip_result |
| `5-4` | `baseline` | 0.794 | 0.875 | 0.795 | 0.799 | 0.786 | tip_result+deploy_sc_dist |
| `5-5` | `baseline` | 0.817 | 0.879 | 0.793 | 0.797 | 0.784 | tip_result+deploy_sc_dist |

## gemini

| subset | arm | tip mIoU | compact | 3 SC | PQ-reg4 | PQ-reg3 | note |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| `3-7` | `baseline` | 0.887 | 0.942 | 0.801 | 0.803 | 0.816 | tip_result+deploy_sc_dist |
| `3-2` | `crop_taper_850_on_best` | 0.665 | 0.849 |  |  | 0.759 | tip_result |
| `3-3` | `baseline` | 0.845 | 0.963 | 0.808 | 0.809 | 0.823 | tip_result+deploy_sc_dist |
| `3-4` | `crop_taper_850_on_parent` | 0.647 | 0.648 |  |  | 0.647 | tip_result |
| `3-5` | `proud_r010_32mm_on_ts1p13_k860_taper800` | 0.615 | 0.688 |  |  | 0.679 | tip_result |
| `3-6` | `baseline` | 0.868 | 0.716 | 0.675 | 0.678 | 0.695 | tip_result+deploy_sc_dist |
| `3-8` | `k_height_830_on_parent` | 0.703 | 0.762 |  |  | 0.702 | tip_result |
| `3-9` | `baseline` | 0.854 | 0.880 | 0.761 | 0.763 | 0.778 | tip_result+deploy_sc_dist |
| `3-10` | `baseline` | 0.888 | 0.824 | 0.730 | 0.733 | 0.747 | tip_result+deploy_sc_dist |
| `1-2` | `baseline` | 0.875 | 0.885 | 0.737 | 0.743 | 0.753 | tip_result+deploy_sc_dist |
| `1-3` | `mask_r_high_2p89` | 0.852 | 0.948 |  |  | 0.797 | tip_result |
| `1-4` | `denoise_r_band_widen_2p67_2p82` | 0.481 |  |  |  |  | wiped_tip_tree |
| `1-5` | `—` | 0.898 |  |  |  |  | wiped_tip_tree |
| `2-1` | `baseline` | 0.849 | 0.887 | 0.749 | 0.755 | 0.765 | tip_result+deploy_sc_dist |
| `2-2` | `—` | 0.862 |  |  |  |  | wiped_tip_tree |
| `2-3` | `baseline` | 0.832 | 0.892 | 0.753 | 0.759 | 0.768 | tip_result+deploy_sc_dist |
| `2-4` | `baseline` | 0.846 | 0.882 | 0.754 | 0.759 | 0.769 | tip_result+deploy_sc_dist |
| `2-5` | `proud_residual_18mm_on_dark1540` | 0.906 | 0.928 |  |  | 0.787 | tip_result |
| `4-1` | `baseline` | 0.661 | 0.816 | 0.787 | 0.788 | 0.771 | tip_result+deploy_sc_dist |
| `4-2` | `baseline` | 0.821 | 0.798 | 0.765 | 0.767 | 0.755 | tip_result+deploy_sc_dist |
| `4-3` | `baseline` | 0.574 | 0.744 | 0.749 | 0.750 | 0.736 | tip_result+deploy_sc_dist |
| `4-4` | `baseline` | 0.819 | 0.736 | 0.740 | 0.742 | 0.727 | tip_result+deploy_sc_dist |
| `4-5` | `baseline` | 0.858 | 0.746 | 0.748 | 0.749 | 0.733 | tip_result+deploy_sc_dist |
| `5-2` | `baseline` | 0.819 | 0.851 | 0.785 | 0.788 | 0.776 | tip_result+deploy_sc_dist |
| `5-3` | `baseline` | 0.804 | 0.815 | 0.764 | 0.768 | 0.756 | tip_result+deploy_sc_dist |
| `5-4` | `baseline` | 0.794 | 0.875 | 0.795 | 0.799 | 0.786 | tip_result+deploy_sc_dist |
| `5-5` | `baseline` | 0.817 | 0.879 | 0.793 | 0.797 | 0.784 | tip_result+deploy_sc_dist |

