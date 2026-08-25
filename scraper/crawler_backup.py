from collections import deque
from urllib.parse import urljoin, urlparse, urlunparse
from urllib.robotparser import RobotFileParser
import re
import requests

from scraper.scraper import scrape_page


DEFAULT_MAX_PAGES = 1000

USER_AGENT = (
    "INTEXUS-KnowledgeBot/1.0 "
    "(Educational Knowledge Base)"
)

REQUEST_TIMEOUT = 30

SKIP_PATH_PREFIXES = (
    "/admin/",
    "/api/",
)

SKIP_EXTENSIONS = (
    ".jpg",
    ".jpeg",
    ".png",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".css",
    ".js",
    ".json",
    ".xml",
    ".zip",
    ".rar",
    ".7z",
    ".mp3",
    ".mp4",
    ".avi",
    ".mov",
    ".webm",
    ".exe",
    ".dmg",
    ".iso",
)


def normalize_url(url: str) -> str:
    """
    Normalize a URL so that equivalent URLs are treated
    as the same page.

    Examples:

        https://itnexus.org/about/
        https://itnexus.org/about

    become:

        https://itnexus.org/about
    """

    if not url:
        return ""

    url = url.strip()

    parsed = urlparse(url)

    if parsed.scheme.lower() not in ("http", "https"):
        return ""

    if not parsed.netloc:
        return ""

    scheme = "https"

    hostname = parsed.hostname

    if not hostname:
        return ""

    hostname = hostname.lower()

    # Treat www.itnexus.org and itnexus.org as the same domain.
    if hostname.startswith("www."):
        hostname = hostname[4:]

    # Remove default ports.
    netloc = hostname

    path = parsed.path or "/"

    # Normalize duplicate slashes.
    path = re.sub(r"/+", "/", path)

    # Remove trailing slash except for homepage.
    if path != "/":
        path = path.rstrip("/")

    # Fragments are never useful for page crawling.
    fragment = ""

    # Query parameters are deliberately removed.
    #
    # This prevents crawling huge numbers of URLs such as:
    #
    # /page?id=1
    # /page?id=2
    # /page?ref=facebook
    #
    # If the website later proves to use meaningful query-based
    # pages, this can be changed.
    query = ""

    return urlunparse(
        (
            scheme,
            netloc,
            path,
            "",
            query,
            fragment,
        )
    )


def get_domain(url: str) -> str:
    """
    Return normalized hostname.
    """

    parsed = urlparse(url)

    hostname = parsed.hostname or ""

    hostname = hostname.lower()

    if hostname.startswith("www."):
        hostname = hostname[4:]

    return hostname


def is_same_domain(
    base_url: str,
    url: str,
) -> bool:
    """
    Check whether URL belongs to the same website domain.
    """

    return get_domain(base_url) == get_domain(url)


def should_skip_url(url: str) -> bool:
    """
    Decide whether a URL should not be crawled.
    """

    normalized = normalize_url(url)

    if not normalized:
        return True

    parsed = urlparse(normalized)

    path = parsed.path.lower()

    # Skip protected/backend areas.
    for prefix in SKIP_PATH_PREFIXES:
        if path.startswith(prefix):
            return True

    # Skip non-HTML/static resources.
    for extension in SKIP_EXTENSIONS:
        if path.endswith(extension):
            return True

    return False


def get_robots_parser(base_url: str):
    """
    Load robots.txt once for the entire crawl.
    """

    parsed = urlparse(base_url)

    robots_url = (
        f"https://{parsed.hostname}/robots.txt"
    )

    parser = RobotFileParser()

    parser.set_url(robots_url)

    try:
        parser.read()

        print(
            f"robots.txt loaded: {robots_url}"
        )

        return parser

    except Exception as e:

        print(
            "Warning: Could not read robots.txt:"
            f" {e}"
        )

        # If robots.txt cannot be read, we don't
        # automatically block the entire crawl.
        return None


