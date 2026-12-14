# GPT / Gemini consistency (secondary)

Not a primary paper claim. Formula: SC+PQ regulation.

Baseline: **anchor** (development used LLM and is part of LLM optimisation; do not claim vs deployment).

After self-refine, same-family tip transfer wins were promoted when they beat the model’s own tip (historical apply). Post-promote means match Opus regulation at **0.805** (rounded).

| model | n | mean mIoU | mean anchor | Δ anchor | vs Opus reg |
|---|---:|---:|---:|---:|---:|
| gpt (post-promote) | 27 | 0.805 | 0.758 | +0.047 | -0.000 |
| gemini (post-promote) | 27 | 0.805 | 0.758 | +0.047 | +0.000 |
| Opus regulation | 27 | 0.805 | 0.758 | +0.047 | 0.000 |

Self-only (before promote): gpt 0.797, gemini 0.802.

Per-subset (post-promote tips): `self/table.csv`.

LLM oneshot / `transfer_llm` re-propose traces removed; not a paper layer.
