# VeriGuard AI – TruthEngine | Implementation Report

**Official Problem Statement:** AI-01 – Preventing Unsupported Claims from Driving Actions  
**Date:** 2026-12-19

---

## 1. Summary of Completed Upgrades

1. **Atomic Claim Extraction (`agents/claim_extractor.py`)**
   - Decomposes compound statements (`"X, including A and B"`, `"X, such as A and B"`, multi-sentence paragraphs, bullets) into structured `AtomicClaim` objects (`claim_id`, `original_text`, `normalized_text`, `extracted_conditions`).
   - Clean singular/plural grammar handling (`"Train fare is eligible for reimbursement."`, `"Hotel accommodation is eligible for reimbursement."`).

2. **Robust Verdict Normalization (`core/verdict.py`)**
   - Zero unsafe substring matching; handles `"Not Supported"`, `"Unsupported"`, `"Partially Supported"`, `"Misleading"`, `"Unverified"`, `"Conflicting"`, dict payloads, and unknowns (defaults to `NEEDS_REVIEW`).
   - Downgrades `SUPPORTED` → `NEEDS_REVIEW` when `has_conflict=True`.

3. **Page-Level Evidence Traceability & OCR (`core/models.py`, `core/pdf_processor.py`)**
   - Added `evidence_id`, `extraction_method` (`TEXT`/`OCR`), `expiry_date`, `superseded_status`, and configurable `max_pdf_size_mb` (default `25 MB`).
   - Preserves 1-based PDF page numbers strictly per page; never fabricates dates or page numbers.
   - Graceful per-page Tesseract OCR fallback (`OCR_UNAVAILABLE` warning when Tesseract binary is absent).

4. **Multi-Document Conflict Detection (`agents/conflict_detector.py`)**
   - Detects `CONTRADICTION`, `OUTDATED_INFO` (expiry/superseded), `UNCERTAIN_PRECEDENCE` (multiple dates/versions), `CONDITIONAL_ELIGIBILITY`, and `PARTIAL_SUPPORT` without silently discarding older documents or inventing conflicts.

5. **Evidence-Grounded Claim Correction (`agents/claim_corrector.py`)**
   - Separates `supported_portion`, `contradicted_portion`, `unsupported_portion`, `required_conditions`, `evidence_citations`, and `unanswered_questions`.
   - Returns `"Unable to produce an evidence-backed correction. Human review is required."` whenever no safe correction can be grounded in supporting evidence.

6. **Intelligent Deterministic Action Guard (`agents/action_guard.py`)**
   - Implements all four decisions: **`ALLOWED`**, **`PARTIALLY ALLOWED`**, **`BLOCKED`**, **`HUMAN REVIEW REQUIRED`**.
   - Supports `indivisible=True/False` for multi-claim requests and emits per-claim `ClaimGuardDecision` records (`claim_id`, `decision`, `reason`, `evidence_references`, `unresolved_conditions`, `timestamp`).
   - 100% deterministic Python — LLM output can never override Action Guard.

7. **8-Node LangGraph Workflow (`agents/workflow.py`)**
   - `document_processing` → `claim_extraction` → `evidence_retrieval` → `verification` → `conflict_detection` → `action_guard` → *(conditional)* `human_review` → `final_report`.
   - Typed `WorkflowState`, bounded `max_steps=20`, per-node error capture, and `execution_trace`.

8. **SQLite 9-Table Persistence (`database/db.py`)**
   - Tables: `documents`, `evidence_chunks`, `verification_runs`, `claims`, `evidence_links`, `document_conflicts`, `review_queue`, `review_decisions`, `audit_logs` + `schema_migrations`.
   - Foreign keys, WAL mode, atomic transactions, SHA-256 deduplication, and zero API keys stored.

9. **Reproducible 3-PDF Synthetic Demo (`demo/`)**
   - `demo/create_demo_scenario.py` generates 3 clearly labeled `[SYNTHETIC DEMO DOCUMENT]` PDFs in `demo/docs/`:
     - `Old_Competition_Travel_Policy_2024.pdf` (v1.0, expired/superseded)
     - `Updated_Competition_Travel_Policy_2026.pdf` (v2.0, student train fare + prohibited exceptions)
     - `Eligibility_Conditions_Addendum.pdf` (v2.1, approved event & pre-approval conditions)
   - `demo/run_demo.py` runs end-to-end against an isolated temp DB/vector index.

10. **Frontend Integration (`ui/verify.py`, `ui/styles.py`, `integrations/verification_adapter.py`)**
    - Preserves existing light-theme SaaS UI, sidebar, and branding.
    - Added `PARTIALLY ALLOWED` badge, `Indivisible Action` toggle, **Per-Claim Action Guard Decisions** expander, **Evidence-Grounded Correction Details** expander, and `extraction_method` (`TEXT`/`OCR`) display on citations.

---

## 2. Actual Execution & Test Status

| Check | Status | Notes |
| :--- | :--- | :--- |
| `python -m compileall -q .` | **PASSED** | Exit code 0. |
| `python -m pytest tests/ -v` | **PASSED** | **`64 passed in 7.93s`**, 0 failures, 0 warnings (mocked external APIs; zero paid calls). |
| `python demo/run_demo.py` | **PASSED** | 3 synthetic PDFs ingested, 3 atomic claims extracted, conflict detected (`UNCERTAIN_PRECEDENCE`), full 8-node LangGraph trace executed. |
| Live Gemini API verification | **NOT RUN** | `GEMINI_API_KEY` not configured in environment. |
| Live Olostep web research | **NOT RUN** | `OLOSTEP_API_KEY` not configured in environment. |
| Live Tesseract OCR on scanned image | **NOT RUN** | Tesseract binary not installed on this Windows host (graceful fallback verified). |
| Native FAISS `_swigfaiss.pyd` load | **BLOCKED BY OS POLICY** | Windows Application Control blocks `_swigfaiss.pyd`; persistent `numpy-cosine-fallback` is active and tested. |

---

## 3. Windows Setup & Run Instructions

```bash
# Install dependencies
python -m pip install -r requirements.txt

# Optional: configure Gemini / Olostep / Tesseract path
copy .env.example .env

# Run automated tests
python -m compileall .
python -m pytest tests/ -v

# Run reproducible synthetic 3-PDF demo
python demo/run_demo.py

# Launch Streamlit app
python -m streamlit run app.py --server.port 8501
```

**Optional Tesseract OCR (Windows):** Install the UB Mannheim Windows Tesseract build to `C:\Program Files\Tesseract-OCR\tesseract.exe` and set `TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe` in `.env`.

---

## 4. Known Limitations

1. **Windows Application Control blocks `_swigfaiss.pyd`:** `core/vector_store.py` uses the persistent `numpy-cosine-fallback` transparently on this machine; on machines without that policy, native `faiss.IndexFlatIP` activates automatically.
2. **Offline deterministic verifier vs LLM verifier:** Without `GEMINI_API_KEY`, the deterministic lexical/antonym/numeric/condition verifier runs locally — broad exception sentences containing `"not"` can still be sensitive in high-overlap clauses (mitigated to `coverage >= 0.65` for negation polarity). For production semantic nuance, configure `GEMINI_API_KEY` or `sentence-transformers`.
3. **No authentication backend:** Reviewer identity comes from the editable session profile label (`Demo User` by default).
4. **No real external actions executed:** Action Guard strictly produces decision objects (`ALLOWED` / `PARTIALLY ALLOWED` / `BLOCKED` / `HUMAN REVIEW REQUIRED`).
