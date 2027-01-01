
import ipaddress
import requests

from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin


class WebsiteExtractor:
    """Inspect candidate educational institution websites."""

    def __init__(self, timeout=15):
        self.timeout = timeout

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 "
                "(compatible; JobAgentInstitutionResearch/1.0)"
            )
        })

    @staticmethod
    def validate_url(url):
        """Accept public HTTP/HTTPS website URLs only."""

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https"):
            raise ValueError("Only HTTP and HTTPS URLs are allowed.")

        if not parsed.hostname:
            raise ValueError("URL has no hostname.")

        hostname = parsed.hostname.lower()

        if hostname == "localhost" or hostname.endswith(".local"):
            raise ValueError("Local network URLs are not allowed.")

        try:
            ip = ipaddress.ip_address(hostname)

            if not ip.is_global:
                raise ValueError("Private IP addresses are not allowed.")

        except ValueError as error:
            if "not allowed" in str(error):
                raise

        return True

    def extract_page(self, url):
        """Download and inspect one public website page."""

        result = {
            "requested_url": url,
            "final_url": None,
            "accessible": False,
            "http_status": None,
            "page_title": None,
            "meta_description": None,
            "canonical_url": None,
            "internal_links": [],
            "website_domain": None,
            "error": None,
            "html": None,
        }

        try:
            self.validate_url(url)

            response = self.session.get(
                url,
                timeout=self.timeout,
                allow_redirects=True,
            )

            response.raise_for_status()

            # Validate the final destination after redirects.
            self.validate_url(response.url)

            content_type = response.headers.get(
                "Content-Type", ""
            ).lower()

            if "text/html" not in content_type:
                raise ValueError(
                    "The URL did not return an HTML page."
                )

            soup = BeautifulSoup(response.text, "html.parser")

            title = soup.find("title")
            description = soup.find(
                "meta",
                attrs={"name": "description"}
            )
            canonical = soup.find(
                "link",
                rel="canonical"
            )

            original_host = urlparse(url).hostname
            final_host = urlparse(response.url).hostname

            result.update({
                "final_url": response.url,
                "accessible": True,
                "http_status": response.status_code,
                "page_title": (
                    title.get_text(strip=True)
                    if title else None
                ),
                "meta_description": (
                    description.get("content", "").strip()
                    if description else None
                ),
                "canonical_url": (
                    urljoin(response.url, canonical.get("href"))
                    if canonical and canonical.get("href")
                    else None
                ),
                "website_domain": final_host,
                "html": response.text,
            })

            # Only retain links belonging to the same hostname.
            for link in soup.find_all("a", href=True):

                absolute_url = urljoin(
                    response.url,
                    link["href"]
                )

                parsed_link = urlparse(absolute_url)

                if (
                    parsed_link.scheme in ("http", "https")
                    and parsed_link.hostname == final_host
                ):
                    result["internal_links"].append({
                        "text": link.get_text(" ", strip=True),
                        "url": absolute_url,
                    })

            # Remove duplicate internal links.
            unique_links = {}
            for link in result["internal_links"]:
                unique_links[link["url"]] = link

            result["internal_links"] = list(
                unique_links.values()
            )

            result["original_domain"] = original_host

        except requests.RequestException as error:
            result["error"] = f"Request failed: {error}"

        except (ValueError, TypeError) as error:
            result["error"] = str(error)

        except Exception as error:
            result["error"] = (
                f"Unexpected extraction error: {error}"
            )

        return result

    def close(self):
        self.session.close()
