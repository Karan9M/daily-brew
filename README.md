# Daily Brew | Gutbasket take-home

**Part B:** Brew Buddy, a paired benchmark of a full-knowledge-base baseline against retrieval.  
**Part A:** One Next.js product-page template for Classic and Hazelnut Cold Brew. Daily Brew is fictional. The two parts run independently; there is no checkout or live support integration.

## Run locally

Install Python 3.10+ and Node 22+ with npm. From the repository root:

```powershell
# Brew Buddy smoke test: no API key or network call
python -m unittest discover -s brewbuddy/tests -v
python brewbuddy/benchmark.py run --mode smoke

# Storefront
cd storefront
npm ci
npm run dev
```

Open the URL printed in the terminal. Try `/classic` and `/hazelnut`. For a production build and the catalogue/offer tests, use `npm run build` and `npm test` in `storefront/`. Use a fresh `--output` if a benchmark folder already exists.

## Part B | A smaller prompt, measured on the same model

The baseline still sends the complete knowledge base. Retrieval uses a small BM25-style keyword index, a Hinglish synonym map, and priority for safety or order policy when applicable. It supplies at most three entries, not the whole KB. This revision also adds explicit storage-completeness and doctor-referral instructions to the retrieval prompt, so the quality difference is not a retrieval-only ablation.

The test set contains 15 questions with [prewritten criteria](brewbuddy/eval/expected.md). Both variants used Groq `openai/gpt-oss-20b` on the same questions, alternating which variant went first. Results use 30 real provider responses; the smoke fixture is not part of the comparison.

### Saved live v2 results

| Version | Avg input tokens | Avg output tokens | Estimated INR / 1,000 | Avg latency (s) | Good / 15 |
|---|---:|---:|---:|---:|---:|
| Baseline | 1,886.4 | 82.6 | 32.49 | 0.687 | 10/15 |
| Retrieval | 397.7 | 79.1 | 8.91 | 0.672 | 13/15 |

Retrieval used **78.9% fewer input tokens** and the projected cost was **72.6% lower**. The mean latency was similar; this small run does not establish a speedup. Request latency excludes the 15-second spacing between call starts. Listed uncached rates are an estimate, not what the account was billed. It is a small regression set and some cases informed prompt changes; it is not a held-out quality result.

Karan reviewed and confirmed the 15 paired answers in the local reviewer, starting from Pika's rubric suggestions. See [all 30 verified grades and reasons](brewbuddy/runs/live-v2/review.csv) and the [saved result summary](brewbuddy/runs/live-v2/review-summary.md). A good answer must cover the rubric without unsupported claims. Generic support offers remain a concern in medical replies.

**Cost formula:** `(mean input tokens x USD 0.17 + mean output tokens x USD 0.36) x 92.7148 x 1000 / 1,000,000`. Rates are per million tokens, from [Groq's standard model pricing](https://console.groq.com/docs/models), and the USD conversion uses the [Dec 10, 2026, 1 p.m. IST RBI/FBIL reference](https://www.rbi.org.in/?t=1740755414021). Cache discounts, free-tier consumption, taxes and invoices are not measured.

### Run a fresh live comparison (optional)

From the root, enter your own Groq key at the hidden prompt. This does not read the root `.env` file automatically. The optional example rates below are INR per million tokens for the estimate above; check rates again for a new estimate.

```powershell
python brewbuddy/benchmark.py run --mode live --groq --prompt-key --output brewbuddy/runs/live-new --input-inr-per-million 15.761516 --output-inr-per-million 33.377328
# Fill live-new/review.csv against the rubric before generating the live-new report.
python brewbuddy/benchmark.py report --mode live --output brewbuddy/runs/live-new
```

The saved v2 metadata is unchanged; rates were applied after that run, so the built-in reporter may say "Not priced" for v2. Use the archived summary for the priced v2 figures. Never commit the key; see [the environment template](.env.example).

## Part A | One template, two product files

Classic is INR 540 (MRP INR 600), Hazelnut is INR 570 (MRP INR 640), and both use the same template. The product JSON records supply pricing, ingredients, benefits, serving instructions, FAQs and demo reviews. The separate offer config controls the start and end of BREW15; it expires in an open tab. The Juice layout uses locally stored images for both flavours, keyboard-accessible FAQs, and reduced-motion support. Product switching preserves scroll position. The photos are illustrative and the reviews are fictional.

For a live store: stage the template, check mobile purchase paths and before/during/after offer states in the store time zone, publish after sign-off, and keep the previous theme ready for rollback.

## With another week

- Add unseen Hinglish and ambiguous support questions. Separate retrieval misses from bad responses to the right context.
- Make medical and out-of-scope responses explicit, then verify with regression tests before attempting a support handoff.
- Test more repeated runs and record actual cache usage before making a stronger savings or latency claim.

[AI notes](AI_NOTES.md) · [Session excerpts](ai-logs/) · [Demo and submission checklist](HANDOFF.md)
