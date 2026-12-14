# Refinement 3-2

Family: continuous
Model: gemini
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 13.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.804443 | yes |
| `proud_r010_8mm_on_best` | `baseline` | 0.813779 | yes |
| `proud_r010_10mm_on_best` | `proud_r010_8mm_on_best` | 0.822091 | yes |
| `proud_r010_12mm_on_best` | `proud_r010_10mm_on_best` | 0.828013 | yes |
| `proud_r010_14mm_on_best` | `proud_r010_12mm_on_best` | 0.832162 | yes |
| `proud_r010_16mm_on_best` | `proud_r010_14mm_on_best` | 0.835646 | yes |
| `proud_r010_18mm_on_best` | `proud_r010_16mm_on_best` | 0.837702 | yes |
| `proud_r010_20mm_on_best` | `proud_r010_18mm_on_best` | 0.839084 | yes |
| `crop_taper_850_on_best` | `proud_r010_20mm_on_best` | 0.849227 | yes |
| `template_scale_1p03_on_taper850` | `crop_taper_850_on_best` | 0.839364 | no |
| `crop_taper_900_on_parent` | `crop_taper_850_on_best` | 0.837326 | no |
| `proud_r010_24mm_on_taper850` | `crop_taper_850_on_best` | 0.850124 | no |
| `crop_taper_800_on_parent` | `crop_taper_850_on_best` | 0.839084 | no |
| `proud_r010_22mm_on_taper850` | `crop_taper_850_on_best` | 0.849808 | no |

## Best

- arm: `crop_taper_850_on_best`
- proxy: 0.849227
- baseline proxy: 0.804443
- mIoU (stage 6 post-stop): 0.665000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
