from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    UploadFile
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.models.entities import (
    Campaign,
    Candidate,
    Resume
)

from app.schemas.candidate import (
    CandidateResponse,
    CandidateIntakeUpdate
)

from app.utils.resume_parser import (
    parse_resume,
    MAX_RESUME_SIZE
)

from app.services.intake_service import (
    import_intake_csv,
    update_intake_status
)


router = APIRouter(
    prefix="/campaigns",
    tags=["Candidate Intake"]
)


def require_campaign(db, campaign_id):

    campaign = db.query(Campaign).filter(
        Campaign.id == campaign_id
    ).first()

    if not campaign:
        raise HTTPException(
            status_code=404,
            detail="Campaign not found"
        )

    return campaign


@router.post("/{campaign_id}/resumes")
async def upload_resumes(
    campaign_id: str,
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db)
):

    require_campaign(db, campaign_id)

    if len(files) > 20:
        raise HTTPException(
            status_code=400,
            detail="Maximum 20 resumes per batch"
        )

    results = []

    for file in files:

        filename = Path(
            file.filename or "resume"
        ).name

        try:

            content = await file.read(
                MAX_RESUME_SIZE + 1
            )

            parsed = parse_resume(
                filename,
                content
            )

            duplicate = db.query(Resume).join(
                Candidate,
                Resume.candidate_id == Candidate.id
            ).filter(
                Candidate.campaign_id == campaign_id,
                Resume.file_hash == parsed["file_hash"]
            ).first()

            if duplicate:

                results.append({
                    "filename": filename,
                    "status": "DUPLICATE",
                    "candidate_id": duplicate.candidate_id
                })

                continue

            email = parsed.pop("email")

            candidate = Candidate(
                campaign_id=campaign_id,
                name=Path(filename).stem,
                email=email,
                intake_status="UNKNOWN",
                analysis_status="PENDING"
            )

            db.add(candidate)
            db.flush()

            resume = Resume(
                candidate_id=candidate.id,
                **parsed
            )

            db.add(resume)
            db.commit()

            results.append({
                "filename": filename,
                "candidate_id": candidate.id,
                "resume_id": resume.id,
                "status": "UPLOADED"
            })

        except Exception as error:

            db.rollback()

            results.append({
                "filename": filename,
                "status": "FAILED",
                "reason": str(error)
            })

        finally:
            await file.close()

    return {
        "total_files": len(results),
        "uploaded": sum(
            item["status"] == "UPLOADED"
            for item in results
        ),
        "duplicates": sum(
            item["status"] == "DUPLICATE"
            for item in results
        ),
        "failed": sum(
            item["status"] == "FAILED"
            for item in results
        ),
        "results": results
    }


@router.get("/{campaign_id}/candidates")
def list_candidates(
    campaign_id: str,
    db: Session = Depends(get_db)
):

    require_campaign(db, campaign_id)

    candidates = db.query(Candidate).filter(
        Candidate.campaign_id == campaign_id
    ).all()

    results = []

    for candidate in candidates:

        data = CandidateResponse.model_validate(
            candidate
        ).model_dump()

        resume = db.query(Resume).filter(
            Resume.candidate_id == candidate.id
        ).first()

        data["resume_id"] = resume.id if resume else None
        data["filename"] = resume.filename if resume else None

        results.append(data)

    return results


@router.post("/{campaign_id}/intake")
async def upload_candidate_intake(
    campaign_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    require_campaign(db, campaign_id)

    try:

        if not (file.filename or "").lower().endswith(".csv"):
            raise HTTPException(
                status_code=400,
                detail="CSV file required"
            )

        content = await file.read(1024 * 1024 + 1)

        if len(content) > 1024 * 1024:
            raise HTTPException(
                status_code=400,
                detail="CSV exceeds 1 MB limit"
            )

        return import_intake_csv(
            db,
            campaign_id,
            content
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    finally:
        await file.close()


@router.patch("/{campaign_id}/candidates/{candidate_id}/intake")
def update_candidate_intake(
    campaign_id: str,
    candidate_id: str,
    payload: CandidateIntakeUpdate,
    db: Session = Depends(get_db)
):

    candidate = db.query(Candidate).filter(
        Candidate.id == candidate_id,
        Candidate.campaign_id == campaign_id
    ).first()

    if not candidate:
        raise HTTPException(
            status_code=404,
            detail="Candidate not found"
        )

    for key, value in payload.model_dump(
        exclude_unset=True
    ).items():

        if key == "name" and not value:
            continue

        setattr(candidate, key, value)

    update_intake_status(candidate)

    db.commit()
    db.refresh(candidate)

    return CandidateResponse.model_validate(candidate)
