import json

from fastapi.testclient import TestClient

from app.main import app


def check(response):

    if not response.is_success:
        raise RuntimeError(
            f"HTTP {response.status_code}: {response.text}"
        )

    return response.json()


def main():

    with TestClient(app) as client:

        campaigns = check(
            client.get("/campaigns")
        )

        if not campaigns:
            raise RuntimeError("No campaigns found")

        campaign = next(
            (
                item for item in campaigns
                if item["status"] == "READY"
            ),
            campaigns[0]
        )

        campaign_id = campaign["id"]

        print("\nTEST 1: Hiring Manager Brief")

        brief = check(client.get(
            f"/campaigns/{campaign_id}/brief"
        ))

        print(json.dumps(brief, indent=2))

        print("PASS: Hiring Manager Brief")

        print("\nTEST 2: Platform Recommendations")

        platforms = check(client.get(
            f"/campaigns/{campaign_id}/platforms"
        ))

        assert platforms["platforms"]

        for platform in platforms["platforms"]:

            print(
                platform["platform"],
                "-",
                platform["reason"]
            )

        print("PASS: Platform Recommendations")

        print("\nTEST 3: AI Job Posting Generation")
        print("Waiting for Groq response...", flush=True)

        result = check(client.post(
            f"/campaigns/{campaign_id}/job-post",
            json={
                "company_name": "Elucidate Demo Company"
            }
        ))

        assert result["job_post_text"]

        print("\nGENERATED JOB POST")
        print(result["job_post_text"])

        print("\nREFINEMENT SUGGESTIONS")
        print(result["jd_refinement_suggestions"])

        print("\nVALIDATION WARNINGS")
        print(result["validation_warnings"])

        print("\nPASS: Job Posting Generation")

        print("\nTEST 4: Saved Job Post")

        saved = check(client.get(
            f"/campaigns/{campaign_id}/job-post"
        ))

        assert saved["job_post_text"] == result["job_post_text"]

        print("PASS: Job Post Persistence")

        print("\nB09 AND B10 COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
