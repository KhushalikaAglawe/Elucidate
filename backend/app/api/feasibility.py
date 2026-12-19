from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.models.entities import Campaign, Simulation

from app.schemas.simulation import SimulationRequest

from app.services.feasibility_service import (
    load_candidate_profiles,
    assess_pool
)

from app.services.simulation_service import (
    simulate_constraints,
    find_constraint_options
)


router = APIRouter(
    prefix="/campaigns",
    tags=["Hiring Feasibility"]
)


def get_campaign(db, campaign_id):

    campaign = db.get(Campaign, campaign_id)

    if not campaign:
        raise HTTPException(404, "Campaign not found")

    return campaign


@router.get("/{campaign_id}/feasibility")
def campaign_feasibility(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    campaign = get_campaign(db, campaign_id)

    profiles = load_candidate_profiles(
        db,
        campaign
    )

    result = assess_pool(
        profiles,
        campaign.salary_max_inr,
        campaign.maximum_notice_days
    )

    result["campaign_id"] = campaign.id

    result["constraint_options"] = find_constraint_options(
        profiles,
        campaign.salary_max_inr,
        campaign.maximum_notice_days
    )

    return result


@router.post("/{campaign_id}/simulate")
def simulate_campaign(
    campaign_id: str,
    payload: SimulationRequest,
    db: Session = Depends(get_db)
):

    campaign = get_campaign(db, campaign_id)

    profiles = load_candidate_profiles(
        db,
        campaign
    )

    salary = (
        payload.proposed_salary_max_inr
        if payload.proposed_salary_max_inr is not None
        else campaign.salary_max_inr
    )

    notice = (
        payload.proposed_notice_days
        if payload.proposed_notice_days is not None
        else campaign.maximum_notice_days
    )

    result = simulate_constraints(
        profiles,
        campaign.salary_max_inr,
        campaign.maximum_notice_days,
        salary,
        notice
    )

    result["criteria_version"] = campaign.criteria_version

    simulation = Simulation(
        campaign_id=campaign_id,
        scenario_name=payload.scenario_name,
        proposed_salary_max_inr=salary,
        proposed_notice_days=notice,
        baseline_feasible_count=(
            result["baseline"]["counts"]["WITHIN_LIMITS"]
        ),
        revised_feasible_count=(
            result["revised"]["counts"]["WITHIN_LIMITS"]
        ),
        unknown_count=(
            result["revised"]["counts"]["UNKNOWN"]
            + result["revised"]["counts"]["NOT_CONFIGURED"]
        ),
        results=result,
        recommendation=result["recommendation"]
    )

    db.add(simulation)
    db.commit()
    db.refresh(simulation)

    return {
        "simulation_id": simulation.id,
        "scenario_name": simulation.scenario_name,
        **result
    }


@router.get("/{campaign_id}/simulations")
def list_simulations(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    get_campaign(db, campaign_id)

    simulations = db.query(Simulation).filter(
        Simulation.campaign_id == campaign_id
    ).order_by(
        Simulation.created_at.desc()
    ).all()

    return [
        {
            "id": item.id,
            "created_at": item.created_at.isoformat(),
            "scenario_name": item.scenario_name,
            "proposed_salary_max_inr": item.proposed_salary_max_inr,
            "proposed_notice_days": item.proposed_notice_days,
            "baseline_feasible_count": item.baseline_feasible_count,
            "revised_feasible_count": item.revised_feasible_count,
            "unknown_count": item.unknown_count,
            "recommendation": item.recommendation,
            "results": item.results
        }
        for item in simulations
    ]
