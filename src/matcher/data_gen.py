import json
import random
from datetime import datetime, timedelta
from pathlib import Path

MESSY_SKILLS = [
    "Python", "python3 ", "PY", "Machine Learning", "ML/AI", "SQL",
    "postgresql", "FastAPI", "Docker ", "git", "React.js", "pandas",
    "scikit-learn", "sklearn", "AWS", "Data Analysis"
]
EXPERIENCE_LEVELS = ["Junior", "Mid", "Senior", "Lead", "Intern"]
OUTCOMES = ["hired", "interviewed", "rejected", "shortlisted"]

def generate_data(seed: int = 42, output_dir: str = "data/synthetic"):
    rng = random.Random(seed)
    base_time = datetime(2026, 1, 1, 9, 0, 0)
    out_path = Path(output_dir)
    out_path.mkdir(parents=True, exist_ok=True)

    # 1. Generate 300 Candidates
    candidates = []
    for i in range(1, 301):
        candidates.append({
            "candidate_id": f"C{i:04d}",
            "experience_level": rng.choice(EXPERIENCE_LEVELS),
            "skills": rng.sample(MESSY_SKILLS, k=rng.randint(2, 5)),
            "created_at": (base_time + timedelta(days=rng.randint(0, 90))).isoformat() + "Z"
        })

    # 2. Generate 50 Jobs
    jobs = []
    for i in range(1, 51):
        jobs.append({
            "job_id": f"J{i:03d}",
            "required_level": rng.choice(EXPERIENCE_LEVELS),
            "required_skills": rng.sample(MESSY_SKILLS, k=rng.randint(2, 4)),
            "posted_at": (base_time + timedelta(days=rng.randint(0, 60))).isoformat() + "Z"
        })

    # 3. Generate 1,200 Outcomes
    outcomes = []
    for i in range(1, 1201):
        c = rng.choice(candidates)
        j = rng.choice(jobs)
        outcomes.append({
            "outcome_id": f"O{i:05d}",
            "candidate_id": c["candidate_id"],
            "job_id": j["job_id"],
            "status": rng.choice(OUTCOMES),
            "recorded_at": (base_time + timedelta(days=rng.randint(10, 120))).isoformat() + "Z"
        })

    # Save as JSONL files
    for name, records in [("candidates", candidates), ("jobs", jobs), ("outcomes", outcomes)]:
        with open(out_path / f"{name}.jsonl", "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r) + "\n")

    return {"candidates": len(candidates), "jobs": len(jobs), "outcomes": len(outcomes)}

if __name__ == "__main__":
    counts = generate_data(seed=42)
    print(f"Generated synthetic data: {counts}")