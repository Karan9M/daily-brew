import { test } from "node:test";
import assert from "node:assert/strict";
import { isOfferActive, nextOfferBoundary } from "../lib/offer.ts";

const offer = {message: "Flat 15% off", startsAt: "2026-12-10T00:00:00+05:30", endsAt: "2027-01-01T00:00:00+05:30"};
const start = Date.parse(offer.startsAt);
const end = Date.parse(offer.endsAt);

test("offer is start-inclusive and end-exclusive in explicit IST", () => {
  assert.equal(start, Date.parse("2026-12-09T18:30:00Z"));
  assert.equal(isOfferActive(offer, start - 1), false);
  assert.equal(isOfferActive(offer, start), true);
  assert.equal(isOfferActive(offer, end - 1), true);
  assert.equal(isOfferActive(offer, end), false);
});

test("an already open tab learns the next change", () => {
  assert.equal(nextOfferBoundary(offer, start - 1), start);
  assert.equal(nextOfferBoundary(offer, start), end);
  assert.equal(nextOfferBoundary(offer, end), null);
});

test("invalid, reversed, or zone-less schedules fail closed", () => {
  for (const bad of [
    {...offer, endsAt: "not-a-date"},
    {...offer, endsAt: "2026-12-09T00:00:00+05:30"},
    {...offer, startsAt: "2026-12-10T00:00:00"},
  ]) {
    assert.equal(isOfferActive(bad, start), false);
    assert.equal(nextOfferBoundary(bad, start), null);
  }
});
