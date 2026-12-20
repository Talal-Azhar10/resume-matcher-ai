# Engineering RFC: Smart Resume-to-Job Matching Assistant

## 1. Two-Stage Architecture Flow
To serve **50,000 candidates and 5,000 active jobs** within a **p95 latency budget of <150ms** without sacrificing explainability, the matching pipeline uses a two-stage retrieve-and-rerank architecture:

* **Stage 1 — Fast Candidate Recall (<25ms):**
  * **Input:** Normalized candidate skill set and optional target role/experience filters.
  * **Mechanism:** Uses an inverted skill index combined with lightweight vector search (e.g., pre-computed TF-IDF or compact sentence embeddings) over the 5,000 active jobs.
  * **Output:** Filters out irrelevant postings and retrieves the **top-100 candidate jobs** with basic hard-constraint filtering (e.g., active status, broad experience band).
* **Stage 2 — Explainable Re-Ranker (<125ms):**
  * **Input:** The top-100 jobs from Stage 1, structured candidate profile, and canonical skill taxonomy.
  * **Mechanism:** Computes a calibrated **0–100 match score** using weighted signals:
    * **Mandatory Skill Match (60% weight):** Exact/alias overlap against required skills.
    * **Nice-to-Have / Preferred Skill Match (20% weight):** Bonus overlap against optional skills.
    * **Semantic / Experience Alignment (20% weight):** Resume-to-JD similarity and experience-level fit.
  * **Missing-Skill Guardrail (Penalty / Score Cap):** If a candidate is missing **50% or more of mandatory skills**, the total score is **hard-capped at 45/100** (or heavily penalized) so high prose similarity or keyword stuffing cannot trick recruiters.
  * **Output:** Ranked jobs with transparent score breakdowns, matched/missing skills, and actionable upskilling tips.

---

## 2. Canonical Skill Taxonomy Design
Raw resume and job description strings are messy and inconsistent. Before indexing or scoring, a deterministic normalizer (lowercasing, whitespace/punctuation stripping, alias lookup) maps variants to a single canonical skill ID.

| Raw Variants / Aliases | Canonical Skill | Category |
| :--- | :--- | :--- |
| `Python`, `python3 `, `PY`, `py3` | `python` | Programming Language |
| `postgresql`, `postgres`, `psql`, `PostgreSQL` | `postgresql` | Database |
| `Machine Learning`, `ML`, `ML/AI` | `machine_learning` | AI / Data Science |
| `scikit-learn`, `sklearn`, `sk-learn` | `scikit_learn` | ML Library |
| `Vue3`, `Vue.js`, `vuejs`, `vue` | `vue` | Frontend Framework |
| `React.js`, `ReactJS`, `react` | `react` | Frontend Framework |
| `FastAPI`, `fast-api`, `fast api` | `fastapi` | Backend Framework |
| `Docker `, `docker-engine`, `containers (docker)` | `docker` | DevOps / Infrastructure |
| `AWS`, `Amazon Web Services`, `aws cloud` | `aws` | Cloud Platform |
| `SQL`, `structured query language`, `ansi sql` | `sql` | Query Language |

**Mandatory vs. Nice-to-Have Separation:**
* **Mandatory (`required_skills`):** Core competencies required to perform the job on day one (e.g., `python`, `sql`, `fastapi`). Weighted at **60%** of the total score, and missing >= 50% triggers the **45-point score cap**.
* **Nice-to-Have (`preferred_skills`):** Bonus tools or adjacent skills that can be learned on the job (e.g., `docker`, `aws`, `react`). Weighted at **20%** of the total score; missing them never triggers a hard cap.

---

## 3. Explainable API JSON Contract
In Week 3, the FastAPI endpoint (`POST /api/v1/match`) will return a structured, human-readable attribution payload instead of a bare percentage score:

```json
{
  "candidate_id": "C0042",
  "job_id": "J018",
  "score": 82,
  "score_capped": false,
  "matched_required": ["python", "sql", "fastapi"],
  "missing_required": ["postgresql"],
  "matched_preferred": ["docker"],
  "missing_preferred": ["aws"],
  "score_breakdown": {
    "mandatory_skills_score": 45.0,
    "mandatory_skills_max": 60.0,
    "preferred_skills_score": 10.0,
    "preferred_skills_max": 20.0,
    "semantic_experience_score": 17.0,
    "semantic_experience_max": 20.0,
    "penalty_applied": 0.0
  },
  "model_version": "matcher-hybrid-v1.0.0",
  "latency_ms": 94,
  "upskilling_tip": "Add hands-on PostgreSQL experience (e.g., schema design or indexing) to unlock up to +15 points on this role."
}