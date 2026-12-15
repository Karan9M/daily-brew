import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const read = (file: string) => JSON.parse(readFileSync(new URL(`../data/${file}.json`, import.meta.url), "utf-8"));
test("two product files provide complete, distinct catalogue content", () => {
  const classic = read("classic");
  const hazelnut = read("hazelnut");
  assert.equal(classic.price, 540);
  assert.equal(classic.mrp, 600);
  assert.equal(classic.pack, "200 ml × 6 pack");
  assert.notEqual(classic.slug, hazelnut.slug);
  assert.notEqual(classic.ingredients, hazelnut.ingredients);
  for (const item of [classic, hazelnut]) {
    assert.equal(item.benefits.length, 3);
    assert.equal(item.faqs.length, 4);
    assert.ok(item.reviews.length > 0);
    assert.ok(item.serve && item.ingredients);
  }
});
