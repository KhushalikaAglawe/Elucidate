from io import BytesIO

from docx import Document
from fastapi.testclient import TestClient

from app.main import app


def create_resume(text):

    document = Document()

    for line in text.splitlines():
        document.add_paragraph(line)

    buffer = BytesIO()
    document.save(buffer)

    return buffer.getvalue()


def check(response):

    if not response.is_success:
        raise RuntimeError(
            f"HTTP {response.status_code}: {response.text}"
        )

    return response.json()


def main():

    with TestClient(app) as client:

        campaigns = check(client.get("/campaigns"))

        if not campaigns:
            raise RuntimeError("No campaigns found")

        campaign = next(
            (
                item for item in campaigns
                if item.get("status") == "READY"
            ),
            campaigns[0]
        )

        campaign_id = campaign["id"]

        print("\nCAMPAIGN:", campaign["job_title"])
        print("Campaign ID:", campaign_id)

        profiles = {
            "candidate.a@example.com": """
Synthetic Candidate A
candidate.a@example.com
3 years of backend development experience.
Skills: Python, FastAPI, SQL, REST API, Docker.
Developed REST APIs and SQL-based applications.
""",
            "candidate.b@example.com": """
Synthetic Candidate B
candidate.b@example.com
4 years of software development experience.
Skills: Python, FastAPI, PostgreSQL, Docker, Git.
Developed database-backed web services.
""",
            "candidate.c@example.com": """
Synthetic Candidate C
candidate.c@example.com
2 years of software development experience.
Skills: Java, Spring Boot, REST API.
Used Python for automation scripts.
"""
        }

        existing = check(client.get(
            f"/campaigns/{campaign_id}/candidates"
        ))

        existing_emails = {
            candidate["email"]
            for candidate in existing
        }

        files = []

        for index, (email, text) in enumerate(
            profiles.items(), start=1
        ):

            if email in existing_emails:
                continue

            files.append((
                "files",
                (
                    f"synthetic_candidate_{index}.docx",
                    create_resume(text),
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
            ))

        print("\nTEST 1: Batch Resume Upload")

        if files:

            result = check(client.post(
                f"/campaigns/{campaign_id}/resumes",
                files=files
            ))

            print(result)

            assert result["failed"] == 0, result

            print("PASS: Resume upload")

            duplicate = check(client.post(
                f"/campaigns/{campaign_id}/resumes",
                files=[files[0]]
            ))

            assert duplicate["duplicates"] == 1, duplicate

            print("PASS: Duplicate resume detection")

        else:
            print("Synthetic candidates already uploaded")

        print("\nTEST 2: Candidate Listing")

        candidates = check(client.get(
            f"/campaigns/{campaign_id}/candidates"
        ))

        demo_candidates = {
            candidate["email"]: candidate
            for candidate in candidates
            if candidate["email"] in profiles
        }

        assert len(demo_candidates) == 3

        print("PASS: All three synthetic candidates found")

        print("\nTEST 3: CSV Intake")

        csv_content = (
            "email,expected_salary_inr,notice_period_days\n"
            "candidate.a@example.com,750000,15\n"
            "candidate.b@example.com,1200000,60\n"
            "candidate.c@example.com,,30\n"
        )

        result = check(client.post(
            f"/campaigns/{campaign_id}/intake",
            files={
                "file": (
                    "candidate_intake.csv",
                    csv_content.encode(),
                    "text/csv"
                )
            }
        ))

        print(result)

        assert result["matched"] == 3, result

        print("PASS: CSV intake")

        print("\nTEST 4: Manual Candidate Update")

        candidate_id = demo_candidates[
            "candidate.c@example.com"
        ]["id"]

        result = check(client.patch(
            f"/campaigns/{campaign_id}/candidates/"
            f"{candidate_id}/intake",
            json={
                "name": "Synthetic Candidate C",
                "notice_period_days": 30,
                "expected_salary_inr": None
            }
        ))

        assert result["notice_period_days"] == 30
        assert result["expected_salary_inr"] is None
        assert result["intake_status"] == "PARTIAL"

        print("PASS: Manual update and unknown salary")

        print("\nFINAL CANDIDATE DATA\n")

        candidates = check(client.get(
            f"/campaigns/{campaign_id}/candidates"
        ))

        for candidate in candidates:

            if candidate["email"] not in profiles:
                continue

            print(
                candidate["email"],
                "| Salary:", candidate["expected_salary_inr"],
                "| Notice:", candidate["notice_period_days"],
                "| Intake:", candidate["intake_status"]
            )

        print("\nB05 COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
