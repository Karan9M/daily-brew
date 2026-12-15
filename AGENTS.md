# Daily Brew assignment: implementation instructions

- Build only required Part B and chosen Part A. Keep them runnable independently.
- Use fictional Daily Brew data only. Never put secrets, personal data, unrelated conversations, or real orders in source control or logs.
- Keep the supplied baseline behavior: full KB every query. Compare it with one retrieval change on the same 15 questions and the same provider/model. Capture the actual provider token usage and elapsed time; never present a stub run as a measured model run.
- Retrieve at most three entries for each question. Keep the assistant bounded to KB content, no medical advice, and escalate uncertain/order-specific requests appropriately.
- Store content and offer configuration as data, not duplicate HTML per product. Verify two products, the promo boundary, a 375px layout, and the reduced-motion experience.
- Keep local startup straightforward; document env fields and commands. Prefer simple code over extra features. Show logs and model errors without printing keys.
- Write small changes and test failure cases. State what was not verified. Never publish or submit the repository without Karan's direction.
