# GA best (audit)

Audit of compact-proxy GA search. Not loaded by propose.
Loaded advice lives in `traps.md` and the family experience / `best.md` knob directions.
No scores and no subset headings here.

## staggered

### Kept directions

- `K_height` with small `template_scale` grow
- Wider `maxLineGap_oblique`
- Slightly larger `template_scale`
- Slightly lower `mask_r_low` when the residual is an inner-edge miss
- Slightly higher `mask_r_high` when the residual is outer spill
- `binary_threshold` with modest `crop_taper_mm`
- Smaller `smoothing_window_size` alone or with longer `minLineLength_oblique`

### Do not treat as a keep

- `K_height` stacked with large `AB_height`
- `angle` with smaller `crop_taper_mm`
- Deep `mask_r_low` with Hough / upsampling stacks
- Much deeper `dark_lining_below` or large proud residual
- Large `window_size`
- Large `AB_height` alone
- Large `minLineLength_oblique` stacks with proud or depth threshold

## continuous

### Kept directions

- Small `angle` step matched to residual
- Slightly higher `mask_r_low` when the residual is an inner-edge miss
- Modest `grad_threshold` raise
- `AB_height` with narrower `maxLineGap_oblique` and a small `angle` step
- Modest `K_height` when templates undersize K

### Do not treat as a keep

- Large `AB_height` with large proud residual
- Tight `mask_r_high` / `mask_r_low` pairs that reset depth scale
- `upsampling_stage3_target_distance` stacks with dark cut
- Shrinking `template_scale`
- Stacking flat pairs that failed over the best single

## complex

### Kept directions

- Slightly lower `mask_r_low` with neutral `template_scale` when the residual is an inner-edge miss
- Measured `K_height` with wider `maxLineGap_oblique` and a measured proud residual
- Slightly lower `mask_r_low` with large `AB_height` and larger `proud_radius_m` when proud residual dominates
- Wider `maxLineGap_oblique` alone when the residual is an oblique gap

### Do not treat as a keep

- Large `AB_height` / `K_height` stacks without a matching residual
- Outer `mask_r_high` nudge alone (proxy-only trap)
- Combined Hough + dark cut + smaller template (proxy-only trap)
- Large `window_size` stacks
- Depth-threshold-only probes without a matching edge residual
