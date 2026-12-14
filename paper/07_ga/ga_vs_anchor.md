# GA from expert anchor

Audit of GA tips vs expert anchor. **Not** the paper Opus regulation tip table.

LLM columns are a **pre-rerun** proxy-selected stage-6 snapshot. Do not cite them beside [`05_opus_proxy/vs_anchor.md`](../05_opus_proxy/vs_anchor.md) or [`06_llm/consistency_gpt_gemini.md`](../06_llm/consistency_gpt_gemini.md). Paper means: Opus regulation **0.805**, post-promote GPT/Gemini **0.805**. The Opus **0.802** / GPT **0.775** / Gemini **0.790** means below are this older snapshot only.

| subset | family | anchor | GA | Opus | GPT | Gemini | n_evals |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `3-7` | continuous | 0.845 | 0.847 | 0.887 | 0.853 | 0.887 | 9 |
| `3-2` | continuous | 0.631 | 0.634 | 0.664 | 0.665 | 0.665 | 6 |
| `3-3` | continuous | 0.808 | 0.808 | 0.845 | 0.827 | 0.845 | 5 |
| `3-4` | continuous | 0.622 | 0.629 | 0.646 | 0.647 | 0.647 | 13 |
| `3-5` | continuous | 0.588 | 0.588 | 0.615 | 0.615 | 0.615 | 5 |
| `3-6` | continuous | 0.836 | 0.836 | 0.868 | 0.827 | 0.868 | 5 |
| `3-8` | continuous | 0.723 | 0.724 | 0.693 | 0.717 | 0.703 | 7 |
| `3-9` | continuous | 0.820 | 0.820 | 0.854 | 0.837 | 0.854 | 5 |
| `3-10` | continuous | 0.853 | 0.853 | 0.888 | 0.871 | 0.888 | 5 |
| `1-2` | staggered | 0.774 | 0.780 | 0.875 | 0.855 | 0.875 | 11 |
| `1-3` | staggered | 0.863 | 0.867 | 0.865 | 0.815 | 0.852 | 13 |
| `1-4` | staggered | 0.597 | 0.597 | 0.780 | 0.479 | 0.481 | 5 |
| `1-5` | staggered | 0.690 | 0.690 | 0.903 | 0.610 | 0.898 | 5 |
| `2-1` | staggered | 0.870 | 0.822 | 0.849 | 0.849 | 0.849 | 14 |
| `2-2` | staggered | 0.672 | 0.845 | 0.869 | 0.861 | 0.862 | 7 |
| `2-3` | staggered | 0.799 | 0.799 | 0.832 | 0.833 | 0.832 | 5 |
| `2-4` | staggered | 0.834 | 0.834 | 0.846 | 0.846 | 0.846 | 5 |
| `2-5` | staggered | 0.884 | 0.899 | 0.900 | 0.904 | 0.906 | 10 |
| `4-1` | complex | 0.741 | 0.741 | 0.661 | 0.661 | 0.661 | 5 |
| `4-2` | complex | 0.787 | 0.787 | 0.821 | 0.821 | 0.821 | 5 |
| `4-3` | complex | 0.554 | 0.554 | 0.574 | 0.574 | 0.574 | 8 |
| `4-4` | complex | 0.784 | 0.821 | 0.819 | 0.845 | 0.819 | 8 |
| `4-5` | complex | 0.808 | 0.808 | 0.858 | 0.858 | 0.858 | 5 |
| `5-2` | complex | 0.793 | 0.793 | 0.819 | 0.819 | 0.819 | 5 |
| `5-3` | complex | 0.762 | 0.762 | 0.804 | 0.820 | 0.804 | 5 |
| `5-4` | complex | 0.760 | 0.760 | 0.794 | 0.794 | 0.794 | 8 |
| `5-5` | complex | 0.775 | 0.794 | 0.817 | 0.817 | 0.817 | 11 |

- mean anchor mIoU (27): **0.758**
- mean GA tip mIoU (27): **0.766** (this is the GA claim column)
- mean Opus tip mIoU (27): **0.802** (pre-rerun snapshot; paper regulation is **0.805**)
- mean GPT tip mIoU (27): **0.775** (pre-rerun / pre-promote snapshot; paper post-promote is **0.805**)
- mean Gemini tip mIoU (27): **0.790** (pre-rerun / pre-promote snapshot; paper post-promote is **0.805**)
- mean GA best proxy (27): **0.864835**
- mean GA n_evals (27): **7.2**
- LLM tips above are pre-rerun proxy-selected stage-6 mIoUs (not collapsed `1-4`/`1-5` live ledgers).
