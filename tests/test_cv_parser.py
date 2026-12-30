
from pathlib import Path
from app.applications.cv_parser import CVParser


# Change these paths to your actual CV filenames.
CV_FILES = [
    Path("documents/master_cv/my_cv.pdf"),
    Path("documents/master_cv/my_cv.docx"),
]


def main():
    parser = CVParser()

    for cv_file in CV_FILES:
        if not cv_file.exists():
            print(f"\nFile not found: {cv_file}")
            continue

        print(f"\nReading: {cv_file.name}")

        try:
            text = parser.extract_text(cv_file)

            print(f"Extracted {len(text)} characters.")

            profile = parser.create_profile(text)

            print("\nStructured profile:")
            print(f"Name: {profile['full_name']}")
            print(f"Skills: {', '.join(profile['skills'])}")
            print(f"Experience entries: {len(profile['work_experience'])}")
            print(f"Education entries: {len(profile['education'])}")
            print(f"Certifications: {len(profile['certifications'])}")

        except Exception as error:
            print(f"Error processing {cv_file.name}: {error}")


if __name__ == "__main__":
    main()
