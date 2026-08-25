# ==========================================
# INTEXUS - Website Scraper
# ==========================================

from playwright.sync_api import (
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError,
)

from urllib.parse import (
    urlparse,
    urljoin,
)


# ==========================================
# CONFIGURATION
# ==========================================

USER_AGENT = (
    "INTEXUS-KnowledgeBot/1.0 "
    "(Educational Knowledge Base)"
)

PAGE_TIMEOUT = 60000

# Short stabilization time after page load.
WAIT_AFTER_LOAD = 2000


# ==========================================
# URL VALIDATION
# ==========================================

def validate_url(url: str) -> None:
    """
    Validate that the URL uses HTTP or HTTPS.
    """

    parsed = urlparse(url)

    if parsed.scheme not in ("http", "https"):
        raise ValueError(
            "Only HTTP and HTTPS URLs are allowed."
        )

    if not parsed.netloc:
        raise ValueError(
            "Invalid URL."
        )


# ==========================================
# INTERNAL LINK EXTRACTION
# ==========================================

def extract_internal_links(
    page,
    base_url: str
) -> list[str]:
    """
    Extract internal HTTP/HTTPS links
    from the webpage.
    """

    parsed_base = urlparse(base_url)

    base_hostname = (
        parsed_base.hostname or ""
    ).lower()

    if base_hostname.startswith("www."):
        base_hostname = base_hostname[4:]

    links = set()

    try:

        anchors = page.locator("a").all()

        for anchor in anchors:

            try:

                href = anchor.get_attribute(
                    "href"
                )

                if not href:
                    continue

                href = href.strip()

                if not href:
                    continue

                # Ignore non-page links.
                if href.startswith(
                    (
                        "#",
                        "mailto:",
                        "tel:",
                        "javascript:",
                        "data:",
                    )
                ):
                    continue

                absolute_url = urljoin(
                    base_url,
                    href
                )

                parsed_url = urlparse(
                    absolute_url
                )

                if parsed_url.scheme not in (
                    "http",
                    "https",
                ):
                    continue

                hostname = (
                    parsed_url.hostname or ""
                ).lower()

                if hostname.startswith("www."):
                    hostname = hostname[4:]

                # Only keep same-domain URLs.
                if hostname != base_hostname:
                    continue

                # Remove URL fragment.
                clean_url = (
                    f"{parsed_url.scheme}://"
                    f"{parsed_url.netloc}"
                    f"{parsed_url.path}"
                )

                if parsed_url.query:
                    clean_url += (
                        "?"
                        + parsed_url.query
                    )

                links.add(
                    clean_url
                )

            except Exception:
                continue

    except Exception as e:

        print(
            "Warning: Could not extract links:",
            e
        )

    return sorted(links)


# ==========================================
# TEXT CLEANING
# ==========================================

def clean_page_text(
    text: str
) -> str:
    """
    Clean extracted webpage text.

    Removes:
        - empty lines
        - excessive spaces
        - duplicate consecutive lines

    Preserves:
        - meaningful headings
        - paragraphs
        - sentences
        - content structure
    """

    if not text:
        return ""

    lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        # Normalize whitespace.
        line = " ".join(
            line.split()
        )

        if not line:
            continue

        # Prevent immediate duplicate lines.
        if lines and line == lines[-1]:
            continue

        lines.append(line)

    return "\n".join(lines)


# ==========================================
# SCRAPE ONE PAGE
# ==========================================

