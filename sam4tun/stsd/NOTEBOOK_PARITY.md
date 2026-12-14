# Final_all_freeze vs STSD anchor

Source notebook: `data/external/Final_all_freeze.ipynb`.
Parameter pack: `anchors/stsd/12-1/`.
Scripts: `pipeline/` copied into `anchors/stsd/`, plus header skip and the
local `tunnel_meta.json` fallback.

Promoted orientation is on (`canonical_orientation: true`). The notebook
itself does not set that flag; the drive vector is the existing tunnel-12
heading in `tunnel_meta.json`.

## Named notebook literals

| JSON key | Notebook source |
|---|---|
| `delta` 0.005 | cell 8 |
| `diameter` 5.4 | cell 26 |
| `vertical_filter_window` 4.5 | cell 12, `|y - y_max| <= 4.5` |
| RANSAC 1.0 / 0.9 / 0.75 / 5 / 999 / 0.8 | cells 14–15 (refine fit; first pass uses S=0.8) |
| `polynomial_degree` 3 | cell 24 |
| `num_samples_factor` 1525 | cell 25, `ring_count * 1525` |
| `t_extrapolation` ±20 | cell 25, `linspace(-20, len+20, …)` |
| `n_jobs` 8 | cell 25 |
| `mask_r` 2.6–2.8 | cell 30 |
| `y_step` 0.5, `z_step` 0.001, `grad_threshold` 0.2 | cell 30 |
| smooth window 3, offset −0.003, cutoff 2.7 | cell 30 |
| upsample 0.08 / 0.04 / 0.02 | cell 40 |
| `curvature_threshold` 0.0005, `num_neighbors` 20 | cell 39 defaults |
| `depth_threshold_low` 0.005, `n_segment` 8, 8 | cell 45 |
| `depth_threshold_high` 0.01, `inter_radius` 0.06, `duplicate_threshold` 0.02, `num_interpolations` 0 | cell 43 defaults |
| `ring_spacing_factor` 1.5, `coverage_mode` asymmetric_full | cell 43 window uses `1.5 * n_segment[0]` from `h_min` and `1.5 * (ring_count - n_segment[1])` from `h_max`. The parameterized default `half_from_min` collapses `[8,8]` to a point, so STSD sets `asymmetric_full` with the notebook coefficient 1.5. |
| `resolution` 0.005, `window_size` 5 | cell 54 |
| binary 127, kernel 3×3, dilation 1 | cell 65 |
| oblique Hough 50 / 170 / 79, angles [6, 9] and [−9, −6] | cell 66 |
| vertical Hough 800, rho in `[W/2 ± 2·1550 px]` | cell 66 |
| `merge_distance` 6 | cell 67 |
| `K_height` 1060, `AB_height` 3180, `segment_width` 1525, `angle` 7.52, 6 segments | cells 67, 77, 79, 81 |
| `y_bounds` [3000, 11350], padding 150 | cell 77 |
| segment order K, B2, A3, A2, A1, B1 | cell 87 `block_to_label` (K=1, B2=2, A3=3, A2=4, A1=5, B1=6). Traversal around the ring is still K→B1→A…→B2 inside `process_row`; only the GT id map uses this list. |

## Derived or not named in the notebook

| Key | Value | Why |
|---|---|---|
| `slice_spacing_factor` | 1.5238 | `data/12-1/characteristics.json` ring pitch. The notebook sets `ring_count = len(cps_arr)/2` instead of a named spacing. |
| `ring_spacing_constant` | 1.5238 | same pitch, used by detection spacing checks |
| `batch_size` | 1000000 | required by the parameterized unwrapper; the notebook has no batch size |
| horizontal Hough 50 / 200 / 20 | commented cell 66 | required JSON keys; the notebook leaves horizontal Hough commented out |
| `canonical_orientation` | false | notebook centre/theta frame |
| `swap_tunnel_centers` | true | without this, STSD kept the same short-edge order as the failed canonical run and left a shear-empty band on the depth map. Locked expert notes use a reversed-axis depth image. |
| `h_ring_sign` | +1 | stored with the pack; unused when canonical is off |
| `family_mode` | staggered | selects the t1&2 code path |
| `prompt_logic` | t12_pattern | notebook Algorithm 4 prompt construction |
| `vertical_rho_mode` | w2_offset_band | encodes the cell-66 `W/2 ± 2·1550` gate |
