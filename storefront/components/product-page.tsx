import Link from "next/link";
import offer from "@/data/offer.json";
import { products, rupees, type Product } from "@/lib/products";
import { OfferBanner } from "@/components/offer-banner";
import { JuiceFaq } from "./juice-faq";

const photos = {
  classic: {hero: "/juice-v2/ref-0.jpg", portrait: "/juice-v2/ref-3.jpg", thumb: "/juice-v2/ref-2.jpg"},
  hazelnut: {hero: "/juice-v2/hazelnut-hero.webp", portrait: "/juice-v2/hazelnut-portrait.webp", thumb: "/juice-v2/ref-1.jpg"},
};

export function ProductPage({product}: {product: Product}) {
  const classic = product.slug === "classic";
  const art = classic ? photos.classic : photos.hazelnut;
  const pack = product.pack.replace(" x ", " × ").replace(" pack", " bottles");
  const ordered = [...products].reverse();
  return <>
    <OfferBanner offer={offer} />
    <header className="site-header" id="top">
      <Link href="/" className="wordmark">Daily Brew</Link>
      <a href="#why-daily-brew" className="header-menu-btn">Menu +</a>
      <div className="header-utils">
        <a href="#flavours" className="util-btn" aria-label="Find a flavour">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" aria-hidden="true">
            <circle cx="11" cy="11" r="7" /><line x1="20" y1="20" x2="16.2" y2="16.2" />
          </svg>
        </a>
        <a href="#reviews" className="util-btn" aria-label="Read product reviews">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" aria-hidden="true">
            <circle cx="12" cy="8" r="4" /><path d="M5 20a7 7 0 0 1 14 0" />
          </svg>
        </a>
      </div>
    </header>
    <main data-slot="product-page">
      <section className="hero" aria-label="Product photograph">
        <img className="hero__img" src={art.hero} alt={`Daily Brew ${product.shortName} Cold Brew pack on a warm studio tabletop`} width={1536} height={708} fetchPriority="high" />
      </section>
      <section className="purchase" aria-label="Product details">
        <div className="product-header">
          <div className="title-wrap"><h1 className="product-title">{product.heading}</h1></div>
          <div className="price-group" aria-live="polite">
            <span className="price-current">{rupees.format(product.price)}</span>
            <span className="price-mrp">{rupees.format(product.mrp)}</span><span className="price-label">MRP</span>
          </div>
        </div>
        <div className="pack-meta"><span>{pack}</span><span className="pack-meta__tax">Incl. all taxes</span></div>
        <p className="product-desc">{product.description}</p>
        <nav className="flavor-switcher" id="flavours" data-active={product.slug} aria-label="Products">
          <div className="switcher-indicator" aria-hidden="true" />
          {ordered.map(entry => <Link key={entry.slug} href={`/${entry.slug}`} scroll={false} className="flavor-option"
            aria-current={entry.slug === product.slug ? "page" : undefined}>
            <img className="flavor-thumb" src={(entry.slug === "classic" ? photos.classic : photos.hazelnut).thumb} alt="" width={48} height={48} />
            <span className="flavor-info"><span className="flavor-name-row">
              <span className="flavor-name">{entry.shortName}</span><span className="flavor-price-hint">{rupees.format(entry.price)}</span>
            </span><span className="flavor-reviews">Recent Reviews ({entry.reviews.length})</span></span>
          </Link>)}
        </nav>
      </section>
      <div className="editorial">
        <section className="editorial-section" id="why-daily-brew" aria-labelledby="heading-why">
          <h2 className="section-heading" id="heading-why">Why Daily Brew?</h2><div className="section-rule" />
          <p className="section-body">Cold brew made for the days you don’t have time to brew. Chill a bottle and pour it straight over ice.</p>
          <div className="benefits-grid">{product.benefits.map(item => <div className="benefit-item" key={item}>{item}</div>)}</div>
          <div className="portrait-wrap">
            <img className="portrait-img" src={art.portrait} alt={`Upright studio portrait of the Daily Brew ${product.shortName} pack`} loading="lazy" width={1024} height={1176} />
          </div>
        </section>
        <section className="editorial-section" id="ingredients" aria-labelledby="heading-ingredients">
          <h2 className="section-heading" id="heading-ingredients">Ingredients</h2><div className="section-rule" />
          <p className="section-body">{product.ingredients}</p>
        </section>
        <section className="editorial-section" id="how-to-serve" aria-labelledby="heading-serve">
          <h2 className="section-heading" id="heading-serve">How to serve</h2><div className="section-rule" />
          <p className="section-body">{product.serve}</p>
        </section>
        <section className="editorial-section editorial-section--faqs" id="faqs" aria-labelledby="heading-faqs">
          <h2 className="section-heading" id="heading-faqs">FAQs</h2><div className="section-rule" />
          <JuiceFaq key={product.slug} faqs={product.faqs} defaultOpen={classic ? product.faqs[2]?.question : undefined} />
        </section>
        <section className="editorial-section" id="reviews" aria-labelledby="heading-reviews">
          <h2 className="section-heading" id="heading-reviews">Reviews</h2><div className="section-rule" />
          <p className="reviews-note">Illustrative demo reviews (not verified purchases).</p>
          <div className="reviews-list">{product.reviews.map(review => <article className="review-item" key={review.author}>
            <div className="review-meta"><span className="review-author">{review.author}</span><span className="review-rating">{review.rating}/5</span></div>
            <p className="review-quote">“{review.text}”</p>
          </article>)}</div>
        </section>
      </div>
    </main>
    <footer className="site-footer">
      <div className="newsletter-block">
        <p className="newsletter-heading">Explore the six-packs</p>
        <a className="newsletter-input" href="#flavours">Compare Classic and Hazelnut ↑</a>
      </div>
      <div className="footer-wordmark">Daily Brew</div>
      <nav className="footer-links" aria-label="Footer navigation">
        <div className="footer-link-row"><a className="footer-link" href="#why-daily-brew">About</a><a className="footer-link" href="#faqs">FAQs</a><a className="footer-link" href="#reviews">Reviews</a></div>
      </nav>
      <p className="footer-legal">Fictional storefront for the Daily Brew take-home. © 2026</p>
    </footer>
  </>;
}
