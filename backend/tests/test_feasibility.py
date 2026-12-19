import json

from types import SimpleNamespace
from fastapi.testclient import TestClient

from app.main import app

from app.services.feasibility_service import (
    evaluate_constraints,
    assess_pool
)

from app.services.simulation_service import simulate_constraints


def check(response):

    if not response.is_success:
        raise RuntimeError(
            f"HTTP {response.status_code}: {response.text}"
        )

    return response.json()


def main():

    a = SimpleNamespace(
        id="A",
        name="Candidate A",
        expected_salary_inr=750000,
        notice_period_days=15
    )

    b = SimpleNamespace(
        id="B",
        name="Candidate B",
        expected_salary_inr=1200000,
        notice_period_days=60
    )

    c = SimpleNamespace(
        id="C",
        name="Candidate C",
        expected_salary_inr=None,
        notice_period_days=30
    )

    profiles = [
        (a, None),
        (b, None),
        (c, None)
    ]

    assert evaluate_constraints(
        a, 800000, 30
    )["status"] == "WITHIN_LIMITS"

    assert evaluate_constraints(
        b, 800000, 30
    )["status"] == "OUTSIDE_LIMITS"

    assert evaluate_constraints(
        c, 800000, 30
    )["status"] == "UNKNOWN"

    print("PASS: Individual feasibility calculations")

    baseline = assess_pool(
        profiles,
        800000,
        30
    )

    assert baseline["counts"]["WITHIN_LIMITS"] == 1

    simulation = simulate_constraints(
        profiles,
        800000,
        30,
        1200000,
        60
    )

    assert simulation["feasible_gain"] == 1

    assert simulation["revised"]["counts"]["WITHIN_LIMITS"] == 2

    assert simulation["revised"]["counts"]["UNKNOWN"] == 1

    assert simulation["newly_feasible_candidate_ids"] == ["B"]

    print("PASS: What-If simulator")
    print("PASS: Unknown information handling")
    print("PASS: Candidate impact detection")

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

        result = check(client.get(
            f"/campaigns/{campaign_id}/feasibility"
        ))

        print("\nCAMPAIGN FEASIBILITY")
        print(json.dumps(result["counts"], indent=2))

        result = check(client.post(
            f"/campaigns/{campaign_id}/simulate",
            json={
                "scenario_name": "Buildathon Demo",
                "proposed_salary_max_inr": 1200000,
                "proposed_notice_days": 60
            }
        ))

        print("\nSIMULATION RESULT")
        print("Baseline:", result["baseline"]["counts"])
        print("Revised:", result["revised"]["counts"])
        print("Feasible gain:", result["feasible_gain"])

        simulation_id = result["simulation_id"]

        history = check(client.get(
            f"/campaigns/{campaign_id}/simulations"
        ))

        assert any(
            item["id"] == simulation_id
            for item in history
        )

        print("PASS: Simulation history saved")

        recommendations = check(client.get(
            f"/campaigns/{campaign_id}/recommendations"
        ))

        for candidate in recommendations["candidates"]:
            assert "business_feasibility" in candidate

        print("PASS: Recommendation API integration")

        print("\nB07 AND B08 COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
