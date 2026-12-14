# Proxy formulas (LOFO MAE high → low)

Leave-one-family-out clipped MAE on the 120-row calibration table. Keep rule: **MAE only**. Frozen winner: **regulation** (lowest MAE).

Table order is **high MAE → low MAE** (worst → best). Row 1 is the highest error, not the winner.

| Order (high→low MAE) | Proxy | LOFO MAE | Role |
| --- | --- | ---: | --- |
| 1 (worst) | 3-SC | 0.101 | contrast |
| 2 | Interaction | 0.069 | contrast |
| 3 (best / frozen) | Regulation | 0.061 | **selected keep-rule winner** |

## 1. 3-SC

- LOFO MAE: **0.101**
- Additive OLS on structure rates only (no PQ).

```text
y_hat = -0.070636 + 0.949728*sc_fill + 0.157626*sc_edge + 0.000514*sc_dist
```

## 2. Interaction

- LOFO MAE: **0.069**
- Joint LAD on PQ, SC, and product terms in one fit.

```text
y_hat = 0.040050
      - 0.775585*pq_ret
      + 0.472952*sc_fill
      + 0.017806*sc_edge
      + 0.852193*pq_ret*sc_fill
      + 0.974720*pq_ret*sc_edge
```

## 3. Regulation (best / frozen)

- LOFO MAE: **0.061**
- Two-stage LAD: SC base first, then `pq_ret`×correction on the residual.

```text
y_hat = (0.026847 + 1.078327*sc_fill + 0.031491*sc_edge)
      + pq_ret * (-0.750483 + 0.084213*sc_fill + 0.922933*sc_edge)
```

Canonical machine copy: [`formulas.json`](formulas.json) (also `data/proxy/formulas.json`). Keys: `sc3`, `pq_interaction`, `pq_reg`.

Primary hold-out refinements used regulation. Interaction hold-out contrast is in `05_opus_proxy/` (weaker mean mIoU).
