from app.services.feasibility_service import assess_pool


def find_constraint_options(profiles, salary_max, notice_max):

    baseline = assess_pool(
        profiles,
        salary_max,
        notice_max
    )

    options = []

    candidates = [
        candidate
        for candidate, _ in profiles
    ]

    if salary_max is not None:

        salary_options = sorted({
            candidate.expected_salary_inr
            for candidate in candidates
            if candidate.expected_salary_inr is not None
            and candidate.expected_salary_inr > salary_max
        })

        for salary in salary_options:

            revised = assess_pool(
                profiles,
                salary,
                notice_max
            )

            gain = (
                revised["counts"]["WITHIN_LIMITS"]
                - baseline["counts"]["WITHIN_LIMITS"]
            )

            documented_gain = (
                revised["documented_and_feasible"]
                - baseline["documented_and_feasible"]
            )

            if gain > 0:

                options.append({
                    "constraint": "SALARY_BUDGET",
                    "current_value": salary_max,
                    "proposed_value": salary,
                    "increase": salary - salary_max,
                    "unit": "INR_PER_YEAR",
                    "feasible_gain": gain,
                    "documented_feasible_gain": documented_gain
                })

    if notice_max is not None:

        notice_options = sorted({
            candidate.notice_period_days
            for candidate in candidates
            if candidate.notice_period_days is not None
            and candidate.notice_period_days > notice_max
        })

        for notice in notice_options:

            revised = assess_pool(
                profiles,
                salary_max,
                notice
            )

            gain = (
                revised["counts"]["WITHIN_LIMITS"]
                - baseline["counts"]["WITHIN_LIMITS"]
            )

            documented_gain = (
                revised["documented_and_feasible"]
                - baseline["documented_and_feasible"]
            )

            if gain > 0:

                options.append({
                    "constraint": "NOTICE_PERIOD",
                    "current_value": notice_max,
                    "proposed_value": notice,
                    "increase": notice - notice_max,
                    "unit": "DAYS",
                    "feasible_gain": gain,
                    "documented_feasible_gain": documented_gain
                })

    best_options = []

    for constraint in ["SALARY_BUDGET", "NOTICE_PERIOD"]:

        matching = [
            item for item in options
            if item["constraint"] == constraint
        ]

        matching.sort(
            key=lambda item: (
                -item["documented_feasible_gain"],
                -item["feasible_gain"],
                item["increase"]
            )
        )

        if matching:
            best_options.append(matching[0])

    best_options.sort(
        key=lambda item: (
            -item["documented_feasible_gain"],
            -item["feasible_gain"]
        )
    )

    return best_options


def simulate_constraints(
    profiles,
    original_salary,
    original_notice,
    proposed_salary,
    proposed_notice
):

    baseline = assess_pool(
        profiles,
        original_salary,
        original_notice
    )

    revised = assess_pool(
        profiles,
        proposed_salary,
        proposed_notice
    )

    baseline_ids = {
        item["candidate_id"]
        for item in baseline["candidates"]
        if item["status"] == "WITHIN_LIMITS"
    }

    revised_ids = {
        item["candidate_id"]
        for item in revised["candidates"]
        if item["status"] == "WITHIN_LIMITS"
    }

    gain = len(revised_ids) - len(baseline_ids)

    options = find_constraint_options(
        profiles,
        original_salary,
        original_notice
    )

    if options:

        best = options[0]

        if best["constraint"] == "SALARY_BUDGET":

            recommendation = (
                f"Review increasing the annual salary cap "
                f"from INR {best['current_value']:,} "
                f"to INR {best['proposed_value']:,}. "
                f"This scenario adds "
                f"{best['feasible_gain']} candidates within limits."
            )

        else:

            recommendation = (
                f"Review increasing the maximum notice period "
                f"from {best['current_value']} to "
                f"{best['proposed_value']} days. "
                f"This scenario adds "
                f"{best['feasible_gain']} candidates within limits."
            )

    else:

        recommendation = (
            "No single-constraint relaxation produced a "
            "confirmed gain in the current applicant pool. "
            "Review missing information, combined constraints "
            "and approved role requirements."
        )

    return {
        "baseline": baseline,
        "revised": revised,
        "feasible_gain": gain,
        "documented_feasible_gain": (
            revised["documented_and_feasible"]
            - baseline["documented_and_feasible"]
        ),
        "newly_feasible_candidate_ids": sorted(
            revised_ids - baseline_ids
        ),
        "no_longer_feasible_candidate_ids": sorted(
            baseline_ids - revised_ids
        ),
        "constraint_options": options,
        "recommendation": recommendation,
        "human_review_required": True
    }
