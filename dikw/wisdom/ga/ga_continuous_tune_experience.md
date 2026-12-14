# GA continuous tune experience (audit)

Status: distilled GA proxy audit for family continuous. Not loaded by propose.
Knob keep vs do-not-keep directions only. No scores, no subset headings.

## Kept directions

- Small `angle` step matched to residual
- Slightly higher `mask_r_low` for inner-edge miss
- Modest `grad_threshold` raise
- `AB_height` with narrower `maxLineGap_oblique` and a small `angle` step
- Modest `K_height` when templates undersize K

## Do not treat as a keep

- Large `AB_height` with large proud residual
- Tight `mask_r_high` / `mask_r_low` pairs that reset depth scale
- `upsampling_stage3_target_distance` stacks with dark cut
- Shrinking `template_scale`
- Stacking flat pairs that failed over the best single
- Large `window_size` or aggressive depth-threshold probes without a matching edge residual
