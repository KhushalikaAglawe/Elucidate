import csv

from decimal import Decimal, InvalidOperation
from io import StringIO

from app.models.entities import Candidate


def parse_optional_integer(value):

    if value is None:
        return None

    value = str(value).strip()

    if value.lower() in {
        "", "-", "—", "unknown", "n/a", "null"
    }:
        return None

    try:
        number = Decimal(value)

        if (
            not number.is_finite()
            or number < 0
            or number != number.to_integral_value()
        ):
            raise ValueError(
                "Expected a non-negative integer"
            )

        return int(number)

    except InvalidOperation:
        raise ValueError("Invalid numeric value")


def update_intake_status(candidate):

    salary_known = candidate.expected_salary_inr is not None
    notice_known = candidate.notice_period_days is not None

    if salary_known and notice_known:
        candidate.intake_status = "COMPLETE"

    elif salary_known or notice_known:
        candidate.intake_status = "PARTIAL"

    else:
        candidate.intake_status = "UNKNOWN"


def import_intake_csv(db, campaign_id, content):

    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("CSV must use UTF-8 encoding")

    reader = csv.DictReader(StringIO(text))

    if not reader.fieldnames:
        raise ValueError("CSV has no headers")

    results = []

    for row_number, raw_row in enumerate(reader, start=2):

        try:

            row = {
                key.strip().lower(): (value or "").strip()
                for key, value in raw_row.items()
                if key is not None
            }

            candidate_id = row.get("candidate_id", "")
            email = row.get("email", "").lower()

            query = db.query(Candidate).filter(
                Candidate.campaign_id == campaign_id
            )

            candidate = None

            if candidate_id:

                candidate = query.filter(
                    Candidate.id == candidate_id
                ).first()

                if candidate is None:
                    raise ValueError("Candidate ID not found")

                if email and email != (
                    candidate.email or ""
                ).lower():
                    raise ValueError(
                        "Candidate ID and email mismatch"
                    )

            elif email:

                matches = query.filter(
                    Candidate.email == email
                ).all()

                if len(matches) != 1:
                    raise ValueError(
                        "Missing or ambiguous candidate match"
                    )

                candidate = matches[0]

            else:
                raise ValueError(
                    "Candidate ID or email is required"
                )

            salary = parse_optional_integer(
                row.get("expected_salary_inr")
            )

            notice = parse_optional_integer(
                row.get("notice_period_days")
            )

            if salary is not None:
                candidate.expected_salary_inr = salary

            if notice is not None:
                candidate.notice_period_days = notice

            if row.get("name"):
                candidate.name = row["name"]

            update_intake_status(candidate)

            db.commit()

            results.append({
                "row": row_number,
                "candidate_id": candidate.id,
                "status": "MATCHED",
                "intake_status": candidate.intake_status
            })

        except ValueError as error:

            db.rollback()

            results.append({
                "row": row_number,
                "status": "NEEDS_REVIEW",
                "reason": str(error)
            })

    return {
        "total_rows": len(results),
        "matched": sum(
            item["status"] == "MATCHED"
            for item in results
        ),
        "needs_review": sum(
            item["status"] == "NEEDS_REVIEW"
            for item in results
        ),
        "results": results
    }
