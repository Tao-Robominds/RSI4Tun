# Degradation overlays

Lowest-GT-mIoU valid calibration arm per family. Unfolding keys dropped.

| family | source | GT mIoU | keys |
| --- | --- | ---: | --- |
| staggered | sobol_004 | 0.043 | denoising.mask_r_low, denoising.mask_r_high, sam.angle, sam.dark_lining_below, sam.proud_radius_m, sam.proud_residual_mm, sam.K_height, denoising.grad_threshold |
| continuous | sobol_012 | 0.043 | denoising.mask_r_low, denoising.mask_r_high, denoising.mask_theta_low, denoising.mask_theta_high, sam.angle, sam.proud_radius_m, sam.proud_residual_mm, sam.template_scale, sam.K_height, sam.crop_taper_mm, denoising.grad_threshold |
| complex | explore_004 | 0.036 | denoising.mask_r_low, denoising.mask_r_high, sam.angle, sam.proud_radius_m, sam.proud_residual_mm, sam.K_height, sam.crop_taper_mm, denoising.grad_threshold |
