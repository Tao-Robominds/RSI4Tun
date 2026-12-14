# GA complex tune experience (audit)

Status: distilled GA proxy audit for family complex. Not loaded by propose.
Knob keep vs do-not-keep directions only. No scores, no subset headings.

## Kept directions

- Slightly lower `mask_r_low` with neutral `template_scale` for inner-edge miss
- Measured `K_height` with wider `maxLineGap_oblique` and a measured proud residual
- Slightly lower `mask_r_low` with large `AB_height` and larger `proud_radius_m` when proud dominates
- Wider `maxLineGap_oblique` alone for an oblique gap

## Do not treat as a keep

- Large `AB_height` / `K_height` stacks without a matching residual
- Outer `mask_r_high` nudge alone (proxy-only)
- Combined Hough + dark cut + smaller template (proxy-only)
- Large `window_size` stacks
- Depth-threshold-only probes without a matching edge residual
