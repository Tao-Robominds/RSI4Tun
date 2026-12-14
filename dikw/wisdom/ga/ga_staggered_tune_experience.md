# GA staggered tune experience (audit)

Status: distilled GA proxy audit for family staggered. Not loaded by propose.
Knob keep vs do-not-keep directions only. No scores, no subset headings.

## Kept directions

- `K_height` with small `template_scale` grow
- Wider `maxLineGap_oblique`
- Slightly larger `template_scale`
- Slightly lower `mask_r_low` for inner-edge miss
- Slightly higher `mask_r_high` for outer spill
- `binary_threshold` with modest `crop_taper_mm`
- Smaller `smoothing_window_size` alone or with longer `minLineLength_oblique`

## Do not treat as a keep

- `K_height` stacked with large `AB_height`
- `angle` with smaller `crop_taper_mm`
- Deep `mask_r_low` with Hough / upsampling stacks
- Much deeper `dark_lining_below` or large proud residual
- Large `window_size`
- Large `AB_height` alone
- Large `minLineLength_oblique` stacks with proud or depth threshold
