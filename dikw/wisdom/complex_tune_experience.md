# Complex tune experience

Status: transferable prior for family complex. Fit knobs to the current bore; do not copy a recipe from another site.

## denoise_band_fit

Mechanism: The denoise band must match this bore’s lining shell before later SAM doses.

Observable signature: Pack residual is dominated by band misfit, not proud or angle.

Intervention: Adjust `mask_r_low` and `mask_r_high` together to this bore. Prefer a kept band change alone before stacking other knobs.

Applicability: Early complex-family pack fit. Not a fixed metre recipe.

Predicted response: Parent rises with band fit alone.

Falsifier: Signature stays, or later knobs are stacked before the band is settled.

## proud_cut_on_kept_band

Mechanism: Proud lining remains after the denoise band fits.

Observable signature: Surface support shows proud residual on the kept band parent.

Intervention: Small `proud_radius_m` / `proud_residual_mm` step alone on the kept band.

Applicability: After denoise_band_fit. Proud cut alone, not mixed with flat knobs.

Predicted response: Proud spill drops on the kept band.

Falsifier: Pack falls, or other knobs are reopened at the same time.

## Pain: flat and failing tries on the kept pack

Mechanism: Later knobs on the kept proud pack often stay flat: angle, ring shift, mirror, another proud dose. A much shallower dark cut and an inward inner edge fall.

Observable signature: Flat replay of those knobs, or a dark/inner-edge move that collapses lining.

Intervention: Prefer a new signature that matches a residual error on the current cloud. Do not reopen flat angle, ring-shift, mirror, or proud-dose knobs as the next parent. Do not take a large inward inner edge or a much shallower dark cut on a working pack.

Applicability: Complex family after the kept band-plus-proud parent.

Predicted response: A residual-matched try can rise. A flat or falling replay cannot.

Falsifier: Opening a flat or falling arm as the next parent.

## gap_bridge_and_geometry_steps

Mechanism: Oblique Hough gap and K height sometimes recover layout when the residual is a detection gap, not a denoise misfit.

Observable signature: Broken oblique lines or short K templates with a stable denoise band.

Intervention: Prefer `maxLineGap_oblique` and/or a measured `K_height` step matched to that residual. Optionally a measured proud residual when the signature is proud, not band.

Applicability: After band and proud are settled. Same-family transfer of the knob direction, not a copied numeric recipe.

Predicted response: Gap or height residual clears without reopening the denoise band.

Falsifier: Band is reopened, or the signature stays after the gap/height step.

# STSD (complex case)

Status: Held-out climb with a staggered family anchor. Site prior is this tunnel’s spacing plus `segment_order` (not a copied list). `lining_side_half_k` is a later force gate, not part of the prior. Selection uses the SC+PQ regulation proxy (+0.001); budget of 5, a rise resets the budget, stop after 5 consecutive no-rises. Stages 1–3 stay frozen.

## stsd_site_prior

Mechanism: Spacing and segment order seed the detector and SAM for this tunnel before any prompt gate.

Observable signature: Locked depth with no site spacing or `segment_order` yet.

Intervention: Inject this tunnel’s ring spacing and `segment_order` into detecting/SAM. Do not set `prompt_logic` here.

Applicability: STSD complex case on locked depth. Prior only.

Predicted response: A usable but low seed for later gates.

Falsifier: Seed sets `lining_side_half_k` or omits `segment_order`.

## stsd_lining_side_half_k

Mechanism: Lining-side half-K prompting is a discrete gate after the site prior.

Observable signature: Site-prior seed is in place; prompt_logic still unset.

Intervention: Force gate `prompt_logic` to `lining_side_half_k`.

Applicability: After site-prior seed. Not part of site prior. pq_reg keep with a small noise-band move is allowed.

Predicted response: Clear lining-layout lift while proxy barely moves.

Falsifier: Gate omitted, or seed already set the prompt.

## stsd_expert_geometry

Mechanism: Expert detecting/SAM geometry recovers layout after the lining gate. Prefer geometry restores over fill-only extrapolate arms that can raise proxy while collapsing the cloud.

Observable signature: Post-lining parent still misses geometry that expert packs carry.

Intervention: Force-restore expert detecting/SAM geometry (Hough, heights, offset band, geometry profile, y bounds). Do not overwrite `segment_order`, `prompt_logic`, or site spacing.

Applicability: After the lining gate on the STSD complex case. Stop here for this climb; do not claim a further merge-distance tip on complex.

Predicted response: Geometry restore lifts the parent into the recoverable band.

Falsifier: Only proxy moves while geometry signature stays, or fill-only extrapolate is preferred over geometry restore.
