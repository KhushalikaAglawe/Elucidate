from app.services.feasibility_service import (
    load_candidate_profiles,
    assess_pool
)

from app.services.simulation_service import (
    find_constraint_options
)


def generate_manager_brief(db, campaign):

    profiles = load_candidate_profiles(
        db,
        campaign
    )

    assessment = assess_pool(
        profiles,
        campaign.salary_max_inr,
        campaign.maximum_notice_days
    )

    options = find_constraint_options(
        profiles,
        campaign.salary_max_inr,
        campaign.maximum_notice_days
    )

    counts = assessment["counts"]
    bottlenecks = assessment["bottlenecks"]
    missing = assessment["missing_data"]

    insights = []
    action_items = []

    if bottlenecks["SALARY_BUDGET"]:

        insights.append(
            f"{bottlenecks['SALARY_BUDGET']} candidates "
            "have salary expectations above the configured cap."
        )

        action_items.append(
            "Discuss compensation flexibility with the hiring manager."
        )

    if bottlenecks["NOTICE_PERIOD"]:

        insights.append(
            f"{bottlenecks['NOTICE_PERIOD']} candidates "
            "exceed the maximum notice period."
        )

        action_items.append(
            "Review the urgency of the joining-date requirement."
        )

    if missing["expected_salary"]:

        action_items.append(
            f"Confirm expected salary for "
            f"{missing['expected_salary']} candidates."
        )

    if missing["notice_period"]:

        action_items.append(
            f"Confirm notice period for "
            f"{missing['notice_period']} candidates."
        )

    if campaign.salary_max_inr is None:

        action_items.append(
            "Agree on an annual salary budget."
        )

    if campaign.maximum_notice_days is None:

        action_items.append(
            "Clarify the maximum acceptable notice period."
        )

    if not profiles:

        action_items.append(
            "Upload resumes before drawing candidate-pool conclusions."
        )

    analyzed = sum(
        evaluation is not None
        for _, evaluation in profiles
    )

    if analyzed < len(profiles):

        action_items.append(
            "Complete the pending technical evaluations."
        )

    if options:

        best = options[0]

        action_items.append(
            f"Review the {best['constraint']} scenario "
            f"that adds {best['feasible_gain']} candidates "
            "within the configured limits."
        )

    if not insights:

        insights.append(
            "No measured salary or notice-period violations "
            "were identified in the available data."
        )

    summary = (
        f"{len(profiles)} candidates are in the current pool; "
        f"{analyzed} have current technical evaluations. "
        f"{counts['WITHIN_LIMITS']} are within configured "
        f"business constraints, "
        f"{counts['OUTSIDE_LIMITS']} exceed at least one "
        f"constraint, and "
        f"{counts['UNKNOWN'] + counts['NOT_CONFIGURED']} "
        "require further constraint information."
    )

    return {
        "campaign_id": campaign.id,
        "job_title": campaign.job_title,
        "executive_summary": summary,
        "total_candidates": len(profiles),
        "analyzed_candidates": analyzed,
        "documented_and_feasible": (
            assessment["documented_and_feasible"]
        ),
        "business_feasibility": counts,
        "bottlenecks": bottlenecks,
        "missing_data": missing,
        "key_insights": insights,
        "recommended_actions": action_items,
        "constraint_options": options,
        "limitations": [
            "Based on the uploaded applicant pool.",
            "Missing information does not establish unsuitability.",
            "Resume evidence is not independent credential verification.",
            "All hiring decisions require human review."
        ]
    }
