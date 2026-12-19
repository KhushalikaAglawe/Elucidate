
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    Column,
    String,
    Integer,
    Float,
    Text,
    DateTime,
    Boolean,
    ForeignKey,
    JSON,
    UniqueConstraint,
    CheckConstraint
)

from app.db.base import Base


def generate_id():
    return str(uuid4())


def utc_now():
    return datetime.now(timezone.utc)


# ==========================================
# 1. HIRING CAMPAIGN
# ==========================================

class Campaign(Base):
    __tablename__ = "campaigns"

    id = Column(String(36), primary_key=True, default=generate_id)

    job_title = Column(String(150), nullable=False)
    job_description = Column(Text, nullable=False)

    location = Column(String(150))
    employment_type = Column(String(50))

    salary_min_inr = Column(Integer)
    salary_max_inr = Column(Integer)
    maximum_notice_days = Column(Integer)

    criteria_version = Column(Integer, default=1, nullable=False)

    status = Column(String(30), default="DRAFT", nullable=False)

    generated_job_post = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=utc_now, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "salary_min_inr >= 0",
            name="check_min_salary"
        ),
        CheckConstraint(
            "salary_max_inr >= salary_min_inr",
            name="check_salary_range"
        ),
        CheckConstraint(
            "maximum_notice_days >= 0",
            name="check_campaign_notice"
        ),
    )


# ==========================================
# 2. EVALUATION CRITERIA
# ==========================================

class Criterion(Base):
    __tablename__ = "criteria"

    id = Column(String(36), primary_key=True, default=generate_id)

    campaign_id = Column(
        String(36),
        ForeignKey("campaigns.id"),
        nullable=False,
        index=True
    )

    name = Column(String(150), nullable=False)
    category = Column(String(50), nullable=False)
    description = Column(Text)
    source_excerpt = Column(Text, nullable=True)

    weight = Column(Float, default=1.0, nullable=False)

    is_required = Column(Boolean, default=True, nullable=False)
    is_approved = Column(Boolean, default=False, nullable=False)

    criteria_version = Column(Integer, default=1, nullable=False)

    created_at = Column(DateTime, default=utc_now, nullable=False)

    __table_args__ = (
        CheckConstraint("weight >= 0", name="check_criterion_weight"),
    )


# ==========================================
# 3. CANDIDATES
# ==========================================

class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(String(36), primary_key=True, default=generate_id)

    campaign_id = Column(
        String(36),
        ForeignKey("campaigns.id"),
        nullable=False,
        index=True
    )

    name = Column(String(150))
    email = Column(String(255), index=True)

    expected_salary_inr = Column(Integer, nullable=True)
    notice_period_days = Column(Integer, nullable=True)

    intake_status = Column(
        String(30),
        default="UNKNOWN",
        nullable=False
    )

    analysis_status = Column(
        String(30),
        default="PENDING",
        nullable=False
    )

    created_at = Column(DateTime, default=utc_now, nullable=False)

    __table_args__ = (
        CheckConstraint(
            "expected_salary_inr >= 0",
            name="check_expected_salary"
        ),
        CheckConstraint(
            "notice_period_days >= 0",
            name="check_candidate_notice"
        ),
    )


# ==========================================
# 4. RESUMES
# ==========================================

class Resume(Base):
    __tablename__ = "resumes"

    id = Column(String(36), primary_key=True, default=generate_id)

    candidate_id = Column(
        String(36),
        ForeignKey("candidates.id"),
        nullable=False,
        unique=True
    )

    filename = Column(String(255), nullable=False)
    file_type = Column(String(30), nullable=False)

    raw_text = Column(Text)

    page_texts = Column(JSON, default=list)

    page_count = Column(Integer)
    file_hash = Column(String(64))

    extraction_status = Column(
        String(30),
        default="PENDING",
        nullable=False
    )

    created_at = Column(DateTime, default=utc_now, nullable=False)


# ==========================================
# 5. BATCH ANALYSIS JOBS
# ==========================================

class AnalysisJob(Base):
    __tablename__ = "analysis_jobs"

    id = Column(String(36), primary_key=True, default=generate_id)

    campaign_id = Column(
        String(36),
        ForeignKey("campaigns.id"),
        nullable=False,
        index=True
    )

    total_candidates = Column(Integer, default=0)
    completed_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)

    status = Column(String(30), default="PENDING")

    error_message = Column(Text, nullable=True)

    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=utc_now, nullable=False)


# ==========================================
# 6. CANDIDATE EVALUATIONS
# ==========================================

class Evaluation(Base):
    __tablename__ = "evaluations"

    id = Column(String(36), primary_key=True, default=generate_id)

    candidate_id = Column(
        String(36),
        ForeignKey("candidates.id"),
        nullable=False,
        index=True
    )

    analysis_job_id = Column(
        String(36),
        ForeignKey("analysis_jobs.id"),
        nullable=True
    )

    criteria_version = Column(Integer, default=1, nullable=False)

    technical_score = Column(Float, nullable=True)
    evidence_coverage = Column(Float, nullable=True)

    feasibility_status = Column(
        String(30),
        default="UNKNOWN"
    )

    criterion_findings = Column(JSON, default=list)
    strengths = Column(JSON, default=list)
    missing_information = Column(JSON, default=list)
    transferable_skills = Column(JSON, default=list)

    summary = Column(Text)

    created_at = Column(DateTime, default=utc_now, nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "candidate_id",
            "criteria_version",
            name="unique_candidate_evaluation_version"
        ),
        CheckConstraint(
            "technical_score BETWEEN 0 AND 100",
            name="check_technical_score"
        ),
        CheckConstraint(
            "evidence_coverage BETWEEN 0 AND 100",
            name="check_evidence_coverage"
        ),
    )


# ==========================================
# 7. SOURCE EVIDENCE
# ==========================================

class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(String(36), primary_key=True, default=generate_id)

    evaluation_id = Column(
        String(36),
        ForeignKey("evaluations.id"),
        nullable=False,
        index=True
    )

    resume_id = Column(
        String(36),
        ForeignKey("resumes.id"),
        nullable=False
    )

    criterion_id = Column(
        String(36),
        ForeignKey("criteria.id"),
        nullable=False
    )

    original_excerpt = Column(Text, nullable=False)

    page_number = Column(Integer, nullable=True)

    start_char = Column(Integer, nullable=True)
    end_char = Column(Integer, nullable=True)

    validation_status = Column(
        String(30),
        default="UNVERIFIED"
    )

    created_at = Column(DateTime, default=utc_now, nullable=False)


# ==========================================
# 8. HIRING SIMULATIONS
# ==========================================

class Simulation(Base):
    __tablename__ = "simulations"

    id = Column(String(36), primary_key=True, default=generate_id)

    campaign_id = Column(
        String(36),
        ForeignKey("campaigns.id"),
        nullable=False,
        index=True
    )

    scenario_name = Column(String(150), nullable=False)

    proposed_salary_max_inr = Column(Integer, nullable=True)
    proposed_notice_days = Column(Integer, nullable=True)

    baseline_feasible_count = Column(Integer, default=0)
    revised_feasible_count = Column(Integer, default=0)
    unknown_count = Column(Integer, default=0)

    results = Column(JSON, default=dict)

    recommendation = Column(Text)

    created_at = Column(DateTime, default=utc_now, nullable=False)
