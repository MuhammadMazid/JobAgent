
from app.ai.job_matcher import JobMatcher


def main():
    candidate_profile = """
    Python developer with 3 years of experience.
    Experience with Python, REST APIs, SQL, Git, and automation.
    Built internal tools and automated repetitive business processes.
    Familiar with Windows and Linux environments.
    """

    job_description = """
    We are looking for a Python Developer.

    Requirements:
    - 2+ years of Python development experience.
    - Experience with REST APIs.
    - Knowledge of SQL databases.
    - Git version control.
    - Experience with Docker is preferred.
    - Experience with cloud platforms is an advantage.
    """

    matcher = JobMatcher()

    print("Evaluating job match...")
    result = matcher.match_job(
        candidate_profile=candidate_profile,
        job_description=job_description,
    )

    print("\nJOB MATCH RESULTS")
    print("=" * 40)
    print(f"Match score: {result['match_score']}/100")
    print(f"Recommendation: {result['recommendation']}")
    print(f"\nSummary:\n{result['summary']}")

    print("\nMatching skills:")
    for item in result["matching_skills"]:
        print(f"- {item}")

    print("\nMissing skills:")
    for item in result["missing_skills"]:
        print(f"- {item}")

    print("\nConcerns:")
    for item in result["concerns"]:
        print(f"- {item}")

    print("\nSuggested actions:")
    for item in result["suggested_actions"]:
        print(f"- {item}")


if __name__ == "__main__":
    main()
