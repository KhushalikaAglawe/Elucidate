cd ~/Desktop/Elucidate

cat > README.md <<'EOF'
# Elucidate

### Evidence-Driven Hiring Intelligence

**Beyond resume matching. Understand the evidence,
evaluate the constraints, and make informed hiring decisions.**

Elucidate is a human-in-the-loop AI recruitment agent
developed for the SuperKreatives Buildathon.

## The Problem

Recruitment is not simply a skill-matching problem.

A technically suitable candidate may exceed the hiring
budget, have a longer notice period, or provide insufficient
evidence of essential qualifications.

Conventional resume matching scores can obscure these
distinctions and create misleading recommendations.

## Our Solution

Elucidate separates recruitment intelligence into three
independent dimensions:

| Dimension | Purpose |
|---|---|
| Technical Fit | Evaluates documented alignment with approved requirements |
| Evidence Coverage | Measures how much of the evaluation is supported by resume evidence |
| Business Feasibility | Evaluates declared compensation and notice period against hiring constraints |

Missing information remains unknown rather than becoming
an automatic rejection.

## Core Features

### 1. Recruitment Dashboard
Centralized visibility into recruitment campaigns,
candidate pools, and review requirements.

### 2. Campaign Workspace
AI-powered job description analysis, editable evaluation
criteria, source excerpts, scoring weights, human approval,
and criteria versioning.

### 3. Candidate Intake
Batch PDF and DOCX resume ingestion with supplementary
candidate-declared compensation and availability data.

### 4. Candidate Intelligence
Evidence-grounded evaluations, verified resume excerpts,
strengths, missing information, and documented support.

### 5. Hiring What-If Simulator
Explore salary and notice period trade-offs without
modifying the original campaign constraints.

### 6. Reports & Publishing
Hiring manager alignment briefs, AI-generated job
advertisement drafts, and role-based platform recommendations.

## What Makes Elucidate Different?

- Separates technical fit from business feasibility.
- Validates AI-generated evidence against extracted source text.
- Preserves unknown information instead of assuming failure.
- Identifies hiring bottlenecks through scenario simulation.
- Maintains criteria version history.
- Keeps recruitment decisions under human supervision.

## System Workflow

```mermaid
flowchart TD
    A[Job Description] --> B[AI Criteria Extraction]
    B --> C[Recruiter Review and Approval]
    C --> D[Batch Resume Intake]
    D --> E[AI Evidence Extraction]
    E --> F[Python Evidence Validation]
    F --> G[Deterministic Scoring]
    G --> H[Candidate Intelligence]
    H --> I[Business Feasibility]
    I --> J[What-If Simulator]
    J --> K[Hiring Manager Brief]
    C --> L[Job Posting Generation]
    L --> M[Platform Recommendations]
```

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, JavaScript, Tailwind CSS, Vite |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy |
| AI | Groq API |
| Validation | Pydantic |
| Document Processing | PyMuPDF, python-docx |
| Version Control | Git and GitHub |

## Local Setup

### Prerequisites

- Python 3.12
- Node.js and npm
- Valid Groq API key

### Backend

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Configure the Groq API key in `backend/.env`.

Start the backend:

```bash
python -m uvicorn app.main:app --port 8000
```

Swagger API documentation:
http://127.0.0.1:8000/docs

### Frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173

## Testing

Run the backend integrity regression suite:

```bash
cd backend
python -m tests.test_core_integrity
```

Build the frontend:

```bash
cd frontend
npm run build
```

## Responsible AI and Data Privacy

Elucidate is a decision-support system, not an autonomous
hiring authority.

- Recruiters approve evaluation criteria.
- Evidence matching supports traceability, not proof of ability.
- Missing information requires human clarification.
- Technical scores do not constitute hiring decisions.
- Job advertisements require human review before publication.

Demonstrations should use synthetic candidate data only.

Never commit API keys, resumes, personal information,
database files, or private backups.

## Current Limitations

- This is a local, single-user buildathon MVP.
- Production authentication and access control are not implemented.
- Live AI functionality requires valid API credentials.
- Resume extraction and AI interpretation can contain errors.
- Complete immutable audit logging and privacy lifecycle
  management remain future work.
- Job platform recommendations do not automatically publish jobs.

## Developer

**Khushalika Aglawe**

Computer Science and Engineering  
G H Raisoni College of Engineering, Nagpur

Built for **SuperKreatives Buildathon 2026**.
EOF