
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "jobagent.db"


class JobDatabase:
    """Manage job listings and application records in SQLite."""

    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self.create_tables()

    def get_connection(self):
        """Create a database connection."""
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def create_tables(self):
        """Create database tables if they do not exist."""

        with self.get_connection() as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS jobs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_title TEXT NOT NULL,
                    company TEXT NOT NULL,
                    location TEXT,
                    job_url TEXT UNIQUE,
                    job_description TEXT,
                    match_score INTEGER,
                    recommendation TEXT,
                    date_discovered TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

            connection.execute("""
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    job_id INTEGER NOT NULL UNIQUE,
                    status TEXT NOT NULL DEFAULT 'saved',
                    application_date TEXT,
                    follow_up_date TEXT,
                    notes TEXT,
                    updated_at TEXT NOT NULL,

                    FOREIGN KEY (job_id)
                    REFERENCES jobs(id)
                    ON DELETE CASCADE
                )
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_jobs_company
                ON jobs(company)
            """)

            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_applications_status
                ON applications(status)
            """)

    def add_job(
        self,
        job_title,
        company,
        location=None,
        job_url=None,
        job_description=None,
        match_score=None,
        recommendation=None,
    ):
        """Save a new job and create its application tracking record."""

        if not job_title or not job_title.strip():
            raise ValueError("Job title cannot be empty.")

        if not company or not company.strip():
            raise ValueError("Company cannot be empty.")

        if match_score is not None:
            if (
                isinstance(match_score, bool)
                or not isinstance(match_score, int)
                or not 0 <= match_score <= 100
            ):
                raise ValueError(
                    "Match score must be an integer from 0 to 100."
                )

        if recommendation is not None:
            if recommendation not in ("apply", "review", "skip"):
                raise ValueError("Invalid recommendation.")

        now = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as connection:

            cursor = connection.execute("""
                INSERT OR IGNORE INTO jobs (
                    job_title,
                    company,
                    location,
                    job_url,
                    job_description,
                    match_score,
                    recommendation,
                    date_discovered,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job_title.strip(),
                company.strip(),
                location,
                job_url,
                job_description,
                match_score,
                recommendation,
                now,
                now,
            ))

            if cursor.rowcount == 0:
                return None

            job_id = cursor.lastrowid

            connection.execute("""
                INSERT INTO applications (
                    job_id,
                    status,
                    updated_at
                )
                VALUES (?, ?, ?)
            """, (job_id, "saved", now))

            return job_id

    def update_application_status(
        self,
        job_id,
        status,
        application_date=None,
        follow_up_date=None,
        notes=None,
    ):
        """Update the application tracking information."""

        valid_statuses = (
            "saved",
            "ready_to_apply",
            "applied",
            "interview",
            "rejected",
            "offer",
            "withdrawn",
            "closed",
        )

        if status not in valid_statuses:
            raise ValueError(
                f"Invalid status. Choose from: {valid_statuses}"
            )

        now = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as connection:

            cursor = connection.execute("""
                UPDATE applications
                SET
                    status = ?,
                    application_date = COALESCE(?, application_date),
                    follow_up_date = ?,
                    notes = COALESCE(?, notes),
                    updated_at = ?
                WHERE job_id = ?
            """, (
                status,
                application_date,
                follow_up_date,
                notes,
                now,
                job_id,
            ))

            if cursor.rowcount == 0:
                raise ValueError(
                    f"No application record found for job ID {job_id}."
                )

    def get_all_jobs(self):
        """Return all jobs with their application information."""

        with self.get_connection() as connection:

            rows = connection.execute("""
                SELECT
                    jobs.*,
                    applications.status,
                    applications.application_date,
                    applications.follow_up_date,
                    applications.notes

                FROM jobs

                LEFT JOIN applications
                    ON jobs.id = applications.job_id

                ORDER BY jobs.created_at DESC
            """).fetchall()

            return [dict(row) for row in rows]

    def get_job(self, job_id):
        """Return one job by its database ID."""

        with self.get_connection() as connection:

            row = connection.execute("""
                SELECT
                    jobs.*,
                    applications.status,
                    applications.application_date,
                    applications.follow_up_date,
                    applications.notes

                FROM jobs

                LEFT JOIN applications
                    ON jobs.id = applications.job_id

                WHERE jobs.id = ?
            """, (job_id,)).fetchone()

            return dict(row) if row else None

    def get_jobs_by_status(self, status):
        """Return jobs filtered by application status."""

        with self.get_connection() as connection:

            rows = connection.execute("""
                SELECT
                    jobs.*,
                    applications.status,
                    applications.application_date,
                    applications.follow_up_date

                FROM jobs

                JOIN applications
                    ON jobs.id = applications.job_id

                WHERE applications.status = ?

                ORDER BY jobs.created_at DESC
            """, (status,)).fetchall()

            return [dict(row) for row in rows]

    def close(self):
        """Reserved for future connection management."""
        pass
