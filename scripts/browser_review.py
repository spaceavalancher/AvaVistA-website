#!/usr/bin/env python3
"""Exercise the built site in Chromium and WebKit and save review screenshots."""
import argparse
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright

from build_site import DOMAIN, OUT, ROOT, build

OUTPUT = ROOT / "review"
VIEWPORTS = (("desktop", 1440, 1000), ("tablet", 768, 1024), ("mobile", 390, 844))


def serve_build(route):
    # Fulfill requests for the real custom-domain URLs from disk, including the
    # fallback 404. This keeps local tests independent of DNS and TCP listeners.
    url = urlsplit(route.request.url)
    if f"{url.scheme}://{url.netloc}" != DOMAIN:
        route.abort()
        return
    target = (OUT / unquote(url.path).lstrip("/")).resolve()
    if target.is_dir():
        target /= "index.html"
    if target.is_relative_to(OUT) and target.is_file():
        route.fulfill(path=target)
    else:
        route.fulfill(path=OUT / "404.html", status=404)


def review(browser, name):
    routes = ["/" + path.relative_to(OUT).as_posix().removesuffix("index.html")
              for path in sorted(OUT.rglob("index.html"))]
    for label, width, height in VIEWPORTS:
        output = OUTPUT / name / label
        output.mkdir(parents=True, exist_ok=True)
        context = browser.new_context(viewport={"width": width, "height": height},
                                      has_touch=label != "desktop", service_workers="block")
        context.route("**/*", serve_build)
        page = context.new_page()
        failures = []
        external = []
        page.on("pageerror", lambda error: failures.append(str(error)))
        page.on("console", lambda message: failures.append(message.text) if message.type == "error" else None)
        page.on("requestfailed", lambda request: failures.append(request.url))
        page.on("request", lambda request: external.append(request.url) if not request.url.startswith(DOMAIN + "/") else None)
        for route in routes:
            page.goto(DOMAIN + route)
            assert page.locator("main h1").count() == 1, route
            assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"), (name, label, route)
            assert page.evaluate("""async () => {
                for (const image of document.images) {
                    image.loading = 'eager';
                    await image.decode();
                    if (image.naturalWidth < image.getBoundingClientRect().width) return false;
                }
                return true;
            }"""), (name, label, route)
            if route == "/":
                side_by_side = page.evaluate("""() => {
                    const image = document.querySelector('.hero-image').getBoundingClientRect();
                    const text = document.querySelector('.hero-copy').getBoundingClientRect();
                    return image.left >= text.right;
                }""")
                assert side_by_side == (label != "mobile"), (name, label)
            slug = route.strip("/").replace("/", "-") or "home"
            page.screenshot(path=output / f"{slug}.png", full_page=True)
        assert not external, (name, label, external)
        for route, video, title in (
            ("/", "Ii5J_jdqnYg", "Episode 00 — Overview"),
            ("/tutorials/overview/", "Ii5J_jdqnYg", "Episode 00 — Overview"),
            ("/tutorials/getting-started/", "UKweSyai91Q", "Episode 01 — Getting Started"),
        ):
            page.goto(DOMAIN + route)
            page.wait_for_load_state("networkidle")
            assert page.locator("iframe").count() == 0
            button = page.get_by_role("button", name=f"Play {title}; connects to YouTube")
            before = button.bounding_box()
            context.route("https://www.youtube-nocookie.com/embed/**",
                          lambda route: route.fulfill(status=200, content_type="text/html", body="<title>Video test</title>"))
            button.focus()
            assert button.evaluate("(element) => element.matches(':focus-visible')")
            with page.expect_response(f"https://www.youtube-nocookie.com/embed/{video}?autoplay=1"):
                page.keyboard.press("Enter")
            iframe = page.locator("iframe")
            assert iframe.count() == 1 and iframe.get_attribute("title") == title
            assert iframe.get_attribute("src") == f"https://www.youtube-nocookie.com/embed/{video}?autoplay=1"
            assert iframe.get_attribute("allowfullscreen") is not None
            assert "picture-in-picture" in iframe.get_attribute("allow")
            after = iframe.bounding_box()
            assert abs(before["width"] - after["width"]) < 1 and abs(before["height"] - after["height"]) < 1
            context.unroute("https://www.youtube-nocookie.com/embed/**")
        page.goto(DOMAIN + "/tutorials/overview/")
        page.wait_for_load_state("networkidle")
        page.get_by_role("link", name="Next: Episode 01 — Getting Started →").click()
        assert page.url == DOMAIN + "/tutorials/getting-started/"
        page.wait_for_load_state("networkidle")
        page.get_by_role("link", name="Previous: Episode 00 — Overview →").click()
        assert page.url == DOMAIN + "/tutorials/overview/"
        page.wait_for_load_state("networkidle")
        page.get_by_role("link", name="← Back to tutorials").click()
        assert page.url == DOMAIN + "/tutorials/"
        page.wait_for_load_state("networkidle")
        page.goto(DOMAIN + "/")
        # macOS WebKit uses Option-Tab to include links in keyboard traversal.
        page.keyboard.press("Alt+Tab" if name == "webkit" else "Tab")
        assert page.evaluate("document.activeElement.textContent.trim()") == "Skip to content"
        page.keyboard.press("Enter")
        assert page.evaluate("document.activeElement.id") == "main"
        page.get_by_role("navigation", name="Main navigation").get_by_role("link", name="Downloads").click()
        assert page.url == DOMAIN + "/download/"
        assert page.locator("nav [aria-current=page]").inner_text() == "Downloads"
        if page.locator(".package summary").count():
            disclosure = page.locator(".package summary").first
            disclosure.focus()
            page.keyboard.press("Enter")
            assert page.locator(".package details[open]").count() == 1
        assert not failures, (name, label, failures)
        assert page.goto(DOMAIN + "/missing-page/").status == 404
        assert page.get_by_role("heading", name="Page not found").is_visible()
        context.close()
        no_js = browser.new_context(viewport={"width": width, "height": height}, java_script_enabled=False)
        no_js.route("**/*", serve_build)
        fallback = no_js.new_page()
        fallback.goto(DOMAIN + "/tutorials/overview/")
        assert fallback.get_by_role("link", name="Watch on YouTube ↗").is_visible()
        assert fallback.locator("iframe").count() == 0
        assert not fallback.locator(".video-preview").is_visible()
        no_js.close()
        print(f"{name} {label}: {len(routes)} routes reviewed and captured")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", choices=("chromium", "webkit"), action="append")
    args = parser.parse_args()
    build()
    with sync_playwright() as playwright:
        for name in args.browser or ("chromium", "webkit"):
            browser = getattr(playwright, name).launch()
            try:
                review(browser, name)
            finally:
                browser.close()
