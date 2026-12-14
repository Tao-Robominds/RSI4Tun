# Continuous tune experience

Status: transferable prior for family continuous. Fit knobs to the current bore; do not copy a recipe from another site.

## Pain: radical denoise on a working pack

Mechanism: Do not take a pack that already fits the bore and move the theta gate or the denoise radius so far that the run cannot be expected to work. Opening `mask_theta_low` far admits the excluded band. Moving `mask_r_high` or `mask_r_low` far can reset the SAM depth-image scale and collapse K.

Observable signature: Gated point count collapses after a large theta open, or K IoU goes to zero after a large band move.

Intervention: Choose the next knob from the residual error on the current parent cloud. Do not repeat those radical denoise edits.

Applicability: Continuous pack that already fits the bore.

Predicted response: A residual-matched try can rise. A radical denoise replay cannot.

Falsifier: Opening any of those falling arms as the next parent.

## mirror_then_template_grow

Mechanism: K FN partners are mostly Background in one sector when mirror placement is wrong; templates then undersize residual K/B1.

Observable signature: K FN is Background in one theta sector; after mirror, residual K/B1 FN remains Background.

Intervention: Flip `mirror_k_geometry` first when that sector signature appears. Then a small `template_scale` grow on the new parent.

Applicability: Continuous family early residual. Directional steps, not a copied scale recipe.

Predicted response: K (then K/B1) rises without reopening the denoise band.

Falsifier: Band is reopened, or the sector signature stays after the flip.

## k_height_and_crop_taper_steps

Mechanism: Residual K FN after template grow needs a measured height step; crop taper then clears edge residual on that parent.

Observable signature: K FN remains after mirror and template grow; then edge residual after height steps.

Intervention: Small `K_height` steps above the current parent, then a larger `crop_taper_mm` on that parent.

Applicability: After mirror_then_template_grow. Continuous pack only.

Predicted response: K and edge residuals clear without radical denoise.

Falsifier: Height or taper is applied before mirror/template when the sector signature still points at mirror.

## proud_residual_late_step

Mechanism: Continuous finds its own proud residual after geometry steps settle.

Observable signature: Proud lining remains after mirror, template, height, and taper.

Intervention: Small `proud_radius_m` / `proud_residual_mm` step on the current parent. A slightly larger residual on the same radius can follow if the first keep holds.

Applicability: Late continuous climb. Stage-5 proud after geometry is settled.

Predicted response: Proud spill drops without collapsing the pack.

Falsifier: Proud is opened before geometry residuals are addressed, or a radical denoise is mixed in.

## gap_angle_and_grad_steps

Mechanism: Small `angle`, inner `mask_r_low`, `AB_height` with oblique gap, or `grad_threshold` can transfer when the residual matches detection/edge, not denoise collapse.

Observable signature: Stable continuous parent with a detection gap, soft gradient edge, or small angle misfit.

Intervention: Prefer the matching single knob direction. Do not stack pairs that stayed flat over the best single.

Applicability: Same-family transfer of knob direction after the main continuous trail. Not a copied numeric recipe.

Predicted response: Single matched step rises. Stacks of flat pairs do not clear a meaningful rise over the best single.

Falsifier: Stacking flat pairs is preferred over a single matched residual.
