from pathlib import Path
import re
import ast
import pandas as pd


def clean_job_description(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()

def preprocess_jobs(jobs):
    jobs = jobs.copy()

    jobs["cleaned_description"] = jobs["job_description"].apply(
        clean_job_description
    )

    return jobs

import ast

def preprocess_job_skills(jobs):
    jobs = jobs.copy()

    jobs["cleaned_skills"] = jobs["job_skill_set"].apply(
        lambda skills: [
            skill.lower().strip()
            for skill in ast.literal_eval(skills)
        ]
    )

    return jobs

def prepare_job_data(jobs):
    jobs = preprocess_jobs(jobs)
    jobs = preprocess_job_skills(jobs)
    jobs = jobs.drop_duplicates(subset=["job_id"])

    return jobs

def get_job_statistics(jobs):
    print("\nJob Dataset Statistics")
    print("----------------------")
    print("Total jobs:", len(jobs))
    print("\nJobs per category:")
    print(jobs["category"].value_counts())

def validate_job_data(jobs):
    required_columns = [
        "job_id",
        "category",
        "job_title",
        "job_description",
        "job_skill_set",
        "cleaned_description",
        "cleaned_skills"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in jobs.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing columns: {missing_columns}")

    if jobs["cleaned_description"].isnull().any():
        raise ValueError("Missing cleaned job descriptions")

    if jobs["cleaned_skills"].isnull().any():
        raise ValueError("Missing cleaned job skills")

    print("\nJob data validation passed.")

def save_processed_jobs(jobs):
    project_root = Path(__file__).resolve().parents[2]
    output_path = project_root / "data" / "jobs" / "processed_jobs.parquet"

    jobs.to_parquet(output_path, index=False)

    print(f"\nProcessed dataset saved to: {output_path}")

if __name__ == "__main__":
    from job_loader import load_jobs

    jobs = load_jobs()
    processed_jobs = prepare_job_data(jobs)
    validate_job_data(processed_jobs)
    get_job_statistics(processed_jobs)
    print("\nTotal jobs after preprocessing:", len(processed_jobs))
    print("Original description:")
    print(jobs["job_description"].iloc[0][:200])

    print("\nCleaned description:")
    print(processed_jobs["cleaned_description"].iloc[0][:200])

    print("\nCleaned skills:")
    print(processed_jobs["cleaned_skills"].iloc[0])
    save_processed_jobs(processed_jobs)