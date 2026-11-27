# EIDO M3–M9 comparative evaluation

The comparison ran on November 27, 2026, using the same four fictional passages and 20 labelled questions as the frozen M2 baseline. Twelve questions were labelled answerable and eight required refusal. Both retrievers used `top_k=3`. The keyword retriever ran again in the same environment to provide a comparable latency measurement.

| Metric | Keyword | TF-IDF + cosine |
| --- | ---: | ---: |
| Precision@1 | 91.67% | 100.00% |
| Precision@3 | 30.56% | 33.33% |
| Recall@1 | 91.67% | 100.00% |
| Recall@3 | 91.67% | 100.00% |
| Hit Rate@1 | 91.67% | 100.00% |
| Hit Rate@3 | 91.67% | 100.00% |
| MRR@3 | 0.9167 | 1.0000 |
| Unsupported retrieval rate | 75.00% (6/8) | 62.50% (5/8) |
| Cross-provider leakage | 0/20 | 0/20 |
| Mean retrieval latency | 0.024 ms | 0.114 ms |
| Maximum retrieval latency | 0.046 ms | 1.778 ms |

Precision@3 uses three as the denominator even though each provider has only one eligible passage. Query latency includes tokenization and ranking using in-memory data and a prebuilt TF-IDF index. It is a single-run measurement and excludes index building and response decisions. `FLOW-Q03`, which asks about getting online at home, retrieved the correct passage after phrase normalization.

## Refusal threshold and evidence checks

| Threshold | Score only: supported accepted (of 12) | Score only: unsupported refused (of 8) | Full backend: supported accepted (of 12) | Full backend: unsupported refused (of 8) |
| ---: | ---: | ---: | ---: | ---: |
| 0.00 | 12 | 3 | 12 | 8 |
| 0.20 | 12 | 5 | 12 | 8 |
| 0.30 | 12 | 5 | 12 | 8 |
| **0.35** | **12** | **5** | **12** | **8** |
| 0.38 | 11 | 5 | 11 | 8 |
| 0.45 | 9 | 6 | 9 | 8 |
| 0.55 | 7 | 8 | 7 | 8 |
| 0.65 | 5 | 8 | 5 | 8 |

At 0.35, three unsupported questions still passed the score gate. The account and evidence checks refused all three. The full backend accepted all 12 supported questions and cited their labelled relevant passages. The keyword baseline had no response layer. If its retrieval results are used as decisions, it would accept 11 of 12 supported questions and refuse 2 of 8 unsupported questions.

0.35 was the highest tested threshold that retained every supported answer. These are in-sample results. The threshold, normalization and refusal rules were developed with visibility into the same dataset. Independent validation and approved provider material are outstanding.

## Reproduce the experiment

From the repository root in an activated Python environment:

```powershell
python -m unittest discover -s tests
python -m modules.baseline_integrity
python -m modules.baseline_reproducibility
python -m modules.tfidf_evaluation --output-dir tests/results/tfidf_rerun
```

Choose a fresh output directory for each rerun. The recorded comparison, threshold sweep and per-question decisions are in [tfidf_comparison.json](../tests/results/tfidf_prototype/tfidf_comparison.json). The raw TF-IDF metrics are in [the per-question CSV](../tests/results/tfidf_prototype/tfidf_cosine_results.csv) and [the summary CSV](../tests/results/tfidf_prototype/tfidf_cosine_summary.csv).

The M2 publication is recoverable at `84a66ae`. The current verification checks 14 original SHA-256 hashes and compares 440 deterministic values against a fresh keyword run. Execution-dependent timestamps and latencies are excluded from that equality comparison.
