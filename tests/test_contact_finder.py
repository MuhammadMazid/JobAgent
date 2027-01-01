
from bs4 import BeautifulSoup

from app.outreach.contact_finder import ContactFinder


SAMPLE_HTML = """
<html>
<head>
    <title>Example Educational Institution</title>
</head>
<body>

    <h1>Contact Us</h1>

    <p>For general enquiries:
    info@example.edu</p>

    <p>For recruitment:
    careers@example.edu</p>

    <p>For administration:
    registrar@example.edu</p>

    <a href="mailto:hr@example.edu">
        Human Resources
    </a>

    <a href="/careers">
        Careers
    </a>

    <a href="/contact">
        Contact Us
    </a>

</body>
</html>
"""


def main():

    finder = ContactFinder()

    soup = BeautifulSoup(SAMPLE_HTML, "html.parser")

    contacts = finder.extract_contacts(
        page_url="https://example.edu/contact",
        html=SAMPLE_HTML,
        soup=soup,
    )

    print("\nDISCOVERED CONTACTS")
    print("=" * 60)

    for contact in contacts:
        print("Email:", contact["email"])
        print("Type:", contact["contact_type"])
        print("Source:", contact["source_url"])
        print("-" * 60)

    links = [
        {
            "text": "Careers",
            "url": "https://example.edu/careers",
        },
        {
            "text": "Contact Us",
            "url": "https://example.edu/contact",
        },
        {
            "text": "Home",
            "url": "https://example.edu/",
        },
    ]

    pages = finder.discover_contact_pages(
        "https://example.edu/",
        links,
    )

    print("\nPOTENTIAL CONTACT PAGES")

    for page in pages:
        print(page)


if __name__ == "__main__":
    main()
