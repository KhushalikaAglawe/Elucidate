from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services.feasibility_service import evaluate_constraints

from app.models.entities import (
    Campaign,
    Criterion,
    Candidate,
    AnalysisJob,
    Evaluation,
    Evidence
)

from app.services.analysis_service import (
    run_analysis_job,
    start_lock,
    utc_now
)


router = APIRouter(
    prefix="/campaigns",
    tags=["Candidate Intelligence"]
)


def job_response(job):

    return {
        "job_id": job.id,
        "campaign_id": job.campaign_id,
        "status": job.status,
        "total_candidates": job.total_candidates,
        "completed_count": job.completed_count,
        "failed_count": job.failed_count,
        "error_message": job.error_message
    }


@router.post("/{campaign_id}/analyze", status_code=202)
def analyze_campaign(
    campaign_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):

    with start_lock:

        campaign = db.get(Campaign, campaign_id)

        if campaign is None:
            raise HTTPException(404, "Campaign not found")

        approved_count = db.query(Criterion).filter(
            Criterion.campaign_id == campaign_id,
            Criterion.criteria_version == campaign.criteria_version,
            Criterion.is_approved.is_(True)
        ).count()

        if not approved_count:
            raise HTTPException(
                400,
                "Approve job criteria before analysis"
            )

        active_job = db.query(AnalysisJob).filter(
            AnalysisJob.campaign_id == campaign_id,
            AnalysisJob.status == "PROCESSING"
        ).first()

        if active_job:
            return job_response(active_job)

        candidates = db.query(Candidate).filter(
            Candidate.campaign_id == campaign_id
        ).all()

        if not candidates:
            raise HTTPException(400, "Upload resumes first")

        version = campaign.criteria_version
        completed_ids = {
            row[0] for row in db.query(Evaluation.candidate_id).join(
                Candidate, Candidate.id == Evaluation.candidate_id
            ).filter(
                Candidate.campaign_id == campaign_id,
                Candidate.analysis_status == "COMPLETED",
                Evaluation.criteria_version == version
            ).all()
        }
        candidates = [candidate for candidate in candidates if candidate.id not in completed_ids]
        if not candidates:
            raise HTTPException(409, "All candidates already evaluated for this criteria version. Revise criteria or upload new resumes.")
        candidate_ids = [candidate.id for candidate in candidates]

        job = AnalysisJob(
            campaign_id=campaign_id,
            status="PROCESSING",
            total_candidates=len(candidate_ids),
            completed_count=0,
            failed_count=0,
            started_at=utc_now()
        )

        db.add(job)

        for candidate in candidates:
            candidate.analysis_status = "PROCESSING"

        db.commit()
        db.refresh(job)

        background_tasks.add_task(
            run_analysis_job,
            campaign_id,
            job.id,
            candidate_ids,
            version
        )

        return job_response(job)


@router.get("/{campaign_id}/status")
def analysis_status(
    campaign_id: str,
    job_id: str | None = None,
    db: Session = Depends(get_db)
):

    query = db.query(AnalysisJob).filter(
        AnalysisJob.campaign_id == campaign_id
    )

    if job_id:
        query = query.filter(AnalysisJob.id == job_id)

    job = query.order_by(
        AnalysisJob.created_at.desc()
    ).first()

    if not job:
        raise HTTPException(404, "Analysis not started")

    return job_response(job)


def evaluation_response(candidate, evaluation, campaign):

    feasibility = evaluate_constraints(
        candidate,
        campaign.salary_max_inr,
        campaign.maximum_notice_days
    )

    score = evaluation.technical_score
    coverage = evaluation.evidence_coverage or 0

    documented_support = (
        round(score * coverage / 100, 2)
        if score is not None else 0
    )

    return {
        "candidate_id": candidate.id,
        "name": candidate.name,
        "analysis_status": candidate.analysis_status,
        "evaluation_id": evaluation.id,
        "criteria_version": evaluation.criteria_version,
        "technical_score": score,
        "evidence_coverage": coverage,
        "documented_support": documented_support,
        "feasibility_status": feasibility["status"],
        "business_feasibility": feasibility,
        "strengths": evaluation.strengths,
        "missing_information": evaluation.missing_information,
        "transferable_skills": evaluation.transferable_skills,
        "criterion_findings": evaluation.criterion_findings,
        "summary": evaluation.summary,
        "decision": "HUMAN_REVIEW_REQUIRED"
    }


@router.get("/{campaign_id}/recommendations")
def candidate_recommendations(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    campaign = db.get(Campaign, campaign_id)

    if not campaign:
        raise HTTPException(404, "Campaign not found")

    rows = db.query(
        Candidate,
        Evaluation
    ).join(
        Evaluation,
        Evaluation.candidate_id == Candidate.id
    ).filter(
        Candidate.campaign_id == campaign_id,
        Candidate.analysis_status == "COMPLETED",
        Evaluation.criteria_version == campaign.criteria_version
    ).all()

    results = [
        evaluation_response(candidate, evaluation, campaign)
        for candidate, evaluation in rows
    ]

    results.sort(
        key=lambda item: item["documented_support"],
        reverse=True
    )

    return {
        "campaign_id": campaign_id,
        "evaluated_candidates": len(results),
        "ordering": "DOCUMENTED_EVIDENCE_SUPPORT",
        "human_review_required": True,
        "candidates": results
    }


@router.get("/{campaign_id}/candidates/{candidate_id}/evaluation")
def candidate_evaluation(
    campaign_id: str,
    candidate_id: str,
    db: Session = Depends(get_db)
):

    campaign = db.get(Campaign, campaign_id)
    candidate = db.get(Candidate, candidate_id)

    if (
        campaign is None
        or candidate is None
        or candidate.campaign_id != campaign_id
    ):
        raise HTTPException(404, "Candidate not found")

    evaluation = db.query(Evaluation).filter(
        Evaluation.candidate_id == candidate_id,
        Evaluation.criteria_version == campaign.criteria_version
    ).first()

    if not evaluation or candidate.analysis_status != "COMPLETED":
        raise HTTPException(404, "No completed evaluation for current criteria")

    result = evaluation_response(candidate, evaluation, campaign)

    evidence = db.query(Evidence).filter(
        Evidence.evaluation_id == evaluation.id
    ).all()

    result["evidence"] = [
        {
            "criterion_id": item.criterion_id,
            "original_excerpt": item.original_excerpt,
            "page_number": item.page_number,
            "start_char": item.start_char,
            "end_char": item.end_char,
            "validation_status": item.validation_status
        }
        for item in evidence
    ]

    return result
