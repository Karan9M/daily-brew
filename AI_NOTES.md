# AI collaboration notes

Karan directed the work, reproduced issues on Windows, approved the visual direction, and ran the live Groq benchmark. Pika assisted with implementation, test coverage, and the first scoring pass. These notes distinguish what Karan observed from what the assistant checked; the score sheet is not labeled as Karan's independent grading.

## 1. Product switching looked like a page reload

- **Caught by Karan:** A flavour change visibly jumped to the top. Checking `performance.timeOrigin` before and after showed it was the same document, not a full reload.
- **Fix:** Keep Next.js client-side links and set `scroll={false}` for both flavour links. Karan confirmed the jump was gone.
- **Regression check:** `storefront/tests/browser_smoke.py` checks the new heading, price, scroll position and unchanged time origin. The latest browser run also loaded the matching photos for both flavours at 375, 768 and 1440 px.

## 2. An API key that worked in a direct request still failed in the benchmark

- **Caught by Karan:** A minimal Groq chat completion in PowerShell returned `OK.`, but the Python benchmark returned HTTP errors. The pasted Python request built a JSON payload without attaching it to the POST.
- **Fix:** Send the serialized JSON as the request body and use Groq-compatible completion parameters. The final request is in `brewbuddy/provider.py`. The successful run is evidence that the final integration worked, not proof that one issue explains every initial HTTP error.
- **Verification:** Karan reran locally and reported all 15 baseline/retrieval pairs completed. The provider contract has mocked coverage; the raw live v2 files provide separate evidence for actual model usage.

## 3. The design export did not switch all the product imagery

- **Caught by Karan:** The preferred Juice design supplied one main image. Switching the mock's title and price alone would still leave Classic imagery above a Hazelnut product.
- **Fix:** Use distinct hero, portrait and thumbnail assets for each flavour in the same Next.js template. The assistant generated the missing Hazelnut images and removed a stray Classic label from an early draft.
- **Verification:** The assistant clicked through the real app and checked that each flavour loaded its own images and changed price and ingredients. The browser smoke test explicitly checks the Hazelnut hero and portrait on switch.

## Decision against an AI suggestion

Pika recommended keeping the first working storefront to protect the deadline. Karan chose to replace it with his second Juice design because the earlier page felt generic and the selected composition better matched the coffee packaging. The tradeoff was additional browser testing. The older working files were backed up, and the redesign was limited to Part A so it did not disturb the saved Part B run.

## Benchmark review

Karan used the side-by-side reviewer to confirm all 15 pairs, starting from Pika's 30 suggested labels. The verified export is now `brewbuddy/runs/live-v2/review.csv`; reasons are recorded beside each answer. The medical replies were scored on doctor referral; generic support offers are still a gap. No automatic judge, customer handoff, or production deployment was used.

See [task excerpts](ai-logs/2026-12-10-to-15-review-excerpts.md) for the observed decisions and failures.
