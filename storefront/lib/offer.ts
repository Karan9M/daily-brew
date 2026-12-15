export type Offer = {
  message: string;
  startsAt: string;
  endsAt: string;
};

export function offerWindow(offer: Offer): [number, number] | null {
  const hasZone = /(?:Z|[+-]\d{2}:\d{2})$/;
  if (!hasZone.test(offer.startsAt) || !hasZone.test(offer.endsAt)) return null;
  const start = Date.parse(offer.startsAt);
  const end = Date.parse(offer.endsAt);
  return Number.isFinite(start) && Number.isFinite(end) && end > start ? [start, end] : null;
}

/** Dates use explicit offsets. The opening instant is included; the closing instant is not. */
export function isOfferActive(offer: Offer, now: number): boolean {
  const window = offerWindow(offer);
  return window !== null && now >= window[0] && now < window[1];
}

export function nextOfferBoundary(offer: Offer, now: number): number | null {
  const window = offerWindow(offer);
  if (!window) return null;
  if (now < window[0]) return window[0];
  return now < window[1] ? window[1] : null;
}
