"""Offline regression checks. Run: python -m tests.test_core_integrity
Uses a disposable SQLite database and a mocked JD model; never calls Groq.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

def main():
    with TemporaryDirectory() as tmp:
        from app.core import config
        config.DATABASE_URL = "sqlite:///" + str(Path(tmp) / "test.db")
        from app.db.init_db import init_db
        from app.db.session import engine, SessionLocal
        from app.models.entities import Campaign, Criterion, Candidate, Evaluation, AnalysisJob
        from app.schemas.campaign import JDAnalysis
        from app.main import app
        from fastapi.testclient import TestClient
        from sqlalchemy import text, inspect

        init_db()
        # Simulate an existing DB from the unpatched version.
        with engine.begin() as conn:
            conn.execute(text("ALTER TABLE criteria DROP COLUMN source_excerpt"))
            conn.execute(text("INSERT INTO campaigns (id,job_title,job_description,criteria_version,status,created_at) VALUES ('legacy','Legacy','Legacy requirements',1,'DRAFT',CURRENT_TIMESTAMP)"))
        init_db()
        init_db()
        assert "source_excerpt" in {c["name"] for c in inspect(engine).get_columns("criteria")}
        with SessionLocal() as db:
            assert db.get(Campaign, "legacy").job_title == "Legacy"
        print("PASS additive migration, existing rows and idempotency")

        with TestClient(app) as client:
            jd = "Hiring analyst: Python, SQL and Excel required. Power BI preferred."
            response = client.post("/campaigns", json={"job_title":"Analyst","job_description":jd,"employment_type":"Contract","salary_max_inr":700000,"maximum_notice_days":30})
            assert response.status_code == 201, response.text
            cid = response.json()["id"]
            base = f"/campaigns/{cid}"
            assert client.get(base).json()["employment_type"] == "Contract"
            def criterion(name, required=True, excerpt="Python, SQL and Excel required"):
                return {"name":name,"category":"SKILL","is_required":required,"weight":1,"source_excerpt":excerpt}
            draft = JDAnalysis(job_title="Analyst", role_summary="Hiring analyst", criteria=[criterion("Python"),criterion("SQL")], responsibilities=[],ambiguities=[],clarification_questions=[])
            with patch("app.api.campaigns.JDAgent.analyze", return_value=draft):
                assert client.post(base+"/analyze-jd").status_code == 200
            saved = client.get(base+"/criteria").json()
            assert len(saved) == 2 and saved[0]["source_excerpt"]
            invalid = client.put(base+"/criteria",json={"expected_version":1,"criteria":[criterion("Python",excerpt="invented quote")]})
            assert invalid.status_code == 422, invalid.text
            approved = [criterion("Python"),criterion("SQL"),criterion("Excel"),criterion("Power BI",False,"Power BI preferred")]
            assert client.put(base+"/criteria",json={"expected_version":1,"criteria":approved}).status_code == 200
            assert len(client.get(base+"/criteria").json()) == 4
            print("PASS source persistence, verification, recruiter-added criteria")

            with SessionLocal() as db:
                a=Candidate(campaign_id=cid,name="Synthetic A",expected_salary_inr=650000,notice_period_days=20,analysis_status="COMPLETED")
                b=Candidate(campaign_id=cid,name="Synthetic B",expected_salary_inr=850000,notice_period_days=45,analysis_status="PENDING")
                c=Candidate(campaign_id=cid,name="Synthetic C",analysis_status="PENDING")
                db.add_all([a,b,c]); db.flush()
                aid=a.id
                db.add(Evaluation(candidate_id=aid,criteria_version=1,technical_score=100,evidence_coverage=25))
                db.commit()
            rec = client.get(base+"/recommendations").json()["candidates"][0]
            assert rec["documented_support"] == 25
            simulation=client.post(base+"/simulate",json={"scenario_name":"Expanded","proposed_salary_max_inr":900000,"proposed_notice_days":60})
            assert simulation.status_code == 200, simulation.text
            result=simulation.json()
            assert result["baseline"]["counts"]["WITHIN_LIMITS"] == 1
            assert result["revised"]["counts"]["WITHIN_LIMITS"] == 2
            assert result["revised"]["counts"]["UNKNOWN"] == 1
            assert result["criteria_version"] == 1
            assert client.get(base).json()["salary_max_inr"] == 700000
            assert client.post(base+"/simulate",json={"salary":900000}).status_code == 422
            print("PASS documented support, simulator, unknown data, unchanged campaign and schema validation")
            with patch("app.api.analysis.run_analysis_job"):
                started=client.post(base+"/analyze")
            assert started.status_code == 202, started.text
            assert started.json()["total_candidates"] == 2
            blocked=client.put(base+"/criteria",json={"expected_version":1,"criteria":approved})
            assert blocked.status_code == 409
            with SessionLocal() as db:
                db.query(AnalysisJob).filter_by(campaign_id=cid).update({"status":"FAILED"})
                db.commit()
            revised=client.put(base+"/criteria",json={"expected_version":1,"criteria":approved})
            assert revised.status_code == 200, revised.text
            assert client.get(base).json()["criteria_version"] == 2
            assert client.get(base+"/recommendations").json()["evaluated_candidates"] == 0
            assert client.get(base+f"/candidates/{aid}/evaluation").status_code == 404
            with SessionLocal() as db:
                assert db.query(Evaluation).filter_by(candidate_id=aid,criteria_version=1).count() == 1
                assert db.query(Criterion).filter_by(campaign_id=cid,criteria_version=1).count() == 4
                assert db.get(Candidate,aid).analysis_status == "PENDING"
            print("PASS incremental analysis, active batch lock, version history, stale evaluation protection")
        engine.dispose()

if __name__ == "__main__":
    main()
