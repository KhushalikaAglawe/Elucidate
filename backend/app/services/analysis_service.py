import time

from datetime import datetime, timezone
from threading import Lock

from app.core.llm_client import LLMClient
from app.db.session import SessionLocal

from app.models.entities import (
    Campaign,
    Criterion,
    Candidate,
    Resume,
    AnalysisJob,
    Evaluation,
    Evidence
)

from app.agents.resume_agent import ResumeAgent
from app.services.scoring_service import calculate_evaluation


worker_lock = Lock()
start_lock = Lock()


def utc_now():
    return datetime.now(timezone.utc)


def recover_interrupted_jobs():

    with SessionLocal() as db:

        jobs = db.query(AnalysisJob).filter(
            AnalysisJob.status == "PROCESSING"
        ).all()

        for job in jobs:

            job.status = "FAILED"
            job.error_message = "Analysis interrupted by server restart"
            job.finished_at = utc_now()

            candidates = db.query(Candidate).filter(
                Candidate.campaign_id == job.campaign_id,
                Candidate.analysis_status == "PROCESSING"
            ).all()

            for candidate in candidates:
                candidate.analysis_status = "FAILED"

            job.failed_count = max(
                0,
                job.total_candidates - job.completed_count
            )

        db.commit()


def analyze_candidate(
    candidate_id,
    campaign_id,
    job_id,
    criteria_version,
    agent
):

    with SessionLocal() as db:

        campaign = db.get(Campaign, campaign_id)
        candidate = db.get(Candidate, candidate_id)

        if campaign is None or candidate is None:
            raise ValueError("Campaign or candidate not found")

        if campaign.criteria_version != criteria_version:
            raise ValueError("Criteria changed during analysis")

        resume = db.query(Resume).filter(
            Resume.candidate_id == candidate_id
        ).first()

        if resume is None:
            raise ValueError("Resume not available")

        approved = db.query(Criterion).filter(
            Criterion.campaign_id == campaign_id,
            Criterion.criteria_version == criteria_version,
            Criterion.is_approved.is_(True)
        ).all()

        criteria = [
            {
                "id": item.id,
                "name": item.name,
                "category": item.category,
                "description": item.description,
                "weight": item.weight,
                "is_required": item.is_required
            }
            for item in approved
        ]

        if not criteria:
            raise ValueError("No approved criteria")

        pages = resume.page_texts or [
            {
                "page_number": None,
                "text": resume.raw_text
            }
        ]

        resume_id = resume.id
        candidate_name = candidate.name

    analysis = agent.analyze(
        criteria,
        pages,
        candidate_name
    )

    result = calculate_evaluation(
        criteria,
        analysis,
        pages
    )

    evidence_records = result.pop("evidence_records")

    with SessionLocal() as db:

        campaign = db.get(Campaign, campaign_id)

        if campaign is None:
            raise ValueError("Campaign removed")

        if campaign.criteria_version != criteria_version:
            raise ValueError("Criteria changed during analysis")

        job = db.get(AnalysisJob, job_id)
        candidate = db.get(Candidate, candidate_id)

        if not job or job.status != "PROCESSING":
            return

        if not candidate or candidate.analysis_status != "PROCESSING":
            return

        if job.completed_count + job.failed_count >= job.total_candidates:
            return

        evaluation = db.query(Evaluation).filter(
            Evaluation.candidate_id == candidate_id,
            Evaluation.criteria_version == criteria_version
        ).first()

        if evaluation is None:

            evaluation = Evaluation(
                candidate_id=candidate_id,
                analysis_job_id=job_id,
                criteria_version=criteria_version
            )

            db.add(evaluation)
            db.flush()

        else:

            db.query(Evidence).filter(
                Evidence.evaluation_id == evaluation.id
            ).delete(synchronize_session=False)

        evaluation.analysis_job_id = job_id

        for key, value in result.items():
            setattr(evaluation, key, value)

        evaluation.feasibility_status = "UNKNOWN"

        db.flush()

        for evidence in evidence_records:

            db.add(Evidence(
                evaluation_id=evaluation.id,
                resume_id=resume_id,
                **evidence
            ))

        candidate = db.get(Candidate, candidate_id)
        candidate.analysis_status = "COMPLETED"

        job = db.get(AnalysisJob, job_id)
        job.completed_count += 1

        db.commit()


def mark_failed(candidate_id, job_id, error):

    with SessionLocal() as db:

        candidate = db.get(Candidate, candidate_id)
        job = db.get(AnalysisJob, job_id)

        if not job or job.status != "PROCESSING":
            return

        if not candidate or candidate.analysis_status != "PROCESSING":
            return

        if job.completed_count + job.failed_count >= job.total_candidates:
            return

        candidate.analysis_status = "FAILED"

        if job:

            job.failed_count += 1

            job.error_message = (
                f"Candidate analysis failed: "
                f"{type(error).__name__}"
            )

        db.commit()

    print(
        "Candidate analysis failed:",
        candidate_id,
        type(error).__name__
    )


def run_analysis_job(
    campaign_id,
    job_id,
    candidate_ids,
    criteria_version
):

    with worker_lock:

        client = None

        try:

            client = LLMClient()
            agent = ResumeAgent(client)

            for index, candidate_id in enumerate(candidate_ids):

                if index:
                    time.sleep(7)

                try:

                    analyze_candidate(
                        candidate_id,
                        campaign_id,
                        job_id,
                        criteria_version,
                        agent
                    )

                except Exception as error:

                    mark_failed(
                        candidate_id,
                        job_id,
                        error
                    )

        except Exception as error:

            for candidate_id in candidate_ids:

                with SessionLocal() as db:

                    candidate = db.get(
                        Candidate,
                        candidate_id
                    )

                    unfinished = (
                        candidate is not None
                        and candidate.analysis_status == "PROCESSING"
                    )

                if unfinished:

                    mark_failed(
                        candidate_id,
                        job_id,
                        error
                    )

        finally:

            if client:

                try:
                    client.close()
                except Exception:
                    pass

            with SessionLocal() as db:

                job = db.get(AnalysisJob, job_id)

                if job and job.status == "PROCESSING":

                    if job.completed_count == job.total_candidates:
                        job.status = "COMPLETED"

                    elif job.completed_count > 0:
                        job.status = "PARTIAL"

                    else:
                        job.status = "FAILED"

                    job.finished_at = utc_now()

                    db.commit()