def scrape_page(
    url: str
) -> dict:
    """
    Scrape one JavaScript-rendered webpage.

    Returns:

        url
        title
        text
        links
        status_code
        error
    """

    browser = None
    context = None

    try:

        # ------------------------------------------
        # Validate URL
        # ------------------------------------------

        validate_url(url)

        print(
            "Starting Chromium..."
        )

        with sync_playwright() as p:

            # --------------------------------------
            # Launch browser
            # --------------------------------------

            browser = p.chromium.launch(
                headless=True
            )

            # --------------------------------------
            # Browser context
            # --------------------------------------

            context = browser.new_context(
                user_agent=USER_AGENT,

                viewport={
                    "width": 1440,
                    "height": 900,
                },

                ignore_https_errors=False,
            )

            page = context.new_page()

            # --------------------------------------
            # Open webpage
            # --------------------------------------

            print(
                "Opening webpage..."
            )

            response = page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=PAGE_TIMEOUT,
            )

            status_code = (
                response.status
                if response
                else None
            )

            print(
                "HTTP status:",
                status_code
            )

            # --------------------------------------
            # Allow JavaScript rendering
            # --------------------------------------

            page.wait_for_timeout(
                WAIT_AFTER_LOAD
            )

            # --------------------------------------
            # Wait for network activity
            # --------------------------------------

            try:

                page.wait_for_load_state(
                    "networkidle",
                    timeout=10000,
                )

            except PlaywrightTimeoutError:

                print(
                    "Warning: networkidle timeout. "
                    "Using available content."
                )

            # --------------------------------------
            # Get title
            # --------------------------------------

            print(
                "Getting webpage title..."
            )

            title = page.title() or ""

            # --------------------------------------
            # Remove non-content HTML
            # --------------------------------------

            print(
                "Removing navigation, footer "
                "and unnecessary HTML..."
            )

            page.evaluate(
                """
                () => {

                    const selectors = [

                        // --------------------------------
                        // JavaScript / styling
                        // --------------------------------

                        'script',
                        'style',
                        'noscript',
                        'iframe',
                        'svg',
                        'canvas',
                        'template',

                        // --------------------------------
                        // Website navigation
                        // --------------------------------

                        'header',
                        'nav',

                        '[role="navigation"]',
                        '[role="banner"]',

                        // --------------------------------
                        // Footer
                        // --------------------------------

                        'footer',
                        '[role="contentinfo"]',

                        // --------------------------------
                        // Common popup / overlay elements
                        // --------------------------------

                        '[aria-modal="true"]',
                        '.modal',
                        '.modal-backdrop',
                        '.cookie-banner',
                        '.cookie-consent',
                        '.cookie-notice',

                        // --------------------------------
                        // Common menu elements
                        // --------------------------------

                        '.navbar',
                        '.navigation',
                        '.nav-menu',
                        '.menu',
                        '.mobile-menu',

                        // --------------------------------
                        // Social/share widgets
                        // --------------------------------

                        '.social-share',
                        '.share-buttons'
                    ];


                    selectors.forEach(
                        selector => {

                            document
                                .querySelectorAll(
                                    selector
                                )
                                .forEach(
                                    element => {
                                        element.remove();
                                    }
                                );

                        }
                    );
                }
                """
            )

            # --------------------------------------
            # Extract internal links AFTER cleanup
            # --------------------------------------

            print(
                "Extracting internal links..."
            )

            links = extract_internal_links(
                page,
                url
            )

            print(
                "Links found:",
                len(links)
            )

            # --------------------------------------
            # Extract main webpage content
            # --------------------------------------

            print(
                "Extracting main webpage content..."
            )

            # First try common main-content elements.
            main_locator = page.locator(
                "main"
            )

            if main_locator.count() > 0:

                try:

                    text = main_locator.first.inner_text(
                        timeout=10000
                    )

                except Exception:

                    print(
                        "Warning: Could not extract "
                        "<main>. Falling back to body."
                    )

                    body = page.locator(
                        "body"
                    )

                    text = body.inner_text(
                        timeout=10000
                    )

            else:

                # ----------------------------------
                # Fallback to body
                # ----------------------------------

                body = page.locator(
                    "body"
                )

                text = body.inner_text(
                    timeout=10000
                )

            # --------------------------------------
            # Clean final text
            # --------------------------------------

            clean_text = clean_page_text(
                text
            )

            # --------------------------------------
            # Build result
            # --------------------------------------

            result = {

                "url": url,

                "title": title.strip(),

                "text": clean_text,

                "links": links,

                "status_code": status_code,

                "error": None,
            }

            # --------------------------------------
            # Success information
            # --------------------------------------

            print(
                "Scraping completed successfully!"
            )

            print(
                "Title:",
                result["title"]
            )

            print(
                "Characters:",
                len(result["text"])
            )

            return result

    # ==========================================
    # TIMEOUT ERROR
    # ==========================================

    except PlaywrightTimeoutError as e:

        return {

            "url": url,

            "title": "",

            "text": "",

            "links": [],

            "status_code": None,

            "error": (
                "Page loading timeout: "
                + str(e)
            ),
        }

    # ==========================================
    # GENERAL ERROR
    # ==========================================

    except Exception as e:

        return {

            "url": url,

            "title": "",

            "text": "",

            "links": [],

            "status_code": None,

            "error": (
                "Scraper error: "
                + str(e)
            ),
        }

    # ==========================================
    # CLEANUP
    # ==========================================

    finally:

        try:

            if context:
                context.close()

        except Exception:
            pass

        try:

            if browser:
                browser.close()

        except Exception:
            pass


# ==========================================
# DIRECT SCRAPER TEST
# ==========================================

if __name__ == "__main__":

    test_url = (
        "https://itnexus.org/"
    )

    result = scrape_page(
        test_url
    )

    print(
        "\n" + "=" * 60
    )

    print(
        "SCRAPER TEST RESULT"
    )

    print(
        "=" * 60
    )

    print(
        "\nURL:",
        result["url"]
    )

    print(
        "\nTitle:",
        result["title"]
    )

    print(
        "\nStatus:",
        result["status_code"]
    )

    print(
        "\nCharacters:",
        len(result["text"])
    )

    print(
        "\nError:",
        result["error"]
    )

    print(
        "\nText preview:"
    )

    print(
        result["text"][:3000]
    )

    print(
        "\nLinks found:",
        len(result["links"])
    )

    for link in result["links"][:30]:

        print(
            "-",
            link
        )