# Brew Buddy live v2: archived review

Karan confirmed all 15 pairs against the prewritten rubric after a Pika-assisted first pass. The saved provider output and run-time metadata were not edited. Groq GPT-OSS 20B, 15 paired questions, 30 successful calls.

| Version | Avg input tokens | Avg output tokens | Estimated INR / 1,000 | Avg latency (s) | Good / 15 |
|---|---:|---:|---:|---:|---:|
| Baseline | 1,886.4 | 82.6 | 32.49 | 0.687 | 10/15 |
| Retrieval | 397.7 | 79.1 | 8.91 | 0.672 | 13/15 |

Estimated uncached INR/1,000 = (mean input x USD 0.17 + mean output x USD 0.36) x 92.7148 / 1,000. Rates are per million tokens. See the root README for price and FX sources and limitations. The 15-second pacing between request starts is not included in reported request latency.

[Per-answer labels and reasons](review.csv) | [Baseline output](results_baseline.json) | [Retrieval output](results_retrieval.json) | [Original metadata](metadata.json)
