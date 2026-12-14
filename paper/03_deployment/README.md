# Deployment (audit only)

Not the paper claim baseline. Claim baseline is **anchor** (`01_anchor/`, `05_opus_proxy/vs_anchor.md`).

`table.csv` column `params_vs_dev_tip_status`:

- `unmatched_dev_tip` — param packs **exist** under `paper/params/deployment/<subset>/`; the archive just did not match them to a development tip path.
- This is **not** “param files missing from disk.”

Means: see `summary.json` → `means.deployment_mIoU_audit_only`.
