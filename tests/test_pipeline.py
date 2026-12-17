from pathlib import Path
from src.pipeline import run_pipeline


def test_run_pipeline_sample_and_sqlite(tmp_path: Path):
    db_file = tmp_path / "test.db"
    summary = run_pipeline(db_path=db_file)
    assert summary.ingested_count == 3
    assert summary.upserted_count == 3
    assert db_file.exists()
