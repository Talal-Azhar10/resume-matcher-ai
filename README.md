# Resume Matcher AI

## Local Setup (3 Steps)
1. **Create and activate a virtual environment:**
   - Windows: `python -m venv venv` then `.\venv\Scripts\Activate.ps1`
   - Mac/Linux: `python -m venv venv && source venv/bin/activate`
2. **Install pinned dependencies:**
   `pip install -r requirements.txt`
3. **Generate data and run tests:**
   `python src/matcher/data_gen.py && pytest`

## Sample Output Counts
- Candidates: 300 (`data/synthetic/candidates.jsonl`)
- Jobs: 50 (`data/synthetic/jobs.jsonl`)
- Outcomes: 1,200 (`data/synthetic/outcomes.jsonl`)