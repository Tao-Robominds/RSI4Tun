# Appendix: STSD staggered-case stage climb

Anchor family: staggered. Proxy: pq_reg. Reported tip is the highest-proxy arm.

| Stage | Role | pq_reg | mIoU |
| --- | --- | ---: | ---: |
| site prior | seed (spacing + `segment_order`) | 0.553 | 0.388 |
| `lining_side_half_k` | force gate | 0.651 | 0.630 |
| expert geometry | force gate | 0.652 | 0.805 |
| `merge_distance` 6 | kept refine | 0.708 | **0.823** |
