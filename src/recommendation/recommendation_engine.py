from src.recommendation.job_loader import load_jobs
from src.recommendation.job_preprocessor import prepare_job_data
from src.recommendation.job_vectorizer import (
    create_job_vectors,
    create_resume_vector,
    calculate_similarity
)
from src.recommendation.skill_matcher import add_skill_match_scores


def calculate_final_score(
    jobs,
    similarity_weight=0.6,
    skill_weight=0.4
):
    if similarity_weight < 0 or skill_weight < 0:
        raise ValueError("Weights cannot be negative.")

    if abs(similarity_weight + skill_weight - 1.0) > 1e-9:
        raise ValueError("Weights must sum to 1.")

    jobs = jobs.copy()

    jobs["final_score"] = (
        similarity_weight * jobs["similarity_score"]
        + skill_weight * jobs["skill_match_score"]
    )

    jobs["match_percentage"] = (
        jobs["final_score"] * 100
    ).round(2)

    return jobs


def recommend_jobs(
    resume_text,
    resume_skills,
    jobs,
    top_n=10
):
    vectorizer, job_vectors = create_job_vectors(jobs)

    resume_vector = create_resume_vector(
        resume_text, vectorizer
    )

    similarity_scores = calculate_similarity(
        resume_vector, job_vectors
    )

    scored_jobs = jobs.copy()
    scored_jobs["similarity_score"] = similarity_scores

    scored_jobs = add_skill_match_scores(
        scored_jobs, resume_skills
    )

    scored_jobs = calculate_final_score(scored_jobs)

    ranked_jobs = scored_jobs.sort_values(
        by="final_score",
        ascending=False
    ).reset_index(drop=True)

    return ranked_jobs.head(top_n)


if __name__ == "__main__":
    jobs = prepare_job_data(load_jobs())

    sample_resume = """
    Python developer with experience in machine learning,
    data analysis, SQL, pandas, NumPy and scikit-learn.
    """

    resume_skills = [
        "Python",
        "Machine Learning",
        "Data Analysis",
        "SQL",
        "Pandas",
        "NumPy",
        "Scikit-learn"
    ]

    recommendations = recommend_jobs(
        sample_resume,
        resume_skills,
        jobs,
        top_n=10
    )

    print("\nTop 10 Hybrid Job Recommendations:\n")

    print(
        recommendations[
            [
                "job_title",
                "category",
                "similarity_score",
                "skill_match_score",
                "match_percentage"
            ]
        ].to_string(index=False)
    )

    print("\nSkill Gap Analysis for Top Recommended Job:")

    top_job = recommendations.iloc[0]

    print("\nJob Title:", top_job["job_title"])
    print("Matched Skills:", top_job["matched_skills"])
    print("Missing Skills:", top_job["missing_skills"])
    print("Match Percentage:", top_job["match_percentage"])