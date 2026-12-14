# Paper data archive

Repo path: `paper/` (moved out of `data/`).

## Comparison baseline

**Anchor**, not deployment. Development used LLM and is part of LLM optimisation, so deployment already includes that gain and is not the claim baseline. Deployment is mentioned in the paper only as the search warm start (no detailed deploy results).

## Primary results
- Opus **3 SC** / **SC+PQ regulation** / **SC+PQ interaction**: `05_opus_proxy/` (vs anchor in `vs_anchor.md`; full 81-row listing in `proxy_27.md` / `table.csv`)
- Calibration: `04_calibration/` (table order is high→low MAE; regulation is the frozen winner)
- Anchor / development / deployment (audit) / GA: `01_`–`03_`, `07_ga/`
- STSD held-out (SC+PQ regulation): `08_stsd/`

GA audit note: `07_ga/ga_vs_anchor.md` and `*_proxy_variants.md` keep a **pre-rerun** LLM tip snapshot (Opus 0.802 / GPT 0.775 / Gemini 0.790). Do not cite those beside the paper regulation / post-promote means (**0.805**).

## GPT / Gemini (secondary)
`06_llm/consistency_gpt_gemini.md` — consistency vs Opus regulation; deltas vs **anchor**.

After self-refine, same-family tip-transfer wins were promoted when they beat each model’s own tip. Post-promote means: **gpt ≈ 0.805**, **gemini ≈ 0.805**, matching Opus regulation **0.805**.

Self-only (before promote): gpt 0.797, gemini 0.802.

LLM oneshot / `transfer_llm` re-propose traces were removed; not a paper layer.

## Duplicate regulation Opus
Kept `data/proxy/pq_reg` (0.805); removed `data/refinement/opus` (0.802).

Authoritative machine summary: `summary.json`.

## Cleanup status

Removed process trees including `data/transfer`, `data/transfer_llm`, `data/rebuild`, `data/tmp`, paper `06_llm/oneshot`, `params/llm_oneshot`. Kept thin tips under `proxy/{sc3,pq_reg,pq_interaction}`, `ga`, `params/llm_self`, plus this archive.
