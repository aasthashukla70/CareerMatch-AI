from pathlib import Path

from src.preprocessing.resume_processor import process_resume
from src.recommendation.job_loader import load_jobs
from src.recommendation.job_preprocessor import prepare_job_data
from src.recommendation.recommendation_engine import recommend_jobs


def analyze_resume(file_path: str, top_n: int = 10) -> dict:

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Resume not found: {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF resumes are supported.")

    if top_n <= 0:
        raise ValueError("top_n must be greater than zero.")

    resume_profile = process_resume(str(file_path))

    resume_text = resume_profile["cleaned_text"]
    resume_skills = resume_profile["skills"]

    if not resume_text.strip():
        raise ValueError("No readable text found in the resume.")

    jobs = prepare_job_data(load_jobs())

    recommendations = recommend_jobs(
        resume_text=resume_text,
        resume_skills=resume_skills,
        jobs=jobs,
        top_n=top_n
    )

    recommendation_columns = [
        "job_id",
        "job_title",
        "category",
        "similarity_score",
        "skill_match_score",
        "match_percentage",
        "matched_skills",
        "missing_skills"
    ]

    return {
        "resume_profile": resume_profile,
        "total_jobs_analyzed": len(jobs),
        "total_recommendations": len(recommendations),
        "recommendations": recommendations[
            recommendation_columns
        ].to_dict(orient="records")
    }


if __name__ == "__main__":

    resume_path = input("Enter PDF resume path: ").strip().strip('"')

    results = analyze_resume(resume_path)

    print("\nRESUME ANALYSIS")
    print("=" * 70)

    profile = results["resume_profile"]

    print("Extracted Skills:", profile["skills"])
    print("Education:", profile["education"])
    print("Experience:", profile["experience"])

    print("\nTotal Jobs Analyzed:", results["total_jobs_analyzed"])
    print("Total Recommendations:", results["total_recommendations"])

    print("\nJOB RECOMMENDATIONS")
    print("=" * 70)

    for rank, job in enumerate(
        results["recommendations"], start=1
    ):
        print(f"\nRank: {rank}")
        print("Job Title:", job["job_title"])
        print("Category:", job["category"])
        print("Match Percentage:", job["match_percentage"])
        print("Matched Skills:", job["matched_skills"])
        print("Missing Skills:", job["missing_skills"])
        print("-" * 70)