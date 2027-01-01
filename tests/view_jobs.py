
from app.database import JobDatabase


def main():
    db = JobDatabase()

    jobs = db.get_all_jobs()

    print("\nSAVED JOBS")
    print("=" * 60)

    if not jobs:
        print("No jobs found.")
        return

    for job in jobs:
        print(f"\nID: {job['id']}")
        print(f"Position: {job['job_title']}")
        print(f"Company: {job['company']}")
        print(f"Location: {job['location']}")
        print(f"Match score: {job['match_score']}")
        print(f"Recommendation: {job['recommendation']}")
        print(f"Application status: {job['status']}")
        print("-" * 60)


if __name__ == "__main__":
    main()
