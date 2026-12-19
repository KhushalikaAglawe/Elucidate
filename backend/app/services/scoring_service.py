from collections import Counter

from app.utils.evidence_validator import validate_evidence


POINTS = {
    "DEMONSTRATED": 1.0,
    "MENTIONED": 0.5,
    "TRANSFERABLE": 0.5
}


def calculate_evaluation(criteria, analysis, pages):

    counts = Counter(
        finding.criterion_id
        for finding in analysis.findings
    )

    findings_by_id = {
        finding.criterion_id: finding
        for finding in analysis.findings
    }

    total_weight = 0.0
    evidenced_weight = 0.0
    earned_weight = 0.0

    findings = []
    evidence_records = []

    strengths = []
    missing_information = []
    transferable_skills = []

    for criterion in criteria:

        criterion_id = criterion["id"]
        weight = float(criterion["weight"])

        total_weight += weight

        finding = findings_by_id.get(criterion_id)

        status = "UNKNOWN"
        evidence = None

        if finding and counts[criterion_id] == 1:

            status = finding.status

            if status in POINTS:

                evidence = validate_evidence(
                    finding.quote,
                    pages,
                    finding.page_number
                )

                if evidence is None:
                    status = "UNKNOWN"

        if evidence is not None:

            evidenced_weight += weight

            earned_weight += (
                POINTS[status] * weight
            )

            evidence_records.append({
                "criterion_id": criterion_id,
                **evidence
            })

        if status == "DEMONSTRATED":
            strengths.append(criterion["name"])

        elif status == "TRANSFERABLE":
            transferable_skills.append(criterion["name"])

        elif status in {
            "UNKNOWN",
            "NOT_EVIDENCED",
            "MENTIONED"
        }:

            missing_information.append(
                criterion["name"]
            )

        findings.append({
            "criterion_id": criterion_id,
            "criterion_name": criterion["name"],
            "category": criterion["category"],
            "weight": weight,
            "is_required": criterion["is_required"],
            "status": status,
            "evidence": evidence
        })

    technical_score = (
        round(
            earned_weight / evidenced_weight * 100,
            2
        )
        if evidenced_weight else None
    )

    evidence_coverage = (
        round(
            evidenced_weight / total_weight * 100,
            2
        )
        if total_weight else 0.0
    )

    summary = (
        f"{len(strengths)} criteria have direct documented "
        f"support. Evidence coverage is {evidence_coverage}%. "
        "Missing information requires recruiter review. "
        "The score reflects resume evidence, not verified "
        "ability or a hiring decision."
    )

    return {
        "technical_score": technical_score,
        "evidence_coverage": evidence_coverage,
        "criterion_findings": findings,
        "strengths": strengths,
        "missing_information": missing_information,
        "transferable_skills": transferable_skills,
        "summary": summary,
        "evidence_records": evidence_records
    }
