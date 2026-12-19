from fastapi.testclient import TestClient

from app.main import app
from app.db.session import SessionLocal
from app.models.entities import Resume


def check(response):

    if not response.is_success:

        raise RuntimeError(
            f"{response.request.method} "
            f"{response.request.url.path}: "
            f"HTTP {response.status_code} - {response.text}"
        )

    return response.json()


def main():

    with TestClient(app) as client:

        check(client.get("/health"))
        print("PASS: Backend health")

        campaigns = check(client.get("/campaigns"))

        campaign = next(
            (
                item for item in campaigns
                if item["status"] == "READY"
            ),
            None
        )

        assert campaign, "No approved campaign found"

        campaign_id = campaign["id"]
        base = f"/campaigns/{campaign_id}"

        print("PASS: Campaign management")

        criteria = check(client.get(
            f"{base}/criteria"
        ))

        assert criteria, "No criteria found"

        print("PASS: JD criteria")

        candidates = check(client.get(
            f"{base}/candidates"
        ))

        assert candidates, "No candidates found"

        print("PASS: Candidate intake")

        status = check(client.get(
            f"{base}/status"
        ))

        assert status["status"] == "COMPLETED", status

        print("PASS: Batch analysis")

        recommendations = check(client.get(
            f"{base}/recommendations"
        ))

        evaluated = recommendations["candidates"]

        assert evaluated, "No candidate evaluations found"

        assert len(evaluated) == len(candidates), (
            "Some candidates do not have current evaluations"
        )

        print("PASS: Candidate recommendations")

        verified_count = 0

        for candidate in evaluated:

            score = candidate["technical_score"]
            coverage = candidate["evidence_coverage"]

            assert score is None or 0 <= score <= 100
            assert 0 <= coverage <= 100

            assert candidate["decision"] == "HUMAN_REVIEW_REQUIRED"

            detail = check(client.get(
                f"{base}/candidates/"
                f"{candidate['candidate_id']}/evaluation"
            ))

            with SessionLocal() as db:

                resume = db.query(Resume).filter(
                    Resume.candidate_id == candidate["candidate_id"]
                ).first()

                assert resume is not None

                pages = resume.page_texts or [
                    {
                        "page_number": None,
                        "text": resume.raw_text
                    }
                ]

                for evidence in detail["evidence"]:

                    assert evidence["validation_status"] == "VERIFIED"

                    valid_source = any(
                        page.get("page_number") == evidence["page_number"]
                        and page["text"][
                            evidence["start_char"]:evidence["end_char"]
                        ] == evidence["original_excerpt"]
                        for page in pages
                    )

                    assert valid_source, "Invalid evidence source"

                    verified_count += 1

        assert verified_count > 0, (
            "No verified evidence found. Review role criteria "
            "and synthetic resume analysis."
        )

        print("PASS: Technical scoring")
        print("PASS: Source evidence verification")
        print("PASS: Human review requirement")

        feasibility = check(client.get(
            f"{base}/feasibility"
        ))

        assert sum(
            feasibility["counts"].values()
        ) == len(candidates)

        print("PASS: Business feasibility")

        simulations = check(client.get(
            f"{base}/simulations"
        ))

        assert simulations, "Run What-If simulation first"

        print("PASS: Simulation persistence")

        brief = check(client.get(
            f"{base}/brief"
        ))

        assert brief["total_candidates"] == len(candidates)

        print("PASS: Hiring Manager Brief")

        platforms = check(client.get(
            f"{base}/platforms"
        ))

        assert platforms["platforms"]

        print("PASS: Platform recommendations")

        posting = check(client.get(
            f"{base}/job-post"
        ))

        assert posting["job_post_text"]
        assert not posting["criteria_version_stale"]

        print("PASS: AI generated and saved job posting")

        print("\n====================================")
        print("ELUCIDATE END-TO-END TEST SUCCESSFUL")
        print("====================================")

        print("Campaign:", campaign["job_title"])
        print("Total candidates:", len(candidates))
        print("Evaluated candidates:", len(evaluated))
        print("Verified evidence:", verified_count)
        print("Saved simulations:", len(simulations))


if __name__ == "__main__":
    main()
