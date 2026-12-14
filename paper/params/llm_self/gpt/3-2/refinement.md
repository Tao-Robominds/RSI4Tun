# Refinement 3-2

Family: continuous
Model: gpt
Keep rule: child_proxy > parent_proxy + 0.001000
Layout gate: refuse fill-only keeps on repeating_pattern when parent sc_edge < 0.85.
Stop: 5 consecutive proxy no-rises (limit 5). Tries so far: 13.

## Parent chain

| Arm | Parent | Proxy | Kept |
| --- | --- | ---: | --- |
| `baseline` | `None` | 0.804443 | yes |
| `proud_r010_8mm` | `baseline` | 0.813779 | yes |
| `proud_r010_10mm` | `proud_r010_8mm` | 0.822091 | yes |
| `proud_r010_12mm` | `proud_r010_10mm` | 0.828013 | yes |
| `proud_r010_14mm` | `proud_r010_12mm` | 0.832162 | yes |
| `proud_r010_16mm` | `proud_r010_14mm` | 0.835646 | yes |
| `proud_r010_18mm` | `proud_r010_16mm` | 0.837702 | yes |
| `proud_r010_20mm` | `proud_r010_18mm` | 0.839084 | yes |
| `crop_taper_850_on_proud20` | `proud_r010_20mm` | 0.849227 | yes |
| `crop_taper_900_on_proud20` | `crop_taper_850_on_proud20` | 0.837326 | no |
| `crop_taper_848_on_proud20` | `crop_taper_850_on_proud20` | 0.849227 | no |
| `crop_taper_860_on_proud20` | `crop_taper_850_on_proud20` | 0.837826 | no |
| `template_scale_1p025_on_taper850` | `crop_taper_850_on_proud20` | 0.835386 | no |
| `proud22_on_taper850` | `crop_taper_850_on_proud20` | 0.849808 | no |

## Best

- arm: `crop_taper_850_on_proud20`
- proxy: 0.849227
- baseline proxy: 0.804443
- mIoU (stage 6 post-stop): 0.665000

Selection uses the compact proxy only. This ledger does not update `dikw/wisdom/best.md`.
