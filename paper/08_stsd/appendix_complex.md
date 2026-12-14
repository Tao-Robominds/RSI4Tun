# Appendix: STSD complex-case stage climb

Anchor family: staggered. Proxy: pq_reg. Reported tip is the highest-proxy arm.

| Stage | Role | pq_reg | mIoU |
| --- | --- | ---: | ---: |
| site prior | seed (spacing + `segment_order`) | 0.761 | 0.516 |
| `lining_side_half_k` | force gate | 0.762 | 0.760 |
| expert geometry | force gate / restore | 0.764 | **0.905** |
