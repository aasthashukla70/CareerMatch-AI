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

if __name__ == "__main__":
    from job_loader import load_jobs

    jobs = load_jobs()
    processed_jobs = preprocess_jobs(jobs)
    processed_jobs = preprocess_job_skills(processed_jobs)

    print("Original description:")
    print(jobs["job_description"].iloc[0][:200])

    print("\nCleaned description:")
    print(processed_jobs["cleaned_description"].iloc[0][:200])

    print("\nCleaned skills:")
    print(processed_jobs["cleaned_skills"].iloc[0])