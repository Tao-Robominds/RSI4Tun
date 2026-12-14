# Best

Open this file before a run. One section per family.
Gain and Pain are transferable knob directions. Scores and pack paths live in result JSON and performance notes, not here.

## staggered

- case: staggered
- pack: `configs/families/staggered`

### Gain

- Fit `mask_r_low` / `mask_r_high` to this bore’s lining shell before other knobs.
- Small shallower step on `dark_lining_below` when low-intensity lining flips to Background.
- Flip `mirror_k_geometry` when K is predicted as its neighbour in one sector.
- Prefer `ring_label_shifts` / `ring_theta_split` when one ring is rotated against its neighbours.
- Small proud cut (`proud_radius_m` / `proud_residual_mm`) once the pack is stable.
- Oblique `maxLineGap_oblique` or measured `K_height` / `template_scale` when the residual is a detection gap, not a band misfit.

### Pain

- Do not open `mask_theta_low` far on a working pack.
- Do not move `mask_r_*` far enough to reset the SAM depth scale.
- Do not reopen flat proud doses, flat angle, or flat ring edits as the next parent.

## complex

- case: complex
- pack: `configs/families/complex`

### Gain

- Fit the denoise band to this bore first; keep that band change alone before stacking.
- Small proud cut alone on the kept band.
- Measured `maxLineGap_oblique` and/or `K_height` when the residual is a detection gap after band and proud settle.

### Pain

- Do not reopen flat angle, ring shift, mirror, or another proud dose as the next parent.
- Do not take a much shallower dark cut or an inward inner edge on a working pack.

## continuous

- case: continuous
- pack: `configs/families/continuous`

### Gain

- Flip `mirror_k_geometry` when K FN is Background in one sector.
- Small `template_scale` grow, then small `K_height` steps, then larger `crop_taper_mm`.
- Small proud residual once geometry steps settle.
- Single matched `angle`, `mask_r_low`, `grad_threshold`, or oblique-gap step when the residual matches; prefer single over flat stacks.

### Pain

- Do not open `mask_theta_low` far on a working pack.
- Do not move `mask_r_*` far enough to reset the SAM depth scale.
- Do not stack flat knob pairs that failed to clear a meaningful rise over the best single.
