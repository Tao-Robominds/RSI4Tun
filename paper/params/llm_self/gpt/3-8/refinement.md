# Refinement 3-8

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 33.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.640343 | yes |
| `proud_r010_8mm` | `baseline` | 0.652934 | yes |
| `proud_r010_10mm` | `proud_r010_8mm` | 0.662121 | yes |
| `proud_r010_12mm` | `proud_r010_10mm` | 0.667477 | yes |
| `proud_r010_14mm` | `proud_r010_12mm` | 0.670855 | yes |
| `template_scale_1p03` | `proud_r010_14mm` | 0.675947 | yes |
| `proud_r010_16mm` | `template_scale_1p03` | 0.678324 | yes |
| `template_scale_1p04` | `proud_r010_16mm` | 0.687480 | yes |
| `proud_r010_18mm` | `template_scale_1p04` | 0.689117 | yes |
| `proud_r010_20mm` | `proud_r010_18mm` | 0.690463 | yes |
| `proud_r010_24mm` | `proud_r010_20mm` | 0.692087 | yes |
| `ts1p05_after_proud24` | `proud_r010_24mm` | 0.695435 | yes |
| `ts1p06_after_proud24` | `ts1p05_after_proud24` | 0.700016 | yes |
| `ts1p07_after_proud24` | `ts1p06_after_proud24` | 0.724529 | yes |
| `ts1p08_after_proud24` | `ts1p07_after_proud24` | 0.730329 | yes |
| `ts1p09_after_proud24` | `ts1p08_after_proud24` | 0.737196 | yes |
| `ts1p10_after_proud24` | `ts1p09_after_proud24` | 0.745178 | yes |
| `ts1p11_after_proud24` | `ts1p10_after_proud24` | 0.746380 | yes |
| `ab_height_3356p8_on_ts1p11` | `ts1p11_after_proud24` | 0.750221 | yes |
| `ab_height_3366p8` | `ab_height_3356p8_on_ts1p11` | 0.733739 | no |
| `ab_height_3358p8_fine` | `ab_height_3356p8_on_ts1p11` | 0.746671 | no |
| `ab_height_3357p0_fine` | `ab_height_3356p8_on_ts1p11` | 0.750221 | no |
| `ts1p115_after_ab3356p8` | `ab_height_3356p8_on_ts1p11` | 0.754255 | yes |
| `ts1p1175_after_ab3356p8` | `ts1p115_after_ab3356p8` | 0.754652 | no |
| `proud26_ts1p1175_joint` | `ts1p115_after_ab3356p8` | 0.755240 | no |
| `proud28_ts1p1175_joint` | `ts1p115_after_ab3356p8` | 0.755572 | yes |
| `proud30_on_ts1p1175` | `proud28_ts1p1175_joint` | 0.755827 | no |
| `segment_width_1210_on_parent` | `proud28_ts1p1175_joint` | 0.742078 | no |
| `proud30_ts1p118_joint` | `proud28_ts1p1175_joint` | 0.756680 | yes |
| `proud32_ts1p1185_joint` | `proud30_ts1p118_joint` | 0.757109 | no |
| `ts1p12_on_ab3356p8_proud30` | `proud30_ts1p118_joint` | 0.756401 | no |
| `proud34_ts1p119_joint` | `proud30_ts1p118_joint` | 0.757139 | no |
| `ts1p1185_hold_proud30` | `proud30_ts1p118_joint` | 0.756948 | no |
| `block_scale_1p002` | `proud30_ts1p118_joint` | 0.756680 | no |
| `grad019` | `proud30_ts1p118_joint` | 0.755500 | yes |

## Best

- arm: `grad019`
- proxy: 0.755500
- baseline proxy: 0.640343
- mIoU (stage 6 post-stop): 0.718000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.

Note: best arm promoted from same-family tip transfer (0.717 -> 0.718).
