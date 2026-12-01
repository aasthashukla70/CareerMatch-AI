import pandas as pd
from pathlib import Path


def load_jobs():
    project_root = Path(__file__).resolve().parents[2]
    jobs_path = project_root / "data" / "jobs" / "jobs.parquet"

    jobs = pd.read_parquet(jobs_path)
    return jobs


if __name__ == "__main__":
    jobs = load_jobs()
    print("Total jobs:", len(jobs))
    print("Columns:", jobs.columns.tolist())
    print(jobs[["job_id", "job_title", "category"]].head(10).to_string(index=False))