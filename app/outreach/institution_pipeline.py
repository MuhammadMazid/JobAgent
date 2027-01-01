
from urllib.parse import urlparse

from app.outreach.institution_search import InstitutionSearch
from app.outreach.website_extractor import WebsiteExtractor
from app.outreach.contact_finder import ContactFinder


# Add domains here ONLY after manually confirming
# that the website belongs to the institution.
APPROVED_INSTITUTION_DOMAINS = {
    "bpsc.edu.bd",
}


class InstitutionPipeline:
    """Discover institutions and research approved institutional websites."""

    def __init__(self):
        self.searcher = InstitutionSearch()
        self.extractor = WebsiteExtractor(timeout=20)
        self.contact_finder = ContactFinder()

    @staticmethod
    def get_domain(url):
        return (
            (urlparse(url).hostname or "")
            .lower()
            .removeprefix("www.")
        )

    @staticmethod
    def is_approved_domain(domain):
        """Check exact approved domain or its subdomains."""

        return any(
            domain == approved
            or domain.endswith("." + approved)
            for approved in APPROVED_INSTITUTION_DOMAINS
        )

    def discover_institutions(self, max_results_per_query=5):

        results = self.searcher.search(
            max_results_per_query=max_results_per_query
        )

        candidates = {}

        for result in results:

            domain = self.get_domain(result["website"])

            if not domain:
                continue

            # Keep one candidate per domain.
            if domain not in candidates:
                candidates[domain] = result

        return list(candidates.values())

    def inspect_institution(self, candidate, max_contact_pages=8):

        website = candidate["website"]
        domain = self.get_domain(website)

        institution = {
            "name": candidate["name"],
            "website": website,
            "domain": domain,
            "discovery_area": candidate.get("discovery_area"),
            "ownership_status": "Needs manual review",
            "website_status": "Not inspected",
            "homepage_title": None,
            "contacts": [],
            "pages_checked": [],
            "errors": [],
        }

        # Never collect contacts from unapproved websites.
        if not self.is_approved_domain(domain):

            institution["website_status"] = (
                "Blocked pending domain approval"
            )

            return institution

        institution["ownership_status"] = "Manually approved"

        homepage = self.extractor.extract_page(website)

        if not homepage["accessible"]:

            institution["website_status"] = "Inaccessible"
            institution["errors"].append(homepage["error"])

            return institution

        institution["website_status"] = "Accessible"
        institution["homepage_title"] = homepage["page_title"]

        institution["pages_checked"].append(
            homepage["final_url"]
        )

        contacts = self.contact_finder.extract_contacts(
            homepage["final_url"],
            homepage["html"],
        )

        contact_pages = self.contact_finder.discover_contact_pages(
            homepage["final_url"],
            homepage["internal_links"],
        )

        for page_url in contact_pages[:max_contact_pages]:

            page_result = self.extractor.extract_page(page_url)

            if not page_result["accessible"]:

                institution["errors"].append({
                    "url": page_url,
                    "error": page_result["error"],
                })

                continue

            institution["pages_checked"].append(
                page_result["final_url"]
            )

            page_contacts = self.contact_finder.extract_contacts(
                page_result["final_url"],
                page_result["html"],
            )

            contacts.extend(page_contacts)

        # Deduplicate addresses but retain their source evidence.
        unique_contacts = {}

        for contact in contacts:

            key = contact["email"].lower()

            if key not in unique_contacts:
                unique_contacts[key] = contact

        institution["contacts"] = list(
            unique_contacts.values()
        )

        return institution

    def run(self, max_results_per_query=5, max_institutions=10):

        try:

            candidates = self.discover_institutions(
                max_results_per_query=max_results_per_query
            )

            results = []

            for index, candidate in enumerate(
                candidates[:max_institutions],
                start=1,
            ):

                print(
                    f"\n[{index}/{min(len(candidates), max_institutions)}] "
                    f"{candidate['name']}"
                )

                institution = self.inspect_institution(candidate)

                results.append(institution)

                print("Ownership:", institution["ownership_status"])
                print("Website:", institution["website_status"])
                print("Contacts:", len(institution["contacts"]))

            return results

        finally:
            self.extractor.close()


def main():

    pipeline = InstitutionPipeline()

    print("Starting institutional website research...")

    results = pipeline.run(
        max_results_per_query=5,
        max_institutions=10,
    )

    print("\n" + "=" * 70)
    print("INSTITUTION RESEARCH SUMMARY")
    print("=" * 70)

    for institution in results:

        print(f"\nInstitution: {institution['name']}")
        print(f"Website: {institution['website']}")
        print(f"Ownership: {institution['ownership_status']}")
        print(f"Status: {institution['website_status']}")

        for contact in institution["contacts"]:

            print(
                f"  {contact['email']} | "
                f"{contact['contact_type']} | "
                f"{contact['source_url']}"
            )

    print("\nInstitutions processed:", len(results))


if __name__ == "__main__":
    main()
