# Opus proxy self-refinement (paper)

Comparison baseline: **anchor** (expert packs). Development used LLM and is part of LLM optimisation, so deployment is not the claim baseline.

| formula | n | mean mIoU | mean anchor | Δ anchor |
|---|---:|---:|---:|---:|
| 3 SC | 27 | 0.7842 | 0.7583 | +0.0259 |
| SC+PQ regulation | 27 | 0.8051 | 0.7583 | +0.0469 |
| SC+PQ interaction | 27 | 0.7739 | 0.7583 | +0.0156 |

Wisdom prior by formula:

- **3 SC** and **SC+PQ interaction**: live `dikw/wisdom/` (not the frozen `dikw/wisdom/development/` snapshot).
- **SC+PQ regulation**: frozen development-step prior.

Per-subset: `table.csv` (81 rows). Narrative listing with deploy audit columns: `proxy_27.md`.
