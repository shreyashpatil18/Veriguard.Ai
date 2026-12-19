# VeriGuard AI – TruthEngine | Phase 1 Upgrade Audit

**Audit Date:** 2026-12-19  
**Workspace:** `c:\Agentic arena`

---

## 1. Actual Workspace Inventory (Before Upgrade)

Only the completed **Streamlit frontend** existed prior to this upgrade:
- `app.py`
- `ui/` (`__init__.py`, `components.py`, `styles.py`, `dashboard.py`, `upload.py`, `verify.py`, `evidence.py`, `review.py`, `history.py`, `analytics.py`, `settings.py`)
- `assets/style.css`
- `.streamlit/config.toml`
- `requirements.txt` (`streamlit`, `plotly`, `pandas`)
- `FRONTEND_BACKEND_CONTRACT.md`

None of `truthengine/`, `agents/`, `core/`, `integrations/`, `database/`, `services/`, `tests/`, `.env.example`, or an Olostep client existed in the workspace.

---

## 2. Capability Audit Matrix

| # | Capability | Status Before Upgrade | Action Taken |
| :- | :--- | :--- | :--- |
| 1 | Claim Decomposition | **Missing** | Implement `agents/claim_extractor.py` (atomic multi-claim splitting + optional Gemini JSON extraction). |
| 2 | Multi-document Processing | **Missing** (session metadata only) | Implement `core/pdf_processor.py` with multi-PDF support, SHA-256 dedup, and explicit date/version extraction. |
| 3 | Evidence Retrieval | **Missing** | Implement `agents/evidence_retriever.py` backed by persistent FAISS index and threshold filtering. |
| 4 | Page-level Citations | **Missing** | Preserve `document_id`, `document_name`, `page_number`, `chunk_id`, `text`, `source_type`, `document_date`, `effective_date` on every chunk. |
| 5 | FAISS Vector Search | **Missing** | Implement `core/embeddings.py` + `core/vector_store.py` (real FAISS `IndexFlatIP`, sidecar metadata, dedup, removal, persistence). |
| 6 | LangGraph Workflow | **Missing** | Implement `agents/workflow.py` using typed `StateGraph` across all 8 nodes with loop/failure guards and checkpoints. |
| 7 | Conflict Detection | **Missing** | Implement `agents/conflict_detector.py` checking agreement, contradiction, partial support, missing info, conditions, dates, and versions. |
| 8 | Action Guard | **Missing** | Implement deterministic Python `agents/action_guard.py` independent of LLM output. |
| 9 | SQLite Persistence | **Missing** | Implement `database/db.py` with all 9 tables, foreign keys, indexes, transactions, migrations, and audit logging. |
| 10 | OCR for Scanned PDFs | **Missing** (`tesseract` binary not installed) | Implement graceful per-page OCR fallback in `core/pdf_processor.py` using `pymupdf` + `pytesseract` with Windows setup docs. |
| 11 | Automated Testing | **Missing** | Create `tests/` suite covering PDF, verdict, FAISS, conflict detection, Action Guard, SQLite, workflow, errors, and UI smoke checks. |
| 12 | Olostep Integration | **Not present in workspace** | Add optional `integrations/olostep_client.py` (activates only when `OLOSTEP_API_KEY` is configured). |

---

## 3. Existing Issues / Gaps Identified

1. `ui/upload.py` discarded raw PDF bytes after SHA-256 hashing and never persisted documents or extracted page chunks.
2. `ui/verify.py`, `ui/evidence.py`, `ui/review.py`, `ui/history.py`, `ui/analytics.py`, and `ui/dashboard.py` had no live persistence/retrieval adapters wired.
3. Verdict normalization needed strict structured handling so `"Not Supported"`, `"Unsupported"`, and `"Partially Supported"` are **never** misclassified as `"SUPPORTED"` via substring matching.
4. `tesseract` CLI binary is not present on this Windows machine; OCR must degrade gracefully without crashing.

---

## 4. Proposed Architecture Additions

- `database/db.py` — 9-table SQLite database + schema migrations
- `core/` — `config.py`, `models.py`, `verdict.py`, `pdf_processor.py`, `embeddings.py`, `vector_store.py`
- `agents/` — `claim_extractor.py`, `evidence_retriever.py`, `verifier.py`, `conflict_detector.py`, `action_guard.py`, `workflow.py`
- `integrations/` — `olostep_client.py`, `document_adapter.py`, `verification_adapter.py`, `evidence_adapter.py`, `review_adapter.py`, `analytics_adapter.py`
- `tests/` — Pytest unit & integration tests (mocked external APIs; zero paid API calls)

---

## 5. Dependencies Required

- **Already installed:** `streamlit`, `plotly`, `pandas`, `numpy`, `pillow`, `pypdf`, `requests`
- **Backend additions:** `langgraph`, `faiss-cpu`, `pymupdf`, `pytesseract`, `python-dotenv`, `pytest`
- **Optional upgrades:** `sentence-transformers` (for `all-MiniLM-L6-v2` neural embeddings), `google-genai` (for live Gemini API verification), system **Tesseract OCR** binary (for scanned PDFs)
