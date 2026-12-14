# Staggered tune experience

Status: transferable prior for family staggered. Fit knobs to the current bore; do not copy a recipe from another site.

## denoise_annulus_fit

Mechanism: The denoise annulus must sit on this bore’s lining shell. Too tight drops lining; too wide leaves background spill.

Observable signature: Lining points sit outside the current mask band, or background fills the outer edge of the band.

Intervention: Adjust `mask_r_low` and `mask_r_high` together to the shell of the current cloud. Prefer a hybrid that keeps K and A2 while cutting outer spill.

Applicability: Early pack fit on a staggered family parent. Not a fixed metre recipe.

Predicted response: Partner classes stop trading with background at the band edges.

Falsifier: Cloud signature stays after the band change, or SAM depth scale resets because the band moved too far.

## dark_lining_shallow_step

Mechanism: Low-intensity lining is predicted Background when the dark cut is too deep.

Observable signature: Missed lining concentrates at low intensity and flips to Background on one or more rings.

Intervention: Raise `dark_lining_below` by a small step (shallower cut). Do not reopen a wide mask-width tweak for this signature.

Applicability: After the denoise annulus is stable. Prefer over another `mask_r_*` width change for dark spill.

Predicted response: Bottleneck lining classes rise while Background does not fall by the same amount.

Falsifier: Partner class falls by as much as the target rises, or the signature stays.

## mirror_k_geometry_flip

Mechanism: K is predicted as its neighbour when mirror placement is wrong for this bore.

Observable signature: Missed K concentrates as B2 (or neighbour) in one sector.

Intervention: Flip `mirror_k_geometry`. Prefer this over another mask-width tweak for that swap.

Applicability: Staggered family when K↔neighbour swaps dominate the residual.

Predicted response: K rises while the neighbour does not fall by the same amount.

Falsifier: Neighbour falls by as much as K rises, or the sector signature stays.

## ring_assignment_local_fix

Mechanism: One ring is rotated against its neighbours, so labels land on the wrong band.

Observable signature: Misses concentrate on a single predicted ring or a narrow theta band on that ring.

Intervention: Prefer `ring_label_shifts` or `ring_theta_split` for that ring. Do not treat this as a mask-width problem.

Applicability: After denoise and dark cut are stable. Local to the mismatched ring.

Predicted response: The ring’s lining classes rise without a global band rewrite.

Falsifier: Signature moves to another ring unchanged, or overall lining collapses.

## proud_cut_small_step

Mechanism: Proud lining residual remains after the pack is otherwise stable.

Observable signature: Surface support shows proud lining that the current residual does not cut.

Intervention: Small `proud_radius_m` / `proud_residual_mm` step on the current parent.

Applicability: Late stage on a stable staggered pack. Do not reopen flat proud doses as the next parent.

Predicted response: Proud spill drops without collapsing neighbouring classes.

Falsifier: Pack falls after the dose, or the signature stays.

## Pain: radical denoise on a working pack

Mechanism: Opening the theta gate far, or moving `mask_r_*` far enough to reset the SAM depth scale, destroys a working pack.

Observable signature: Gated point count collapses, or K IoU goes to zero after a large band move.

Intervention: Choose the next knob from the residual on the current parent. Do not replay those radical denoise edits.

Applicability: Any staggered parent that already fits the bore.

Predicted response: A residual-matched step can rise. A radical denoise replay cannot.

Falsifier: Opening a radical denoise fall as the next parent.

# STSD (staggered case)

Status: Held-out climb with a staggered family anchor. Site prior is this tunnel’s spacing plus `segment_order` (not a copied list). `lining_side_half_k` is a later force gate, not part of the prior. Selection uses the SC+PQ regulation proxy (+0.001); budget of 5, a rise resets the budget, stop after 5 consecutive no-rises. Stages 1–3 stay frozen.

## stsd_site_prior

Mechanism: Spacing and segment order seed the detector and SAM for this tunnel before any prompt gate.

Observable signature: Locked depth with no site spacing or `segment_order` yet.

Intervention: Inject this tunnel’s ring spacing and `segment_order` into detecting/SAM. Do not set `prompt_logic` here.

Applicability: STSD staggered case on locked depth. Prior only.

Predicted response: A usable but low seed for later gates.

Falsifier: Seed sets `lining_side_half_k` or omits `segment_order`.

## stsd_lining_side_half_k

Mechanism: Lining-side half-K prompting is a discrete gate after the site prior.

Observable signature: Site-prior seed is in place; prompt_logic still unset.

Intervention: Force gate `prompt_logic` to `lining_side_half_k`.

Applicability: After site-prior seed. Not part of site prior.

Predicted response: Proxy keep with a clear lining-layout lift.

Falsifier: Gate omitted, or seed already set the prompt.

## stsd_expert_geometry

Mechanism: Remaining expert detecting/SAM geometry recovers layout after the lining gate.

Observable signature: Post-lining parent still misses geometry that expert packs carry.

Intervention: Force-restore expert detecting/SAM geometry vs parent. Do not overwrite `segment_order`, `prompt_logic`, or site spacing.

Applicability: After the lining gate on the STSD staggered case.

Predicted response: Geometry restore lifts the parent into the recoverable band.

Falsifier: Only proxy moves while geometry signature stays.

## stsd_merge_distance_small_step

Mechanism: A small `merge_distance` step on the expert-geometry parent can keep a further proxy rise.

Observable signature: Expert-geometry parent is stable; residual merges remain.

Intervention: Small `merge_distance` step on that parent.

Applicability: Kept proxy rise after expert geometry on the STSD staggered case.

Predicted response: Further keep without edge collapse.

Falsifier: Edge or proxy collapses, or the step is treated as part of site prior.
