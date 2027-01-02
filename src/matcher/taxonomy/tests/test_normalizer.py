import pytest
from src.matcher.taxonomy.normalizer import extract_skills, load_taxonomy

@pytest.fixture
def taxonomy():
    return load_taxonomy()

def test_taxonomy_minimum_size(taxonomy):
    assert len(taxonomy) >= 60
    total_aliases = sum(len(v) for v in taxonomy.values())
    assert total_aliases >= 80

def test_empty_string(taxonomy):
    assert extract_skills("", taxonomy) == {"canonical_skills": [], "matched_aliases": []}

def test_whitespace_only(taxonomy):
    assert extract_skills("   \n\t  ", taxonomy) == {"canonical_skills": [], "matched_aliases": []}

def test_none_input(taxonomy):
    assert extract_skills(None, taxonomy) == {"canonical_skills": [], "matched_aliases": []}

def test_punctuation_cpp(taxonomy):
    res = extract_skills("Experienced in C++ and modern cpp.", taxonomy)
    assert "cpp" in res["canonical_skills"]

def test_punctuation_csharp(taxonomy):
    res = extract_skills("Built backend services using C#.", taxonomy)
    assert "csharp" in res["canonical_skills"]

def test_punctuation_dotnet(taxonomy):
    res = extract_skills("Worked with .NET Core APIs.", taxonomy)
    assert "dotnet" in res["canonical_skills"]

def test_punctuation_nodejs(taxonomy):
    res = extract_skills("Skilled in Node.js, NodeJS, and Vue 3.", taxonomy)
    assert "nodejs" in res["canonical_skills"]
    assert "vue" in res["canonical_skills"]

def test_false_positive_go_in_google(taxonomy):
    res = extract_skills("Used Google Sheets and good leadership skills.", taxonomy)
    assert "go" not in res["canonical_skills"]

def test_true_positive_go(taxonomy):
    res = extract_skills("Wrote microservices in Go and Golang.", taxonomy)
    assert "go" in res["canonical_skills"]

def test_false_positive_r_in_react(taxonomy):
    res = extract_skills("Frontend engineer with React and Rust.", taxonomy)
    assert "r" not in res["canonical_skills"]
    assert "react" in res["canonical_skills"]

def test_true_positive_r(taxonomy):
    res = extract_skills("Statistical modeling in R and Python.", taxonomy)
    assert "r" in res["canonical_skills"]
    assert "python" in res["canonical_skills"]

def test_false_positive_c_in_cicd(taxonomy):
    res = extract_skills("Managed CI/CD pipelines.", taxonomy)
    assert "c" not in res["canonical_skills"]

def test_duplicate_skills_deduplicated(taxonomy):
    res = extract_skills("Python, python3, PY, sklearn, scikit-learn", taxonomy)
    assert res["canonical_skills"] == ["python", "scikit-learn"]

def test_case_insensitivity(taxonomy):
    res = extract_skills("DOCKER, Kubernetes, POSTGRESQL", taxonomy)
    assert res["canonical_skills"] == ["docker", "kubernetes", "postgresql"]

def test_sorted_output(taxonomy):
    res = extract_skills("AWS, Docker, Python, React", taxonomy)
    assert res["canonical_skills"] == sorted(res["canonical_skills"])