def extract_sitemap_urls_from_robots(
    base_url: str,
) -> list[str]:
    """
    Read robots.txt manually and extract Sitemap entries.
    """

    parsed = urlparse(base_url)

    robots_url = (
        f"https://{parsed.hostname}/robots.txt"
    )

    try:

        response = requests.get(
            robots_url,
            headers={
                "User-Agent": USER_AGENT
            },
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        sitemap_urls = []

        for line in response.text.splitlines():

            line = line.strip()

            if not line:
                continue

            if line.lower().startswith("sitemap:"):

                sitemap_url = (
                    line.split(
                        ":",
                        1
                    )[1].strip()
                )

                if sitemap_url:
                    sitemap_urls.append(
                        sitemap_url
                    )

        return sitemap_urls

    except Exception as e:

        print(
            "Warning: Could not extract "
            f"sitemap from robots.txt: {e}"
        )

        return []


def parse_sitemap_content(
    content: str,
) -> list[str]:
    """
    Extract <loc> URLs from sitemap XML.

    Regex is intentionally used as a fallback because
    a malformed sitemap should not completely stop
    website crawling.
    """

    if not content:
        return []

    urls = []

    # Standard sitemap <loc> extraction.
    matches = re.findall(
        r"<loc>\s*(.*?)\s*</loc>",
        content,
        flags=re.IGNORECASE | re.DOTALL,
    )

    for value in matches:

        value = value.strip()

        if value:
            urls.append(value)

    return urls


def fetch_sitemap(
    sitemap_url: str,
) -> list[str]:
    """
    Fetch one sitemap and return URLs found inside it.

    Supports both:

    1. urlset
    2. sitemapindex
    """

    print(
        f"\nReading sitemap: {sitemap_url}"
    )

    try:

        response = requests.get(
            sitemap_url,
            headers={
                "User-Agent": USER_AGENT
            },
            timeout=REQUEST_TIMEOUT,
        )

        response.raise_for_status()

        content = response.text

        locs = parse_sitemap_content(
            content
        )

        if not locs:

            print(
                "No <loc> URLs found in sitemap."
            )

            return []

        print(
            f"URLs found in sitemap: {len(locs)}"
        )

        return locs

    except Exception as e:

        print(
            f"Sitemap request failed: {e}"
        )

        return []


def discover_sitemap_urls(
    base_url: str,
) -> list[str]:
    """
    Discover sitemap URLs from:

    1. robots.txt
    2. common sitemap locations
    """

    sitemap_sources = []

    # First: robots.txt
    robots_sitemaps = (
        extract_sitemap_urls_from_robots(
            base_url
        )
    )

    sitemap_sources.extend(
        robots_sitemaps
    )

    # Common fallback locations.
    parsed = urlparse(base_url)

    origin = (
        f"https://{parsed.hostname}"
    )

    common_sitemaps = [
        f"{origin}/sitemap.xml",
        f"{origin}/sitemap_index.xml",
        f"{origin}/sitemap-index.xml",
    ]

    sitemap_sources.extend(
        common_sitemaps
    )

    # Remove duplicates while preserving order.
    unique_sources = []

    seen = set()

    for sitemap_url in sitemap_sources:

        normalized = sitemap_url.strip()

        if normalized in seen:
            continue

        seen.add(normalized)

        unique_sources.append(
            normalized
        )

    discovered_urls = []

    processed_sitemaps = set()

    sitemap_queue = deque(
        unique_sources
    )

    while sitemap_queue:

        sitemap_url = sitemap_queue.popleft()

        if sitemap_url in processed_sitemaps:
            continue

        processed_sitemaps.add(
            sitemap_url
        )

        locations = fetch_sitemap(
            sitemap_url
        )

        for location in locations:

            # If this location looks like
            # another sitemap, process it.
            lower_location = (
                location.lower()
            )

            if (
                lower_location.endswith(
                    ".xml"
                )
                and "sitemap" in lower_location
            ):

                if (
                    location
                    not in processed_sitemaps
                ):
                    sitemap_queue.append(
                        location
                    )

                continue

            normalized = normalize_url(
                location
            )

            if not normalized:
                continue

            discovered_urls.append(
                normalized
            )

    # Deduplicate.
    result = []

    seen_urls = set()

    for url in discovered_urls:

        if url in seen_urls:
            continue

        seen_urls.add(url)

        result.append(url)

    print(
        "\nTotal URLs discovered from "
        f"sitemaps: {len(result)}"
    )

    return result


def crawl_website(
    base_url: str,
    max_pages: int = DEFAULT_MAX_PAGES,
) -> list[dict]:
    """
    Crawl a website using both:

    1. Sitemap discovery
    2. Internal link discovery

    Returns a list of page documents.
    """

    base_url = normalize_url(
        base_url
    )

    if not base_url:
        raise ValueError(
            "Invalid base URL."
        )

    print("=" * 70)
    print(
        "          INTEXUS FULL WEBSITE CRAWLER"
    )
    print("=" * 70)

    print(
        "\nBase URL:",
        base_url
    )

    print(
        "Maximum pages:",
        max_pages
    )

    # --------------------------------------------------
    # ROBOTS.TXT
    # --------------------------------------------------

    robots_parser = get_robots_parser(
        base_url
    )

    # --------------------------------------------------
    # INITIAL URL QUEUE
    # --------------------------------------------------

    queue = deque()

    queue.append(
        base_url
    )

    # --------------------------------------------------
    # SITEMAP DISCOVERY
    # --------------------------------------------------

    sitemap_urls = discover_sitemap_urls(
        base_url
    )

    for sitemap_url in sitemap_urls:

        if not is_same_domain(
            base_url,
            sitemap_url
        ):
            continue

        if should_skip_url(
            sitemap_url
        ):
            continue

        if (
            sitemap_url
            not in queue
        ):

            queue.append(
                sitemap_url
            )

    # --------------------------------------------------
    # TRACKING
    # --------------------------------------------------

    queued = set(queue)

    visited = set()

    failed = set()

    documents = []

    # --------------------------------------------------
    # MAIN CRAWL LOOP
    # --------------------------------------------------

    while queue and len(visited) < max_pages:

        current_url = queue.popleft()

        queued.discard(
            current_url
        )

        current_url = normalize_url(
            current_url
        )

        if not current_url:
            continue

        if current_url in visited:
            continue

        if current_url in failed:
            continue

        if not is_same_domain(
            base_url,
            current_url
        ):
            continue

        if should_skip_url(
            current_url
        ):
            continue

        # --------------------------------------------------
        # ROBOTS CHECK
        # --------------------------------------------------

        if robots_parser is not None:

            try:

                allowed = (
                    robots_parser.can_fetch(
                        USER_AGENT,
                        current_url
                    )
                )

                if not allowed:

                    print(
                        "\nROBOTS BLOCKED:",
                        current_url
                    )

                    visited.add(
                        current_url
                    )

                    continue

            except Exception:
                pass

        visited.add(
            current_url
        )

        print("\n" + "-" * 70)

        print(
            f"Page {len(visited)}/{max_pages}"
        )

        print(
            "URL:",
            current_url
        )

        # --------------------------------------------------
        # SCRAPE PAGE
        # --------------------------------------------------

        try:

            result = scrape_page(
                current_url
            )

        except Exception as e:

            failed.add(
                current_url
            )

            print(
                "SCRAPER EXCEPTION:",
                e
            )

            continue

        if result.get("error"):

            failed.add(
                current_url
            )

            print(
                "SCRAPE FAILED:",
                result["error"]
            )

            continue

        # --------------------------------------------------
        # PAGE DATA
        # --------------------------------------------------

        text = (
            result.get(
                "text",
                ""
            )
            or ""
        ).strip()

        title = (
            result.get(
                "title",
                ""
            )
            or ""
        ).strip()

        links = (
            result.get(
                "links",
                []
            )
            or []
        )

        status_code = result.get(
            "status_code"
        )

        print(
            "Title:",
            title
        )

        print(
            "Status:",
            status_code
        )

        print(
            "Characters:",
            len(text)
        )

        print(
            "Links found:",
            len(links)
        )

        # --------------------------------------------------
        # SAVE PAGE DOCUMENT
        # --------------------------------------------------

        if text:

            documents.append(
                {
                    "url": current_url,
                    "title": title,
                    "text": text,
                    "status_code": status_code,
                }
            )

        # --------------------------------------------------
        # DISCOVER MORE INTERNAL LINKS
        # --------------------------------------------------

        for link in links:

            if not link:
                continue

            absolute_url = normalize_url(
                urljoin(
                    current_url,
                    link
                )
            )

            if not absolute_url:
                continue

            if not is_same_domain(
                base_url,
                absolute_url
            ):
                continue

            if should_skip_url(
                absolute_url
            ):
                continue

            if absolute_url in visited:
                continue

            if absolute_url in failed:
                continue

            if absolute_url in queued:
                continue

            queue.append(
                absolute_url
            )

            queued.add(
                absolute_url
            )

        print(
            "Queue size:",
            len(queue)
        )

    # --------------------------------------------------
    # FINAL REPORT
    # --------------------------------------------------

    print("\n" + "=" * 70)
    print(
        "                 CRAWLER COMPLETED"
    )
    print("=" * 70)

    print(
        "\nPages visited:",
        len(visited)
    )

    print(
        "Pages with content:",
        len(documents)
    )

    print(
        "Failed pages:",
        len(failed)
    )

    print(
        "Remaining queue:",
        len(queue)
    )

    print(
        "Sitemap URLs discovered:",
        len(sitemap_urls)
    )

    print("=" * 70)

    return documents


if __name__ == "__main__":

    website = (
        "https://itnexus.org/"
    )

    documents = crawl_website(
        website,
        max_pages=1000
    )

    print(
        "\nDocuments collected:"
    )

    for index, document in enumerate(
        documents,
        start=1
    ):

        print(
            f"{index}. "
            f"{document['title']} - "
            f"{document['url']}"
        )