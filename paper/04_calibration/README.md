# Calibration archive

Proxy selection uses leave-one-family-out **clipped MAE only**. Frozen winner: **SC+PQ regulation** (lowest MAE).

Table order is **high MAE → low MAE** (worst → best). Rank 1 is the highest error, not the winner.

| Order (high→low MAE) | Proxy | LOFO MAE | Role |
| --- | --- | ---: | --- |
| 1 (worst) | 3-SC | 0.101 | contrast |
| 2 | Interaction | 0.069 | contrast |
| 3 (best / frozen) | Regulation | 0.061 | **selected keep-rule winner** |

- **3 SC** (`sc3`): additive OLS on `sc_fill`, `sc_edge`, `sc_dist`
- **SC+PQ interaction** (`pq_interaction`): joint LAD on PQ, SC, and product terms
- **SC+PQ regulation** (`pq_reg`): two-stage LAD — SC base, then `pq_ret`×correction

Details: `proxy_selection.md`, `formulas.json`. Table: `calibration_table.csv`.

Primary hold-out refinements used regulation; interaction hold-out contrast is in `05_opus_proxy/` (weaker).
