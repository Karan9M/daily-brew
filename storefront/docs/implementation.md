# Storefront implementation notes

- `data/classic.json` and `data/hazelnut.json` contain copy, prices, reviews, FAQs, and product-specific details. Both routes render the same `ProductPage`. Product navigation reads display names and routes from the catalog. Reviews are clearly illustrative.
- `data/offer.json` is the only promotion configuration. Use ISO 8601 timestamps with explicit offsets. The offer is active on [start, end). The client schedules the next boundary and rechecks on tab visibility changes; malformed or reversed windows fail closed. No cart, coupon redemption, payment, or live store is simulated.
- The local accordion follows the [shadcn/ui accordion](https://ui.shadcn.com/docs/components/accordion) composition pattern over Radix. Tailwind CSS supplies base utilities; the storefront pairs warm paper, espresso ink, an oxblood accent and editorial serif headings. Useful surface hooks are `data-slot="product-page"`, `data-slot="offer-banner"`, and shadcn-style accordion slots.
- [Emil Kowalski’s Animate skill](https://github.com/emilkowalski/skills/tree/main/skills/animate): the offer uses a short opacity change to explain an appearing/disappearing state, not a decorative loop. FAQ controls do not add animation to keyboard input.
- [Jakub Krehel’s Better Motion](https://github.com/jakubkrehel/skills/tree/main/skills/better-motion), [Better Accessibility](https://github.com/jakubkrehel/skills/tree/main/skills/better-accessibility), and [Viewport Audit](https://github.com/jakubkrehel/skills/tree/main/skills/viewport-audit): respect reduced motion, preserve a visible static indication of state, and check both products at a narrow viewport.
- If releasing to a live storefront, preview in an unpublished theme or preview deployment, verify both products and date boundaries with a copied config, confirm prices and all displayed product claims with the merchant, and retain the previous release for immediate rollback. This repo does not deploy to Shopify.

## Run and verify

Use Node 22+. From `storefront/`:

```sh
npm ci
npm test
npm run dev
```

Open `http://localhost:3000`, `/classic`, or `/hazelnut`. The development app requires no API key. Use `npm run build` for a production build. The optional browser smoke test needs Python Playwright and Chromium; run `npm run start -- --port 3077` and, in a second terminal, `python tests/browser_smoke.py`. Set `CHROMIUM` if your Chromium executable is elsewhere.
