from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
from urllib.parse import urlparse, urljoin
from urllib.robotparser import RobotFileParser

USER_AGENT = (
    "INTEXUS-KnowledgeBot/1.0 "
    "(Educational Knowledge Base)"
)

PAGE_TIMEOUT = 90000
WAIT_AFTER_LOAD = 15000

def check_robots_txt(url: str) -> bool:
    parsed = urlparse(url)
    robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
    robot_parser = RobotFileParser()
    robot_parser.set_url(robots_url)
    try:
        robot_parser.read()
        return robot_parser.can_fetch(USER_AGENT, url)
    except Exception as e:
        print(f"Warning: Could not read robots.txt: {e}")
        return True

def validate_url(url: str):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")
    if not parsed.netloc:
        raise ValueError("Invalid URL.")

def extract_internal_links(page, base_url: str) -> list[str]:
    parsed_base = urlparse(base_url)
    base_domain = parsed_base.netloc.lower()
    links = set()
    anchors = page.locator("a").all()
    for anchor in anchors:
        try:
            href = anchor.get_attribute("href")
            if not href:
                continue
            href = href.strip()
            if href.startswith(("#", "mailto:", "tel:", "javascript:")):
                continue
            absolute_url = urljoin(base_url, href)
            parsed_url = urlparse(absolute_url)
            if parsed_url.scheme not in ("http", "https"):
                continue
            if parsed_url.netloc.lower() != base_domain:
                continue
            clean_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}"
            if parsed_url.query:
                clean_url += "?" + parsed_url.query
            if "/admin" in parsed_url.path.lower():
                continue
            links.add(clean_url)
        except Exception:
            continue
    return sorted(links)

def clean_page_text(text: str) -> str:
    if not text:
        return ""
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        lines.append(line)
    return "\n".join(lines)

def scrape_page(url: str) -> dict:
    try:
        validate_url(url)
        print("Checking robots.txt...")
        allowed = check_robots_txt(url)
        if not allowed:
            return {"url": url, "title": "", "text": "", "links": [], "status_code": None, "error": "Scraping not allowed by robots.txt."}
        print("robots.txt: Scraping allowed.")
        print("Starting Chromium...")
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(user_agent=USER_AGENT)
            page = context.new_page()
            print("Opening webpage...")
            response = page.goto(url, wait_until="networkidle", timeout=PAGE_TIMEOUT)
            print("Waiting for JavaScript content...")
            page.wait_for_timeout(WAIT_AFTER_LOAD)
            try:
                page.wait_for_load_state("networkidle", timeout=30000)
            except PlaywrightTimeoutError:
                print("Warning: networkidle timeout. Continuing with available content.")
            print("Getting webpage title...")
            title = page.title()
            print("Removing unnecessary HTML...")
            page.evaluate("""
                () => {
                    const elements = document.querySelectorAll('script, style, noscript, iframe, svg');
                    elements.forEach(element => element.remove());
                }
            """)
            print("Extracting internal links...")
            links = extract_internal_links(page, url)
            print("Links found:", len(links))
            print("Extracting webpage text...")
            body = page.locator("body")
            text = body.inner_text()
            context.close()
            browser.close()
        clean_text = clean_page_text(text)
        result = {"url": url, "title": title.strip(), "text": clean_text, "links": links, "status_code": (response.status if response else None), "error": None}
        print("Scraping completed successfully!")
        print("Title:", result["title"])
        print("Characters:", len(result["text"]))
        return result
    except PlaywrightTimeoutError as e:
        return {"url": url, "title": "", "text": "", "links": [], "status_code": None, "error": "Page loading timeout: " + str(e)}
    except Exception as e:
        return {"url": url, "title": "", "text": "", "links": [], "status_code": None, "error": "Scraper error: " + str(e)}

if __name__ == "__main__":
    test_url = "https://itnexus.org/"
    result = scrape_page(test_url)
    print("\nTitle:", result["title"])
    print("\nText preview:")
    print(result["text"][:2000])
    print("\nLinks:", result["links"])
