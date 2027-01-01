
from app.outreach.institution_pipeline import InstitutionPipeline


def main():

    pipeline = InstitutionPipeline()

    results = pipeline.run(
        max_results_per_query=3,
        max_institutions=5,
    )

    print("\nPIPELINE TEST RESULTS")
    print("=" * 60)

    for institution in results:

        print("\nInstitution:", institution["name"])
        print("Website:", institution["website"])
        print("Status:", institution["website_status"])

        for contact in institution["contacts"]:
            print(
                contact["email"],
                "|",
                contact["contact_type"],
                "|",
                contact["source_url"],
            )


if __name__ == "__main__":
    main()
