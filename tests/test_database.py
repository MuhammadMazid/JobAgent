
from app.database import JobDatabase


def main():
    db = JobDatabase()

    print("Testing SQLite database...")

    # Add a sample job.
    job_id = db.add_job(
        job_title="Python Developer",
        company="Example Technology Ltd",
        location="Remote",
        job_url="https://example.com/jobs/python-developer-001",
        job_description="Python development and API integration.",
        match_score=85,
        recommendation="apply",
    )

    if job_id is None:
        print("Sample job already exists.")
    else:
        print(f"Job saved successfully. ID: {job_id}")

    # Retrieve jobs.
    print("\nSaved jobs:")

    for job in db.get_all_jobs():
        print(
            f"ID: {job['id']} | "
            f"Title: {job['job_title']} | "
            f"Company: {job['company']} | "
            f"Score: {job['match_score']} | "
            f"Status: {job['status']}"
        )

    # Update application status.
    if job_id is not None:
        db.update_application_status(
            job_id=job_id,
            status="ready_to_apply",
            notes="Sample database test.",
        )

        print("\nApplication status updated.")

    print("\nDatabase test completed.")
    print(f"Database location: {db.db_path}")


if __name__ == "__main__":
    main()
