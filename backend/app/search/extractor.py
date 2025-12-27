"""URL content extractor for web search enhancement."""

import logging

import httpx

logger = logging.getLogger(__name__)

# Config
MAX_CONTENT_LENGTH = 5000  # chars per page
FETCH_TIMEOUT = 10  # seconds
USER_AGENT = "Mozilla/5.0 (compatible; ChatBot/1.0)"


async def fetch_url_content(url: str) -> str | None:
    """
    Fetch and extract text content from URL.

    Returns clean text content or None if failed.
    """
    try:
        async with httpx.AsyncClient(
            timeout=FETCH_TIMEOUT, follow_redirects=True, headers={"User-Agent": USER_AGENT}
        ) as client:
            response = await client.get(url)
            response.raise_for_status()

            content_type = response.headers.get("content-type", "")

            # Only process HTML
            if "text/html" not in content_type:
                logger.debug("Skipping non-HTML: %s", url)
                return None

            html = response.text

            # Extract text from HTML
            text = extract_text_from_html(html)

            if text:
                # Truncate to max length
                text = text[:MAX_CONTENT_LENGTH]
                logger.info("Extracted %d chars from %s", len(text), url)

            return text

    except httpx.TimeoutException:
        logger.warning("Timeout fetching: %s", url)
        return None
    except httpx.HTTPError as e:
        logger.warning("HTTP error fetching %s: %s", url, e)
        return None
    except Exception as e:
        logger.warning("Error fetching %s: %s", url, e)
        return None


def extract_text_from_html(html: str) -> str:
    """Extract clean text from HTML content."""
    try:
        from bs4 import BeautifulSoup

        soup = BeautifulSoup(html, "html.parser")

        # Remove script, style, nav, footer elements
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
            tag.decompose()

        # Get text
        text = soup.get_text(separator="\n", strip=True)

        # Clean up whitespace
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        text = "\n".join(lines)

        return text

    except ImportError:
        logger.warning("BeautifulSoup not installed, using basic extraction")
        return extract_text_basic(html)
    except Exception as e:
        logger.warning("HTML extraction failed: %s", e)
        return ""


def extract_text_basic(html: str) -> str:
    """Basic HTML text extraction without BeautifulSoup."""
    import re

    # Remove scripts and styles
    html = re.sub(r"<script[^>]*>.*?</script>", "", html, flags=re.DOTALL | re.IGNORECASE)
    html = re.sub(r"<style[^>]*>.*?</style>", "", html, flags=re.DOTALL | re.IGNORECASE)

    # Remove HTML tags
    text = re.sub(r"<[^>]+>", " ", html)

    # Clean whitespace
    text = re.sub(r"\s+", " ", text).strip()

    return text


async def fetch_multiple_urls(urls: list[str], max_urls: int = 3) -> list[dict]:
    """
    Fetch content from multiple URLs concurrently.

    Returns list of {url, content} dicts.
    """
    import asyncio

    urls_to_fetch = urls[:max_urls]

    tasks = [fetch_url_content(url) for url in urls_to_fetch]
    results = await asyncio.gather(*tasks, return_exceptions=True)

    extracted = []
    for url, result in zip(urls_to_fetch, results, strict=False):
        if isinstance(result, str) and result:
            extracted.append({"url": url, "content": result})

    logger.info("Fetched %d/%d URLs successfully", len(extracted), len(urls_to_fetch))
    return extracted
