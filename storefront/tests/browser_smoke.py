"""Smoke the real production app in system Chromium. Requires Python Playwright."""
from datetime import datetime, timezone
import os

from playwright.sync_api import expect, sync_playwright

base = os.environ.get("STOREFRONT_URL", "http://127.0.0.1:3077")


def offer_case(browser, time, visible):
    ctx = browser.new_context(reduced_motion="reduce")
    page = ctx.new_page()
    page.clock.install(time=time)
    page.goto(f"{base}/classic", wait_until="networkidle")
    banner = page.get_by_text("Flat 15% off with code BREW15")
    if visible:
        expect(banner).to_be_visible()
    else:
        expect(banner).to_have_count(0)
    ctx.close()


with sync_playwright() as p:
    browser = p.chromium.launch(
        executable_path=os.environ.get("CHROMIUM", "/usr/bin/chromium"),
        args=["--no-sandbox", "--disable-dev-shm-usage"],
    )
    page = browser.new_page(viewport={"width": 375, "height": 812}, reduced_motion="reduce")
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    response = page.goto(base, wait_until="networkidle")
    assert response and response.ok
    expect(page.get_by_role("heading", level=1)).to_have_text("Classic Cold Brew")
    expect(page.locator(".price-current")).to_have_text("₹540")
    expect(page.get_by_role("img", name="Daily Brew Classic Cold Brew pack on a warm studio tabletop")).to_be_visible()
    page.wait_for_function("document.querySelector('.hero__img')?.naturalWidth > 0")
    expect(page.get_by_text("₹600", exact=True)).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth")
    faq = page.get_by_role("button", name="Does it contain added sugar?")
    faq.focus()
    faq.press("Enter")
    expect(faq).to_have_attribute("aria-expanded", "true")
    expect(page.get_by_text("No. Classic Cold Brew has no added sugar.")).to_be_visible()
    faq.press("Enter")
    expect(faq).to_have_attribute("aria-expanded", "false")
    selector = page.get_by_role("navigation", name="Products").get_by_role("link", name="Hazelnut")
    selector.scroll_into_view_if_needed()
    scroll_before = page.evaluate("window.scrollY")
    origin_before = page.evaluate("performance.timeOrigin")
    selector.click()
    expect(page.get_by_role("heading", level=1)).to_have_text("Hazelnut Cold Brew")
    assert abs(page.evaluate("window.scrollY") - scroll_before) <= 8
    assert page.evaluate("performance.timeOrigin") == origin_before
    assert page.locator(".hero__img").get_attribute("src") == "/juice-v2/hazelnut-hero.webp"
    page.locator(".portrait-img").scroll_into_view_if_needed()
    page.wait_for_function("document.querySelector('.portrait-img')?.naturalWidth > 0")
    assert page.locator(".portrait-img").get_attribute("src") == "/juice-v2/hazelnut-portrait.webp"
    expect(page.locator(".price-current")).to_have_text("₹570")
    expect(page.get_by_role("img", name="Daily Brew Hazelnut Cold Brew pack on a warm studio tabletop").first).to_be_visible()
    page.wait_for_function("document.querySelector('.hero__img')?.naturalWidth > 0")
    expect(page.get_by_role("navigation", name="Products").get_by_role("link", name="Hazelnut")).to_have_attribute("aria-current", "page")
    assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth")
    response = page.goto(f"{base}/not-in-catalogue", wait_until="networkidle")
    assert response and response.status == 404
    assert not errors, errors
    page.close()
    for width in (375, 1440):
        page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
        page.goto(f"{base}/classic", wait_until="networkidle")
        assert page.evaluate("document.documentElement.scrollWidth === window.innerWidth")
        assert page.locator(".hero__img").evaluate("(el) => getComputedStyle(el).animationName") == "none"
        page.screenshot(path=os.path.join(os.environ.get("JUICE_SCREENSHOT_DIR", "."), f"daily-brew-juice-{width}.png"), full_page=True)
        page.close()

    page = browser.new_page(reduced_motion="reduce")
    page.clock.install(time=datetime(2026, 12, 10, tzinfo=timezone.utc))
    page.goto(f"{base}/classic", wait_until="networkidle")
    page.get_by_role("button", name="Dismiss offer").click()
    expect(page.get_by_text("Flat 15% off with code BREW15")).to_have_count(0)
    page.close()
    offer_case(browser, datetime(2026, 12, 8, tzinfo=timezone.utc), False)
    offer_case(browser, datetime(2026, 12, 10, tzinfo=timezone.utc), True)
    offer_case(browser, datetime(2027, 1, 2, tzinfo=timezone.utc), False)

    context = browser.new_context(reduced_motion="reduce")
    page = context.new_page()
    page.clock.install(time=datetime(2026, 12, 31, 18, 29, 50, tzinfo=timezone.utc))
    page.goto(f"{base}/classic", wait_until="networkidle")
    banner = page.get_by_text("Flat 15% off with code BREW15")
    expect(banner).to_be_visible()
    page.clock.fast_forward(15_000)
    expect(banner).to_have_count(0)
    context.close()
    print("Chromium passed: both 375px products with loaded imagery, keyboard FAQ, route/404, and all offer states including expiry without reload.")
