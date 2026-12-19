# Elucidate
Evidence-driven AI recruitment and hiring feasibility intelligence agent.
cd ~/Desktop/Elucidate

cat > README.md <<'EOF'
# Elucidate — AI Hiring Intelligence

An explainable, human-in-the-loop AI recruitment agent
built for the SuperKreatives Buildathon.

## Overview

Elucidate helps recruitment teams evaluate resumes against
approved job requirements, identify business feasibility
constraints, and make evidence-informed hiring decisions.

Unlike conventional resume screening systems, Elucidate
separates technical suitability, evidence coverage, and
business feasibility rather than relying on a single
opaque matching score.

## Key Features

- Recruitment Dashboard
- AI-powered Job Description analysis
- Human-approved evaluation criteria
- Batch resume ingestion
- Supplementary salary and notice-period data intake
- Evidence-grounded candidate evaluation
- Technical suitability and evidence coverage scores
- Business feasibility assessment
- What-If Hiring Simulator
- Hiring Manager Alignment Brief
- AI-generated job advertisement drafts
- Job platform recommendations

## Core Innovation

### Hiring What-If Simulator

Recruiters can explore revised salary budgets and notice
period constraints to understand potential changes in
candidate feasibility without modifying the original
campaign constraints.

### Evidence-Based Evaluation

Candidate evaluations are designed to reference resume
evidence. Missing information is treated as unknown
rather than automatically classified as a failure.

## Architecture

Frontend: HTML, JavaScript, Tailwind CSS, Vite

Backend: Python, FastAPI, Pydantic

Database: SQLite

AI Provider: Groq

Document Processing: PyMuPDF, Pandas

## Project Structure

    Elucidate/
    ├── backend/
    │   ├── app/
    │   │   ├── agents/
    │   │   ├── api/
    │   │   ├── core/
    │   │   ├── db/
    │   │   ├── models/
    │   │   ├── schemas/
    │   │   ├── services/
    │   │   └── utils/
    │   ├── tests/
    │   ├── requirements.txt
    │   └── .env.example
    ├── frontend/
    │   ├── src/
    │   ├── index.html
    │   ├── campaign-workspace.html
    │   ├── candidate-intake.html
    │   ├── candidate-intelligence.html
    │   ├── hiring-simulator.html
    │   └── reports-publishing.html
    ├── docs/
    └── README.md

## Local Setup

### Backend

    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env

Configure the Groq API key in backend/.env.

Never commit API credentials.

Start the backend:

    python -m uvicorn app.main:app --port 8000

API documentation:

http://127.0.0.1:8000/docs

### Frontend

Open a separate terminal:

    cd frontend
    npm install
    npm run dev

Application:

http://localhost:5173

## Responsible AI

- Human approval of evaluation criteria
- No automatic candidate rejection
- Missing information remains unknown
- Evidence-based candidate explanations
- Separate technical and business assessments
- Human review before publishing job advertisements

Use synthetic resumes for demonstrations.
Personal candidate information must be protected.

## MVP Limitations

- External AI services require valid API credentials.
- Generated job postings require human review for
  completeness and accuracy.
- Candidate feasibility depends on available intake data.
- Job platform recommendations do not automatically
  publish advertisements.
- This MVP is not a production-certified hiring system.

## Developed By

Khushalika Aglawe

Computer Science and Engineering
G H Raisoni College of Engineering, Nagpur

SuperKreatives Buildathon 2026
EOF

echo "README created successfully"