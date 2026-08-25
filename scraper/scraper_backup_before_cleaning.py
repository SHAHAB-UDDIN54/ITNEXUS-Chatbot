from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from urllib.parse import urlparse, urljoin


USER_AGENT = (
    "INTEXUS-KnowledgeBot/1.0 "
    "(Educational Knowledge Base)"
)

PAGE_TIMEOUT = 60000

# Short stabilization time instead of the old 15-second wait.
WAIT_AFTER_LOAD = 2000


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


def extract_internal_links(
    page,
    base_url: str
) -> list[str]:
    """
    Extract internal HTTP/HTTPS links from the page.

    URL normalization and domain filtering are primarily
    handled by the crawler.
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

                if hostname != base_hostname:
                    continue

                # Keep URL without fragment.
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


def clean_page_text(
    text: str
) -> str:
    """
    Clean extracted page text.
    """

    if not text:
        return ""

    lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        # Remove excessive whitespace.
        line = " ".join(
            line.split()
        )

        if line:
            lines.append(line)

    return "\n".join(lines)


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

        validate_url(url)

        print(
            "Starting Chromium..."
        )

        with sync_playwright() as p:

            browser = p.chromium.launch(
                headless=True
            )

            context = browser.new_context(
                user_agent=USER_AGENT,
                viewport={
                    "width": 1440,
                    "height": 900,
                },
                ignore_https_errors=False,
            )

            page = context.new_page()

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

            # Allow JavaScript to finish rendering.
            page.wait_for_timeout(
                WAIT_AFTER_LOAD
            )

            # Try to allow pending network activity.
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

            print(
                "Getting webpage title..."
            )

            title = page.title() or ""

            print(
                "Removing unnecessary HTML..."
            )

            page.evaluate(
                """
                () => {
                    const selectors = [
                        'script',
                        'style',
                        'noscript',
                        'iframe',
                        'svg',
                        'canvas',
                        'template'
                    ];

                    selectors.forEach(selector => {
                        document
                            .querySelectorAll(selector)
                            .forEach(element => {
                                element.remove();
                            });
                    });
                }
                """
            )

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

            print(
                "Extracting webpage text..."
            )

            body = page.locator(
                "body"
            )

            text = body.inner_text(
                timeout=10000
            )

            clean_text = clean_page_text(
                text
            )

            result = {
                "url": url,
                "title": title.strip(),
                "text": clean_text,
                "links": links,
                "status_code": status_code,
                "error": None,
            }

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
        result["text"][:2000]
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