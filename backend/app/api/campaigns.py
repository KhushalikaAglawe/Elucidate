from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.entities import Campaign, Criterion

from app.schemas.campaign import (
    CampaignCreate,
    CampaignResponse,
    CriterionResponse,
    CriteriaApproval,
    JDAnalysis
)

from app.agents.jd_agent import JDAgent


router = APIRouter(
    prefix="/campaigns",
    tags=["Hiring Campaigns"]
)


def find_campaign(campaign_id, db):

    campaign = db.get(Campaign, campaign_id)

    if campaign is None:

        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    return campaign


@router.post(
    "",
    response_model=CampaignResponse,
    status_code=201
)
def create_campaign(
    payload: CampaignCreate,
    db: Session = Depends(get_db)
):

    campaign = Campaign(**payload.model_dump())

    db.add(campaign)
    db.commit()
    db.refresh(campaign)

    return campaign


@router.get("", response_model=list[CampaignResponse])
def list_campaigns(db: Session = Depends(get_db)):

    return db.scalars(
        select(Campaign).order_by(
            Campaign.created_at.desc()
        )
    ).all()


@router.get(
    "/{campaign_id}",
    response_model=CampaignResponse
)
def get_campaign(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    return find_campaign(campaign_id, db)


@router.post(
    "/{campaign_id}/analyze-jd",
    response_model=JDAnalysis
)
def analyze_jd(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    campaign = find_campaign(campaign_id, db)

    if campaign.status == "READY":

        raise HTTPException(
            status_code=409,
            detail="Criteria are already approved"
        )

    description = campaign.job_description
    version = campaign.criteria_version

    db.rollback()

    try:

        result = JDAgent().analyze(description)

    except Exception:

        raise HTTPException(
            status_code=502,
            detail="JD analysis service unavailable. Retry."
        )

    campaign = find_campaign(campaign_id, db)

    if (
        campaign.status == "READY"
        or campaign.criteria_version != version
        or campaign.job_description != description
    ):

        raise HTTPException(
            status_code=409,
            detail="Campaign changed during analysis"
        )

    db.execute(
        delete(Criterion).where(
            Criterion.campaign_id == campaign_id,
            Criterion.criteria_version == version,
            Criterion.is_approved.is_(False)
        )
    )

    for item in result.criteria:

        db.add(
            Criterion(
                campaign_id=campaign_id,
                criteria_version=version,
                is_approved=False,
                **item.model_dump(
                    exclude={"source_excerpt"}
                )
            )
        )

    campaign.status = "CRITERIA_PENDING"

    db.commit()

    return result


@router.get(
    "/{campaign_id}/criteria",
    response_model=list[CriterionResponse]
)
def get_criteria(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    campaign = find_campaign(campaign_id, db)

    return db.scalars(
        select(Criterion).where(
            Criterion.campaign_id == campaign_id,
            Criterion.criteria_version
            == campaign.criteria_version
        )
    ).all()


@router.put(
    "/{campaign_id}/criteria",
    response_model=list[CriterionResponse]
)
def approve_criteria(
    campaign_id: str,
    payload: CriteriaApproval,
    db: Session = Depends(get_db)
):

    campaign = find_campaign(campaign_id, db)

    names = [
        item.name.strip().casefold()
        for item in payload.criteria
    ]

    if len(names) != len(set(names)):

        raise HTTPException(
            status_code=422,
            detail="Duplicate criteria"
        )

    if campaign.status == "READY":
        campaign.criteria_version += 1

    version = campaign.criteria_version

    db.execute(
        delete(Criterion).where(
            Criterion.campaign_id == campaign_id,
            Criterion.criteria_version == version,
            Criterion.is_approved.is_(False)
        )
    )

    approved = []

    for item in payload.criteria:

        criterion = Criterion(
            campaign_id=campaign_id,
            criteria_version=version,
            is_approved=True,
            **item.model_dump()
        )

        db.add(criterion)
        approved.append(criterion)

    campaign.status = "READY"

    db.commit()

    for criterion in approved:
        db.refresh(criterion)

    return approved
