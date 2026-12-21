import pytest

from src.matcher.taxonomy.normalizer import extract_skills, load_taxonomy


def test_taxonomy_minimum_size():
    taxonomy = load_taxonomy()
    total_aliases = sum(len(v) for v in taxonomy.values())
    assert len(taxonomy) >= 60
    assert total_aliases >= 80


def test_empty_and_whitespace_input():
    assert extract_skills("") == {"canonical_skills": [], "matched_aliases": []}
    assert extract_skills("   \n\t  ") == {"canonical_skills": [], "matched_aliases": []}


def test_messy_resume_example():
    res = extract_skills("NodeJS, Vue 3, C++, sklearn")
    assert res["canonical_skills"] == ["cpp", "nodejs", "scikit-learn", "vue"]


def test_jd_example_matches_same_canonical_skills():
    res = extract_skills("Looking for Node.js, Vue.js, C++, scikit-learn")
    assert res["canonical_skills"] == ["cpp", "nodejs", "scikit-learn", "vue"]


def test_go_false_positive_trap_google_and_good():
    res = extract_skills("Google Sheets & good leadership skills")
    assert "go" not in res["canonical_skills"]


def test_go_true_positive_standalone():
    res = extract_skills("Built microservices in Go and Golang")
    assert "go" in res["canonical_skills"]


def test_r_false_positive_trap_react():
    res = extract_skills("Frontend engineer experienced with React and REST")
    assert "r" not in res["canonical_skills"]
    assert "react" in res["canonical_skills"]


def test_r_true_positive_standalone():
    res = extract_skills("Statistical modeling in R, Python")
    assert "r" in res["canonical_skills"]
    assert "python" in res["canonical_skills"]


def test_c_false_positive_trap_words():
    res = extract_skills("Cloud computing, communication, and clean code")
    assert "c" not in res["canonical_skills"]


def test_c_cpp_csharp_punctuation_precision():
    res = extract_skills("Systems dev using C, C++, C#, and .NET")
    for expected in ["c", "cpp", "csharp", "dotnet"]:
        assert expected in res["canonical_skills"]


def test_csharp_does_not_falsely_trigger_c():
    res = extract_skills("Backend APIs built with C# and .NET")
    assert "csharp" in res["canonical_skills"]
    assert "dotnet" in res["canonical_skills"]
    assert "c" not in res["canonical_skills"]


def test_cpp_does_not_falsely_trigger_c():
    res = extract_skills("Low-latency engine in C++")
    assert "cpp" in res["canonical_skills"]
    assert "c" not in res["canonical_skills"]


def test_ai_false_positive_trap_email_and_words():
    res = extract_skills("Detail oriented, maintain pipelines, rain delay")
    assert "ai" not in res["canonical_skills"]


def test_ai_true_positive():
    res = extract_skills("Applied AI and Machine Learning engineer")
    assert "ai" in res["canonical_skills"]
    assert "machine-learning" in res["canonical_skills"]


def test_deduplication_and_sorting():
    res = extract_skills("Python, python3, PY, py3, SQL, sql")
    assert res["canonical_skills"] == ["python", "sql"]


def test_case_insensitivity():
    res = extract_skills("DOCKER, k8s, pOsTgReS, FaStApI")
    assert res["canonical_skills"] == ["docker", "fastapi", "kubernetes", "postgresql"]


def test_matched_aliases_are_returned():
    res = extract_skills("Experience with sklearn and Node.js")
    assert "sklearn" in res["matched_aliases"]
    assert "Node.js" in res["matched_aliases"]


def test_no_known_skills_in_text():
    res = extract_skills("Strong verbal communication and time management.")
    assert res["canonical_skills"] == []