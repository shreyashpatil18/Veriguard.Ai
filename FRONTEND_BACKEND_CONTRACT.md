# VeriGuard AI – TruthEngine
## Frontend ↔ Backend Integration Contract

> **Status:** **PROPOSED — PENDING AGREEMENT WITH BACKEND DEVELOPER**  
> None of the function names, file paths, or data schemas below are assumed to be final. They represent what the Streamlit frontend (`app.py`, `ui/*.py`) is currently prepared to consume once both teams agree on the final contract.

---

## 1. Current Frontend Mode & Principles

- Active frontend banner label while backend is disconnected: **`FRONTEND PREVIEW MODE`**
- Unconnected backend services display: **`AWAITING BACKEND INTEGRATION`**
- Frontend does **not** perform PDF parsing, embeddings, vector indexing, LLM calls, LangGraph execution, verification scoring, Action Guard decisions, authentication, or SQLite persistence.
- Sample/preview records are strictly isolated and tagged **`DEMO DATA`**.

---

## 2. Shared Status Enums (Proposed)

| Domain | Allowed Values |
| :--- | :--- |
| **Claim Verification Status** | `SUPPORTED`, `CONTRADICTED`, `INSUFFICIENT EVIDENCE`, `NEEDS REVIEW`, `AWAITING VERIFICATION` |
| **Action Guard Decision** | `ALLOWED`, `BLOCKED`, `HUMAN REVIEW REQUIRED` |
| **Document Status** | `SELECTED`, `READY FOR PROCESSING`, `PROCESSING PENDING`, `PROCESSED`, `FAILED` |
| **Review Queue Status** | `PENDING`, `UNDER REVIEW`, `APPROVED`, `REJECTED` |
| **Evidence Classification** | `SUPPORTING EVIDENCE`, `CONTRADICTING EVIDENCE`, `INSUFFICIENT EVIDENCE`, `NEEDS REVIEW` |

> **Confidence Score Rule:** Return `confidence: float | None` (0.0–1.0) **only** accompanied by a non-empty `scoring_method: str`. If no calibrated scoring method exists, return `None`.

---

## 3. Proposed Module Interfaces *(All Pending Agreement)*

### 3.1 PDF Processor
- **Candidate path:** `backend/pdf_processor.py` *(TBD)*
- **Consumed by:** [ui/upload.py](ui/upload.py), [ui/evidence.py](ui/evidence.py)
- **Proposed signature:**
  ```python
  def process_pdf(file_bytes: bytes, filename: str) -> dict: ...
  ```
- **Proposed input:**
  ```json
  { "file_bytes": "<raw PDF bytes>", "filename": "Travel_Policy_2026.pdf" }
  ```
- **Proposed output:**
  ```json
  {
    "doc_id": "DOC-001",
    "filename": "Travel_Policy_2026.pdf",
    "page_count": 18,
    "chunk_count": 74,
    "vector_status": "INDEXED",
    "processing_status": "PROCESSED",
    "extracted_text": "<optional preview or omitted>",
    "error": null
  }
  ```

---

### 3.2 Claim Extractor Agent
- **Candidate path:** `backend/claim_extractor.py` *(TBD)*
- **Consumed by:** [ui/verify.py](ui/verify.py), [ui/history.py](ui/history.py)
- **Proposed signature:**
  ```python
  def extract_claims(text: str) -> list[dict]: ...
  ```
- **Proposed input:**
  ```json
  { "text": "Employees receive full hotel and flight reimbursement for domestic travel." }
  ```
- **Proposed output:**
  ```json
  [
    { "claim_id": "CLM-001-A", "claim_text": "Employees receive full hotel reimbursement for domestic travel." },
    { "claim_id": "CLM-001-B", "claim_text": "Employees receive full flight reimbursement for domestic travel." }
  ]
  ```

---

### 3.3 Evidence Retrieval Agent
- **Candidate path:** `backend/evidence_retriever.py` *(TBD)*
- **Consumed by:** [ui/evidence.py](ui/evidence.py), [ui/verify.py](ui/verify.py), [ui/review.py](ui/review.py)
- **Proposed signature:**
  ```python
  def retrieve_evidence(claim: str, doc_ids: list[str], top_k: int = 5) -> list[dict]: ...
  ```
- **Proposed input:**
  ```json
  { "claim": "Employees are eligible for travel reimbursement.", "doc_ids": ["DOC-001"], "top_k": 5 }
  ```
