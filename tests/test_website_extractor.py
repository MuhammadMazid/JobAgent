
from app.outreach.website_extractor import WebsiteExtractor


TEST_URLS = [
    "https://www.bpsc.edu.bd/",
    "https://www.northsouth.edu/",
    "https://www.ugc.gov.bd/universities",
    "https://en.wikipedia.org/wiki/List_of_universities_in_Bangladesh",
]


def main():

    extractor = WebsiteExtractor()

    try:
        for url in TEST_URLS:

            print("\nInspecting:", url)
            print("-" * 70)

            result = extractor.extract_page(url)

            print("Accessible:", result["accessible"])
            print("HTTP status:", result["http_status"])
            print("Page title:", result["page_title"])
            print("Description:", result["meta_description"])
            print("Final URL:", result["final_url"])

            if result["error"]:
                print("Error:", result["error"])

            print(
                "Internal links found:",
                len(result["internal_links"])
            )

            for link in result["internal_links"]:
                text = link["text"].strip()

                if text:
                    print(f"  {text}: {link['url']}")

    finally:
        extractor.close()


if __name__ == "__main__":
    main()
