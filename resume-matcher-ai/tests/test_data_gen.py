from src.matcher.data_gen import generate_synthetic_data

def test_deterministic_output(tmp_path):
    dir1 = tmp_path / "run1"
    dir2 = tmp_path / "run2"

    generate_synthetic_data(seed=42, output_dir=str(dir1))
    generate_synthetic_data(seed=42, output_dir=str(dir2))

    for fname in ["candidates.jsonl", "jobs.jsonl", "outcomes.jsonl"]:
        with open(dir1 / fname, "rb") as f1, open(dir2 / fname, "rb") as f2:
            assert f1.read() == f2.read(), f"Mismatch found in {fname}"
