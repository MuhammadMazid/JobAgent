
import json
from pathlib import Path

from app.applications.cv_parser import CVParser
from app.ai.job_matcher import JobMatcher
from app.database import JobDatabase


def get_job_description():
    """Collect a job description from the terminal."""

    print("\nPaste the job description.")
    print("Type END on a separate line when finished.")

    lines = []

    while True:
        line = input()

        if line.strip().upper() == "END":
            break

        lines.append(line)

    description = "\n".join(lines).strip()

    if not description:
        raise ValueError("Job description cannot be empty.")

    return description


def main():
    print("=" * 55)
    print("LOCAL AI JOB APPLICATION AGENT")
    print("=" * 55)

    db = JobDatabase()

    try:
        # Collect CV.
        cv_path = input(
            "\nEnter your CV path (PDF or DOCX): "
        ).strip().strip('"')

        cv_path = Path(cv_path)

        # Collect job information.
        job_title = input("Job title: ").strip()
        company = input("Company: ").strip()
        location = input("Job location: ").strip()
        job_url = input("Job URL (optional): ").strip() or None

        job_description = get_job_description()

        # Read CV.
        print("\n[1/4] Reading CV...")

        parser = CVParser()
        cv_text = parser.extract_text(cv_path)

        print(f"Extracted {len(cv_text)} characters.")

        # Structure candidate profile.
        print("\n[2/4] Creating candidate profile...")

        candidate_profile = parser.create_profile(cv_text)

        # Match job.
        print("\n[3/4] Evaluating job match...")

        matcher = JobMatcher()

        result = matcher.match_job(
            candidate_profile=json.dumps(
                candidate_profile,
                ensure_ascii=False,
                indent=2,
            ),
            job_description=job_description,
        )

        # Display report.
        print("\n" + "=" * 55)
        print("JOB MATCH REPORT")
        print("=" * 55)

        print(f"\nCandidate: {candidate_profile['full_name']}")
        print(f"Position: {job_title}")
        print(f"Company: {company}")
        print(f"Match score: {result['match_score']}/100")
        print(
            f"Recommendation: "
            f"{result['recommendation'].upper()}"
        )

        print(f"\nSummary:\n{result['summary']}")

        print("\nRequirement analysis:")

        for item in result["requirement_analysis"]:
            print(f"\n- {item['requirement']}")
            print(f"  Status: {item['status']}")
            print(f"  Importance: {item['importance']}")
            print(f"  Evidence: {item['evidence']}")

        # Save job.
        print("\n[4/4] Saving job to database...")

        saved_job_id = db.add_job(
            job_title=job_title,
            company=company,
            location=location or None,
            job_url=job_url,
            job_description=job_description,
            match_score=result["match_score"],
            recommendation=result["recommendation"],
        )

        if saved_job_id is None:
            print(
                "\nThis job URL already exists in the database."
            )
        else:
            print(
                f"\nJob successfully saved. Database ID: "
                f"{saved_job_id}"
            )

        print("\n" + "=" * 55)
        print("PROCESS COMPLETED")
        print("=" * 55)

    except Exception as error:
        print(f"\nERROR: {error}")

    finally:
        db.close()


if __name__ == "__main__":
    main()
