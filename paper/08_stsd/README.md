# 08 STSD held-out (SC+PQ regulation)

## Protocol

1. SC+PQ regulation drives the STSD set. Two lining families are considered: staggered and complex.
2. For each case the LLM chooses which family pack is the anchor. Both cases chose **staggered**.
3. Refinement then injects the STSD subset prior and the family experience. Site prior is spacing plus `segment_order` (not `lining_side_half_k`; that is a later force gate). The keep/stop rule matches Seg2Tunnel held-out refinement: budget of 5, a pq_reg rise resets the budget, stop after 5 consecutive no-rises (min_delta 0.001). Stages 1–3 stay frozen.
4. The reported mIoU is the arm with the highest pq_reg:
   - complex tip: **0.905** (`expert_geometry`)
   - staggered tip: **0.823** (`merge_distance_6_on_expert_geometry`)
5. Stage-climb tables are appendix-only (`appendix_complex.md`, `appendix_staggered.md`).

## Tip table

See `table.csv`.
