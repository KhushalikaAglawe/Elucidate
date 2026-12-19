# Elucidate – Core integrity patch

This is an incremental patch for the uploaded Elucidate_Audit.zip source, not a new application. It preserves the six pages and local SQLite database. Stop both servers and review any uncommitted edits before replacing files. After extracting, run from backend:

    source .venv/bin/activate
    python -m scripts.backup_db
    python -m tests.test_core_integrity

The backup utility copies the configured local SQLite DB outside the repository. It does not delete the source. The test uses a temporary database and mock JD extraction. Restart with python -m uvicorn app.main:app --reload. Startup runs an additive source_excerpt migration; re-running it is safe. Existing criteria without excerpts stay null, not invented. Keep backups private (they may contain candidate personal information).

## Changes
- Store verified JD excerpts with criteria; allow recruiter correction and new approved versions.
- Block revisions during active batch; mark candidates pending when criteria change; keep prior approved criteria/evaluations.
- Only analyze candidates without a completed evaluation of the current criteria version (or failed/pending). Prevent stale detail access.
- Show documented support (fit × coverage), strengths and unmet evidence needs; human review remains mandatory.
- Prevent explicitly invalid campaign IDs from silently selecting another campaign.
- Persist chosen employment type for new campaigns; unknown existing values stay unknown.
- Reject unrecognized scenario fields; show actual revised limits and documented/feasible count; retain scenario criteria version.
- Require approved criteria for job post generation, and clear stale saved drafts from the preview.
- Warn that demo resumes should be synthetic. Salary/notice are declared via intake, not assumed from resumes.

## Acceptance test (synthetic data only)
1. New campaign: Data Analyst, 400000–700000 INR annual, 30 days. JD: Python, SQL, Excel, Pandas required; Power BI preferred; relevant experience 1–3 years.
2. Generate criteria; compare to JD. Add omitted skills, verify exact excerpts, approve.
3. Upload 3 synthetic resumes and enter intake data: A 650000/20 days, B 850000/45 days, C missing salary/notice.
4. Run analysis, inspect verified excerpts and missing requirements. Refresh the page; the results should persist. Previously completed candidates should not rerun.
5. Simulate 900000/60 days. Expected business-feasible counts 1 → 2, unknown 1; original constraints stay unchanged. Technical suitability is separate.
6. Generate draft; check every approved required skill appears; verify platform recommendations and a real application channel before any actual publication.
7. Revise a criterion; approve v2; candidates need new analysis. Old approved records remain in DB, old draft is flagged stale.
8. Restart backend and verify persistence.

## Limits
- Single-user local demo: no authentication, access control, encrypted database, complete privacy deletion/retention process, or tamper-proof audit log. The full extracted resume text is persisted and processed by an external model. Do not expose the server publicly or upload real resumes. Rotate keys previously shared and keep .env outside Git. Existing evaluation history overwritten before this patch cannot be recovered here.
- Current record stores one evaluation per candidate and criteria version. The patch avoids repeating completed evaluations; it does not implement immutable event sourcing or a complete multi-user audit system.
- Source matching confirms text occurrence, not truth or real skills. AI extraction can still omit or misinterpret criteria; recruiter review is essential.
- Live API and browser interaction not tested in the audit environment; local offline API checks, Python/JS syntax and Vite build passed. Tailwind CDN is still used in the original frontend.
