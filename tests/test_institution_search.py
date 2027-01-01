
from app.outreach.institution_search import InstitutionSearch


def main():
    searcher = InstitutionSearch()

    results = searcher.search(max_results_per_query=5)

    print(f"\nFound {len(results)} results.\n")

    for institution in results:
        print(institution["name"])
        print(institution["website"])
        print(institution["location_priority"])
        print("-" * 50)


if __name__ == "__main__":
    main()
