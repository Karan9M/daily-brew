"use client";

import { useEffect, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";
import { isOfferActive, nextOfferBoundary, type Offer } from "@/lib/offer";

export function OfferBanner({offer}: {offer: Offer}) {
  const [active, setActive] = useState(false);
  const [dismissed, dismiss] = useState(false);
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    function update() {
      if (timer !== undefined) clearTimeout(timer);
      const now = Date.now();
      setActive(isOfferActive(offer, now));
      const next = nextOfferBoundary(offer, now);
      // Recheck daily at most when the boundary is far away; JS timers have a max delay.
      if (next !== null) timer = setTimeout(update, Math.min(next - now, 86_400_000));
    }
    update();
    document.addEventListener("visibilitychange", update);
    return () => {
      if (timer !== undefined) clearTimeout(timer);
      document.removeEventListener("visibilitychange", update);
    };
  }, [offer]);

  return <aside aria-label="Current promotion" data-slot="offer-banner" aria-live="polite">
    <AnimatePresence initial={false}>
      {active && !dismissed && <motion.div
        key="offer"
        initial={reduceMotion ? false : {opacity: 0}}
        animate={{opacity: 1}}
        exit={{opacity: 0}}
        transition={{duration: reduceMotion ? 0 : 0.15, ease: [0.19, 1, 0.22, 1]}}
        className="offer-strip"
      >
        <span>{offer.message}</span>
        <button type="button" className="offer-strip__close" aria-label="Dismiss offer" onClick={() => dismiss(true)}>
          <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="1.75" strokeLinecap="round" aria-hidden="true">
            <path d="m6 6 12 12M18 6 6 18" />
          </svg>
        </button>
      </motion.div>}
    </AnimatePresence>
  </aside>;
}
