
import json
from pathlib import Path

from app.applications.cv_parser import CVParser
from app.ai.job_matcher import JobMatcher


def main():
    print("=" * 50)
    print("LOCAL AI JOB APPLICATION AGENT")
    print("=" * 50)

    # Ask for the CV file.
    cv_path = input("\nEnter your CV path (PDF or DOCX): ").strip()
    cv_path = Path(cv_path.strip('"'))

    # Ask for the job description.
    print("\nPaste the job description.")
    print("Type END on a separate line when finished.")

    job_lines = []

    while True:
        line = input()

        if line.strip().upper() == "END":
            break

        job_lines.append(line)

    job_description = "\n".join(job_lines)

    try:
        # Step 1: Extract CV text.
        print("\n[1/3] Reading CV...")

        parser = CVParser()
        cv_text = parser.extract_text(cv_path)

        print(f"Extracted {len(cv_text)} characters.")

        # Step 2: Create structured candidate profile.
        print("\n[2/3] Creating candidate profile...")

        candidate_profile = parser.create_profile(cv_text)

        # Step 3: Evaluate the job.
        print("\n[3/3] Evaluating job match...")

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
        print("\n" + "=" * 50)
        print("JOB MATCH REPORT")
        print("=" * 50)

        print(f"\nCandidate: {candidate_profile['full_name']}")
        print(f"Match score: {result['match_score']}/100")
        print(f"Recommendation: {result['recommendation'].upper()}")

        print(f"\nSummary:\n{result['summary']}")

        for field, title in [
            ("matching_skills", "Matching Skills"),
            ("missing_skills", "Missing or Unverified Skills"),
            ("matching_experience", "Relevant Experience"),
            ("concerns", "Concerns"),
            ("suggested_actions", "Suggested Actions"),
        ]:
            print(f"\n{title}:")

            for item in result[field]:
                print(f"  - {item}")

        print("\n" + "=" * 50)

    except Exception as error:
        print(f"\nERROR: {error}")


if __name__ == "__main__":
    main()
