
from urllib.parse import urlparse

from ddgs import DDGS


class InstitutionSearch:
    """Discover educational institutions in Dhaka."""

    SEARCH_QUERIES = [
        "schools in Bashundhara Dhaka",
        "colleges in Bashundhara Dhaka",
        "universities near Bashundhara Dhaka",
        "English medium schools Bashundhara Dhaka",
        "madrasas Bashundhara Dhaka",
        "polytechnic institutes Dhaka",
        "vocational training institutes Dhaka",
        "educational institutions in Dhaka Bangladesh",
    ]

    DIRECTORY_DOMAINS = {
        "facebook.com",
        "wikipedia.org",
        "universityguru.com",
        "edurank.org",
        "tutoriabd.com",
        "jcxbd.com",
        "institution.bd",
        "findglocal.com",
    }

    
    def classify_location(self, title, description, url):
    	"""
    	Do not assume an institution's location from search keywords.
    	Actual location must be verified from its website.
    	"""
    	return "Unverified"


    def classify_source(self, url):
        """Identify directory/social results for later verification."""

        domain = urlparse(url).netloc.lower()
        domain = domain.removeprefix("www.")

        for directory in self.DIRECTORY_DOMAINS:
            if domain == directory or domain.endswith("." + directory):
                return "Directory or social media"

        return "Website candidate - verify ownership"

    def search(self, max_results_per_query=10):

        institutions = {}
        self.search_errors = []

        with DDGS(timeout=20) as search_engine:

            for query in self.SEARCH_QUERIES:

                try:
                    results = search_engine.text(
                        query,
                        max_results=max_results_per_query,
                    )

                    for result in results:

                        name = result.get("title", "").strip()
                        url = result.get("href", "").strip()
                        description = result.get("body", "").strip()

                        if not name or not url:
                            continue

                        if not url.startswith(("http://", "https://")):
                            continue

                        key = url.rstrip("/").lower()

                        if key not in institutions:

                            institutions[key] = {
                                "name": name,
                                "website": url,
                                "description": description,
                                "source_query": query,
                                "discovery_area": (
    					"Bashundhara search"
    					if "bashundhara" in query.lower()
    					else "Dhaka-wide search"
				),
				"location_priority": "Unverified",
                                "source_type": self.classify_source(url),
                                "verified": False,
                            }

                except Exception as error:

                    self.search_errors.append({
                        "query": query,
                        "error": str(error),
                    })

        return list(institutions.values())


def main():

    searcher = InstitutionSearch()

    print("Searching for educational institutions in Dhaka...")

    results = searcher.search(max_results_per_query=10)

    print(f"\nFound {len(results)} unique URLs.\n")

    for index, institution in enumerate(results, start=1):

        print(f"{index}. {institution['name']}")
        print(f"   Website: {institution['website']}")
        print(f"   Location: {institution['location_priority']}")
        print(f"   Source: {institution['source_type']}")
        print("-" * 70)

    if searcher.search_errors:
        print("\nSearch warnings:")

        for error in searcher.search_errors:
            print(f"- {error['query']}: {error['error']}")


if __name__ == "__main__":
    main()
