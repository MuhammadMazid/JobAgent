import re
from urllib.parse import unquote

from bs4 import BeautifulSoup
from email_validator import validate_email, EmailNotValidError


class ContactFinder:
    """Find publicly listed institutional email contacts."""

    CONTACT_KEYWORDS = {
        "recruitment": [
            "career",
            "careers",
            "recruitment",
            "job",
            "jobs",
            "vacancy",
            "vacancies",
            "employment",
            "human resource recruitment",
        ],
        "hr": [
            "human resource",
            "human resources",
            "hr",
        ],
        "administration": [
            "administration",
            "admin",
            "registrar",
            "administrative office",
        ],
        "general": [
            "contact",
            "enquiry",
            "enquiries",
            "admission",
            "admissions",
            "information",
        ],
    }

    EMAIL_PATTERN = re.compile(
        r"(?<![\w.+-])"
        r"[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}"
        r"(?![\w.-])",
        re.IGNORECASE,
    )

    BLOCK_TAGS = {
        "p",
        "li",
        "td",
        "th",
        "address",
        "footer",
        "header",
        "section",
        "article",
        "aside",
        "div",
        "form",
    }

    MAX_CONTEXT_LENGTH = 350

    def classify_contact(self, text):
        """Classify an email using only its local context."""

        text = re.sub(r"\s+", " ", text.lower()).strip()

        for category, keywords in self.CONTACT_KEYWORDS.items():
            for keyword in keywords:
                pattern = (
                    r"(?<!\w)"
                    + re.escape(keyword)
                    + r"(?!\w)"
                )

                if re.search(pattern, text):
                    return category

        return "unclassified"

    @staticmethod
    def validate_address(address):
        """Validate email syntax without sending a message."""

        try:
            result = validate_email(
                address.strip(),
                check_deliverability=False,
            )
            return result.normalized

        except EmailNotValidError:
            return None

    def _get_local_context(self, element, email=None):
        """
        Get text from the smallest useful HTML container.

        Avoid using the entire page because unrelated keywords
        elsewhere can cause incorrect contact classification.
        """

        if element is None:
            return ""

        selected_text = ""

        current = element

        while current is not None:
            if getattr(current, "name", None) in self.BLOCK_TAGS:
                text = current.get_text(" ", strip=True)
                text = re.sub(r"\s+", " ", text).strip()

                if text:
                    selected_text = text

                if len(text) >= 30:
                    break

            current = current.parent

        # If the container is too large, use text near the email.
        if len(selected_text) > self.MAX_CONTEXT_LENGTH:
            if email:
                plain_text = element.get_text(
                    " ",
                    strip=True,
                )

                if not plain_text:
                    plain_text = str(element)

                position = plain_text.lower().find(email.lower())

                if position >= 0:
                    start = max(0, position - 120)
                    end = min(
                        len(plain_text),
                        position + len(email) + 120,
                    )
                    selected_text = plain_text[start:end]
                else:
                    selected_text = plain_text[:self.MAX_CONTEXT_LENGTH]
            else:
                selected_text = selected_text[:self.MAX_CONTEXT_LENGTH]

        return selected_text[:self.MAX_CONTEXT_LENGTH]

    def extract_contacts(self, page_url, html, soup=None):
        """
        Extract email addresses with local context.

        Each result retains its source URL. Email syntax validation
        does not prove institutional ownership or deliverability.
        """

        if soup is None:
            soup = BeautifulSoup(html, "html.parser")

        # Ignore content that is not normally visible page text.
        for tag in soup.find_all([
            "script",
            "style",
            "noscript",
            "svg",
            "template",
        ]):
            tag.decompose()

        candidates = []

        # Extract addresses from individual visible text nodes.
        for text_node in soup.find_all(string=True):
            parent = text_node.parent

            if parent and parent.name in {
                "script",
                "style",
                "noscript",
                "svg",
                "template",
            }:
                continue

            node_text = str(text_node)

            for match in self.EMAIL_PATTERN.finditer(node_text):
                email = match.group(0)

                context = self._get_local_context(
                    parent,
                    email=email,
                )

                candidates.append({
                    "address": email,
                    "context": context,
                })

        # Extract addresses from mailto links.
        for link in soup.find_all("a", href=True):
            href = link["href"].strip()

            if not href.lower().startswith("mailto:"):
                continue

            address_part = unquote(
                href[7:].split("?")[0].strip()
            )

            anchor_text = link.get_text(" ", strip=True)
            parent_context = self._get_local_context(
                link.parent,
            )

            context_parts = []

            if anchor_text:
                context_parts.append(anchor_text)

            if parent_context and parent_context.lower() != anchor_text.lower():
                context_parts.append(parent_context)

            context = " | ".join(context_parts)

            for match in self.EMAIL_PATTERN.finditer(address_part):
                candidates.append({
                    "address": match.group(0),
                    "context": context[:self.MAX_CONTEXT_LENGTH],
                })

        contacts = {}

        for candidate in candidates:
            address = self.validate_address(
                candidate["address"]
            )

            if not address:
                continue

            context = candidate["context"].strip()
            category = self.classify_contact(context)
            key = address.lower()

            if key not in contacts:
                contacts[key] = {
                    "email": address,
                    "contact_type": category,
                    "source_url": page_url,
                    "source_context": context[:self.MAX_CONTEXT_LENGTH],
                    "publicly_listed": True,
                    "verified": False,
                }

            else:
                existing = contacts[key]

                # Upgrade classification only when local evidence
                # provides a meaningful category.
                if (
                    existing["contact_type"] == "unclassified"
                    and category != "unclassified"
                ):
                    existing["contact_type"] = category
                    existing["source_context"] = (
                        context[:self.MAX_CONTEXT_LENGTH]
                    )

        return list(contacts.values())

    @staticmethod
    def discover_contact_pages(base_url, internal_links):
        """Identify likely contact and recruitment pages."""

        keywords = [
            "contact",
            "career",
            "recruitment",
            "vacancy",
            "job",
            "about",
            "administration",
            "registrar",
        ]

        pages = []

        for link in internal_links:
            text = link.get("text", "").lower()
            url = link.get("url", "").lower()

            if any(
                keyword in text or keyword in url
                for keyword in keywords
            ):
                pages.append(link["url"])

        return list(dict.fromkeys(pages))