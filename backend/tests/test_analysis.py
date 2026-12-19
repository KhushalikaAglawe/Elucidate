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

        campaigns = check(client.get("/campaigns"))

        campaign = next(
            (
                item for item in campaigns
                if item["status"] == "READY"
            ),
            None
        )

        if campaign is None:
            raise RuntimeError(
                "No READY campaign found. Approve JD criteria first."
            )

        campaign_id = campaign["id"]

        print("Campaign:", campaign["job_title"])

        candidates = check(client.get(
            f"/campaigns/{campaign_id}/candidates"
        ))

        print("Candidates:", len(candidates))

        if not candidates:
            raise RuntimeError("Run tests.test_intake first")

        print("\nStarting Groq resume analysis...", flush=True)
        print("Please wait for batch processing.", flush=True)

        job = check(client.post(
            f"/campaigns/{campaign_id}/analyze"
        ))

        status = check(client.get(
            f"/campaigns/{campaign_id}/status",
            params={"job_id": job["job_id"]}
        ))

        print("\nANALYSIS STATUS")
        print(json.dumps(status, indent=2))

        recommendations = check(client.get(
            f"/campaigns/{campaign_id}/recommendations"
        ))

        print("\nCANDIDATE RECOMMENDATIONS")

        for candidate in recommendations["candidates"]:

            print("\nCandidate:", candidate["name"])
            print("Technical score:", candidate["technical_score"])
            print("Evidence coverage:", candidate["evidence_coverage"])
            print("Strengths:", candidate["strengths"])
            print("Needs clarification:", candidate["missing_information"])

            detail = check(client.get(
                f"/campaigns/{campaign_id}/candidates/"
                f"{candidate['candidate_id']}/evaluation"
            ))

            print("Verified excerpts:")

            for evidence in detail["evidence"]:
                print("-", evidence["original_excerpt"])

        if status["status"] != "COMPLETED":
            raise RuntimeError(
                "Batch did not fully complete. Check status above."
            )

        print("\nB06 COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