- **Proposed output:**
  ```json
  [
    {
      "id": "EV-101",
      "doc_title": "Travel_Policy_2026.pdf",
      "page": 4,
      "claim": "Employees are eligible for travel reimbursement.",
      "passage": "Full-time employees traveling on approved company business...",
      "relevance": 0.92,
      "classification": "SUPPORTING EVIDENCE",
      "date": "2026-12-19",
      "retrieval_metadata": "FAISS cosine similarity"
    }
  ]
  ```

---

### 3.4 Verification Agent
- **Candidate path:** `backend/verifier.py` *(TBD)*
- **Consumed by:** [ui/verify.py](ui/verify.py), [ui/history.py](ui/history.py), [ui/analytics.py](ui/analytics.py)
- **Proposed signature:**
  ```python
  def verify_claim(claim: str, evidence: list[dict], mode: str = "Standard", evidence_requirement: str = "Balanced") -> dict: ...
  ```
- **Proposed output:**
  ```json
  {
    "claim": "Employees are eligible for travel reimbursement.",
    "status": "SUPPORTED",
    "confidence": null,
    "scoring_method": null,
    "explanation": "Section 3.1 directly supports reimbursement for approved travel.",
    "suggested_correction": null,
    "source_doc": "Travel_Policy_2026.pdf",
    "page": 4
  }
  ```

---

### 3.5 LangGraph Workflow
- **Candidate path:** `backend/workflow.py` *(TBD)*
- **Consumed by:** [ui/verify.py](ui/verify.py), [ui/review.py](ui/review.py)
- **Proposed signature:**
  ```python
  def run_verification_graph(input_state: dict) -> dict: ...
  ```
- **Proposed input:**
  ```json
  {
    "claim": "Employees are eligible for travel reimbursement.",
    "selected_docs": ["Travel_Policy_2026.pdf"],
    "mode": "Standard",
    "evidence_requirement": "Balanced",
    "source_scope": "Selected Documents Only"
  }
  ```
- **Proposed output:**
  ```json
  {
    "id": "VER-101",
    "claim": "Employees are eligible for travel reimbursement.",
    "extracted_claims": ["Employees are eligible for travel reimbursement."],
    "status": "SUPPORTED",
    "explanation": "...",
    "source_doc": "Travel_Policy_2026.pdf",
    "page": 4,
    "evidence_passages": ["..."],
    "suggested_correction": null,
    "guard_decision": "ALLOWED",
    "timestamp": "2026-12-19 14:40:00",
    "date": "2026-12-19"
  }
  ```

---

### 3.6 Action Guard
- **Candidate path:** `backend/action_guard.py` *(TBD)*
- **Consumed by:** [ui/verify.py](ui/verify.py), [ui/review.py](ui/review.py), [ui/analytics.py](ui/analytics.py)
- **Proposed signature:**
  ```python
  def evaluate_guard(verification_result: dict) -> dict: ...
  ```
- **Proposed output:**
  ```json
  {
    "guard_decision": "HUMAN REVIEW REQUIRED",
    "reasons": ["Conflicting evidence found", "High-impact policy claim"],
    "requires_human_review": true
  }
  ```

---

### 3.7 SQLite Database
- **Candidate path:** `backend/database.py` (or `veriguard.db` / `data/veriguard.db`) *(TBD)*
- **Consumed by:** [ui/upload.py](ui/upload.py), [ui/history.py](ui/history.py), [ui/analytics.py](ui/analytics.py), [ui/review.py](ui/review.py)
- **Proposed functions:**
  ```python
  def save_document(doc: dict) -> str: ...
  def fetch_documents() -> list[dict]: ...
  def save_verification(record: dict) -> str: ...
  def fetch_history(filters: dict | None = None) -> list[dict]: ...
  def fetch_pending_reviews() -> list[dict]: ...
  def record_review_decision(review_id: str, decision: str, reviewer: str, notes: str) -> dict: ...
  ```

---

## 4. Integration Wiring Checklist (Post-Agreement)

1. Confirm exact module paths, function signatures, and error payload shapes with the backend developer.
2. Replace `st.session_state` placeholders in `ui/upload.py`, `ui/verify.py`, `ui/evidence.py`, `ui/review.py`, `ui/history.py`, and `ui/analytics.py` with calls to the agreed backend service layer.
3. Update `BACKEND_MODULES` in `ui/components.py` if final file paths differ from candidates.
4. Keep **error handling** (`try/except`) around every backend call so UI degrades gracefully.
