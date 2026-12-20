from pathlib import Path
from src.matcher.data_gen import generate_data

def test_deterministic_data_generation(tmp_path: Path):
    dir1 = tmp_path / "run1"
    dir2 = tmp_path / "run2"

    counts1 = generate_data(seed=42, output_dir=str(dir1))
    counts2 = generate_data(seed=42, output_dir=str(dir2))

    assert counts1 == {"candidates": 300, "jobs": 50, "outcomes": 1200}
    assert counts1 == counts2

    for filename in ["candidates.jsonl", "jobs.jsonl", "outcomes.jsonl"]:
        content1 = (dir1 / filename).read_text(encoding="utf-8")
        content2 = (dir2 / filename).read_text(encoding="utf-8")
        assert content1 == content2, f"Mismatch in {filename}"