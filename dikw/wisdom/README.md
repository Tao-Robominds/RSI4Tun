# Wisdom

Transferable family priors. One experience file per family. Open [`best.md`](best.md) before a run.

## What belongs here

- Distilled family experience: Mechanism, Observable signature, Intervention, Applicability, Predicted response, Falsifier.
- Pre-run Gain and Pain as knob directions (no scores, no scan ids).
- Pointers under [`development/`](development/) to the live files.
- GA knob rules under [`ga/`](ga/) (proxy-only traps and keep directions).

## What does not belong here

- Trial score tables, Mean IoU, class IoUs, or proxy score pairs. Those stay under result JSON, `performance.md`, and `paper/`.
- Subset or station ids, or copied bore recipes (fixed mask radii, spacing lists, ring+theta bands).
- Hand-picked weights described as learned.

## Current prior

One experience file per family. A run loads the experience for that family.

- Staggered: [`staggered_tune_experience.md`](staggered_tune_experience.md) (includes folded STSD staggered-case cluster)
- Complex: [`complex_tune_experience.md`](complex_tune_experience.md) (includes folded STSD complex-case cluster)
- Continuous: [`continuous_tune_experience.md`](continuous_tune_experience.md)
- Pre-run record: [`best.md`](best.md)
- Development pointers: [`development/`](development/)

Live files in this directory are the transferable prior. Fit knobs to the current bore; do not copy a numeric recipe from another site.
