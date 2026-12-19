from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.llm_client import LLMClient
from app.db.session import get_db

from app.models.entities import Campaign, Criterion

from app.schemas.job_post import JobPostRequest

from app.agents.job_post_agent import JobPostAgent

from app.services.brief_service import generate_manager_brief
from app.services.platform_service import recommend_platforms


router = APIRouter(
    prefix="/campaigns",
    tags=["Hiring Manager and Publishing"]
)


def require_campaign(db, campaign_id):

    campaign = db.get(Campaign, campaign_id)

    if not campaign:
        raise HTTPException(404, "Campaign not found")

    return campaign


@router.get("/{campaign_id}/brief")
def manager_brief(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    campaign = require_campaign(db, campaign_id)

    return generate_manager_brief(
        db,
        campaign
    )


@router.get("/{campaign_id}/platforms")
def platform_recommendations(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    campaign = require_campaign(db, campaign_id)

    return {
        "campaign_id": campaign_id,
        "recommendation_method": "ROLE_BASED_HEURISTIC",
        "platforms": recommend_platforms(
            campaign.job_title,
            campaign.employment_type
        ),
        "note": (
            "Suggested channels only. Confirm current "
            "posting terms, eligibility and pricing."
        )
    }


@router.post("/{campaign_id}/job-post")
def generate_job_post(
    campaign_id: str,
    payload: JobPostRequest,
    db: Session = Depends(get_db)
):

    campaign = require_campaign(db, campaign_id)

    criteria = db.query(Criterion).filter(
        Criterion.campaign_id == campaign_id,
        Criterion.criteria_version == campaign.criteria_version,
        Criterion.is_approved.is_(True)
    ).all()

    if campaign.status != "READY" or not criteria:
        raise HTTPException(409, "Approve role criteria before generating a job post")

    version = campaign.criteria_version

    role = {
        "job_title": campaign.job_title,
        "job_description": campaign.job_description,
        "location": campaign.location,
        "employment_type": campaign.employment_type,
        "salary_min_inr": campaign.salary_min_inr,
        "salary_max_inr": campaign.salary_max_inr,
        "maximum_notice_days": campaign.maximum_notice_days,
        "approved_criteria": [
            {
                "name": item.name,
                "description": item.description,
                "is_required": item.is_required
            }
            for item in criteria
        ]
    }

    brief = generate_manager_brief(
        db,
        campaign
    )

    db.rollback()

    client = None

    try:

        client = LLMClient()

        agent = JobPostAgent(client)

        content = agent.generate(role)

    except Exception as error:

        print(
            "Job post generation failed:",
            type(error).__name__
        )

        raise HTTPException(
            status_code=502,
            detail="AI job post generation failed"
        )

    finally:

        if client:

            try:
                client.close()
            except Exception:
                pass

    campaign = require_campaign(db, campaign_id)

    if (
        campaign.criteria_version != version
        or campaign.job_description != role["job_description"]
    ):

        raise HTTPException(
            409,
            "Role requirements changed. Generate again."
        )

    requirements = [
        item["name"]
        for item in role["approved_criteria"]
        if item["is_required"]
    ]

    preferred = [
        item["name"]
        for item in role["approved_criteria"]
        if not item["is_required"]
    ]

    salary_min = role["salary_min_inr"]
    salary_max = role["salary_max_inr"]

    warnings = content["validation_warnings"]

    lines = [
        role["job_title"],
        "",
        content["role_summary"]
    ]

    if payload.company_name:

        lines.append(
            f"Company: {payload.company_name}"
        )

    else:

        warnings.append(
            "Company name must be supplied before publishing."
        )

    if role["location"]:

        lines.append(
            f"Location: {role['location']}"
        )

    else:

        warnings.append("Confirm job location.")

    if role["employment_type"]:

        lines.append(
            f"Employment type: {role['employment_type']}"
        )

    if (
        salary_min is not None
        and salary_max is not None
        and salary_min <= salary_max
    ):

        lines.append(
            f"Annual compensation: INR "
            f"{salary_min:,} to {salary_max:,}"
        )

    elif salary_max is not None and salary_min is None:

        lines.append(
            f"Annual compensation: Up to INR {salary_max:,}"
        )

    elif salary_min is not None and salary_max is None:

        lines.append(
            f"Annual compensation: From INR {salary_min:,}"
        )

    else:

        warnings.append(
            "Confirm compensation details before publishing."
        )

    if content["responsibilities"]:

        lines.extend([
            "",
            "Responsibilities"
        ])

        lines.extend(
            f"- {item['text']}"
            for item in content["responsibilities"]
        )

    if requirements:

        lines.extend([
            "",
            "Required qualifications"
        ])

        lines.extend(
            f"- {item}" for item in requirements
        )

    else:

        warnings.append(
            "Approve required qualifications before publishing."
        )

    if preferred:

        lines.extend([
            "",
            "Preferred qualifications"
        ])

        lines.extend(
            f"- {item}" for item in preferred
        )

    if role["maximum_notice_days"] is not None:

        lines.extend([
            "",
            "Availability",
            (
                f"Preferred joining availability: within "
                f"{role['maximum_notice_days']} days."
            )
        ])

    if payload.application_instructions:

        lines.extend([
            "",
            "How to apply",
            payload.application_instructions
        ])

    else:

        warnings.append(
            "Add a verified application channel before publishing."
        )

    result = {
        "campaign_id": campaign_id,
        "criteria_version": version,
        "job_title": role["job_title"],
        "role_summary": content["role_summary"],
        "summary_evidence": content["summary_evidence"],
        "responsibilities": content["responsibilities"],
        "required_qualifications": requirements,
        "preferred_qualifications": preferred,
        "job_post_text": "\n".join(lines),
        "platform_recommendations": recommend_platforms(
            role["job_title"],
            role["employment_type"]
        ),
        "jd_refinement_suggestions": brief["recommended_actions"],
        "validation_warnings": warnings,
        "publication_status": (
            "INCOMPLETE_DRAFT"
            if warnings else "READY_FOR_RECRUITER_REVIEW"
        ),
        "human_review_required": True
    }

    campaign.generated_job_post = result

    db.commit()

    return result


@router.get("/{campaign_id}/job-post")
def get_job_post(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    campaign = require_campaign(db, campaign_id)

    if not campaign.generated_job_post:

        raise HTTPException(
            404,
            "Job post has not been generated"
        )

    result = dict(campaign.generated_job_post)

    result["criteria_version_stale"] = (
        result.get("criteria_version")
        != campaign.criteria_version
    )

    return result
