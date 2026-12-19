from app.models.entities import Candidate, Evaluation


def evaluate_constraints(candidate, salary_max, notice_max):

    salary = candidate.expected_salary_inr
    notice = candidate.notice_period_days

    blockers = []
    missing_information = []
    constraints = {}

    if salary_max is None:

        constraints["salary"] = "NOT_CONFIGURED"

    elif salary is None:

        constraints["salary"] = "UNKNOWN"
        missing_information.append("Expected annual salary")

    elif salary > salary_max:

        constraints["salary"] = "OUTSIDE_LIMIT"
        blockers.append("SALARY_BUDGET")

    else:

        constraints["salary"] = "WITHIN_LIMIT"


    if notice_max is None:

        constraints["notice_period"] = "NOT_CONFIGURED"

    elif notice is None:

        constraints["notice_period"] = "UNKNOWN"
        missing_information.append("Notice period")

    elif notice > notice_max:

        constraints["notice_period"] = "OUTSIDE_LIMIT"
        blockers.append("NOTICE_PERIOD")

    else:

        constraints["notice_period"] = "WITHIN_LIMIT"


    if blockers:

        status = "OUTSIDE_LIMITS"

    elif missing_information:

        status = "UNKNOWN"

    elif salary_max is None and notice_max is None:

        status = "NOT_CONFIGURED"

    else:

        status = "WITHIN_LIMITS"

    return {
        "status": status,
        "expected_salary_inr": salary,
        "notice_period_days": notice,
        "constraints": constraints,
        "blockers": blockers,
        "missing_information": missing_information
    }


def technical_readiness(evaluation):

    if evaluation is None:

        return "NOT_ANALYZED"

    findings = evaluation.criterion_findings or []

    required = [
        finding for finding in findings
        if finding.get("is_required")
    ]

    if not required:

        return "REVIEW_REQUIRED"

    if all(
        finding.get("status") == "DEMONSTRATED"
        for finding in required
    ):

        return "REQUIRED_CRITERIA_DOCUMENTED"

    return "REVIEW_REQUIRED"


def load_candidate_profiles(db, campaign):

    candidates = db.query(Candidate).filter(
        Candidate.campaign_id == campaign.id
    ).all()

    evaluations = db.query(Evaluation).join(
        Candidate,
        Candidate.id == Evaluation.candidate_id
    ).filter(
        Candidate.campaign_id == campaign.id,
        Candidate.analysis_status == "COMPLETED",
        Evaluation.criteria_version == campaign.criteria_version
    ).all()

    evaluation_map = {
        item.candidate_id: item
        for item in evaluations
    }

    return [
        (
            candidate,
            evaluation_map.get(candidate.id)
        )
        for candidate in candidates
    ]


def assess_pool(profiles, salary_max, notice_max):

    counts = {
        "WITHIN_LIMITS": 0,
        "OUTSIDE_LIMITS": 0,
        "UNKNOWN": 0,
        "NOT_CONFIGURED": 0
    }

    bottlenecks = {
        "SALARY_BUDGET": 0,
        "NOTICE_PERIOD": 0
    }

    missing_data = {
        "expected_salary": 0,
        "notice_period": 0
    }

    documented_and_feasible = 0
    results = []

    for candidate, evaluation in profiles:

        result = evaluate_constraints(
            candidate,
            salary_max,
            notice_max
        )

        readiness = technical_readiness(evaluation)

        counts[result["status"]] += 1

        for blocker in result["blockers"]:
            bottlenecks[blocker] += 1

        if candidate.expected_salary_inr is None:
            missing_data["expected_salary"] += 1

        if candidate.notice_period_days is None:
            missing_data["notice_period"] += 1

        if (
            result["status"] == "WITHIN_LIMITS"
            and readiness == "REQUIRED_CRITERIA_DOCUMENTED"
        ):

            documented_and_feasible += 1

        results.append({
            "candidate_id": candidate.id,
            "name": candidate.name,
            "technical_readiness": readiness,
            "technical_score": (
                evaluation.technical_score
                if evaluation else None
            ),
            "evidence_coverage": (
                evaluation.evidence_coverage
                if evaluation else None
            ),
            **result
        })

    return {
        "salary_max_inr": salary_max,
        "maximum_notice_days": notice_max,
        "total_candidates": len(profiles),
        "counts": counts,
        "documented_and_feasible": documented_and_feasible,
        "bottlenecks": bottlenecks,
        "missing_data": missing_data,
        "candidates": results,
        "human_review_required": True
    }
