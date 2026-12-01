import pandas as pd

from src.recommendation.job_loader import load_jobs
from src.recommendation.job_preprocessor import prepare_job_data
from src.recommendation.job_vectorizer import (
    create_job_vectors,
    create_resume_vector,
    calculate_similarity
)
from src.recommendation.skill_matcher import add_skill_match_scores
from src.recommendation.recommendation_engine import calculate_final_score
from src.recommendation.evaluate_recommendations import (
    TEST_PROFILES,
    precision_at_k,
    reciprocal_rank
)


def prepare_profile_scores(profile, jobs, vectorizer, job_vectors):
    resume_vector = create_resume_vector(
        profile["resume_text"],
        vectorizer
    )

    scored_jobs = jobs.copy()

    scored_jobs["similarity_score"] = calculate_similarity(
        resume_vector,
        job_vectors
    )

    scored_jobs = add_skill_match_scores(
        scored_jobs,
        profile["skills"]
    )

    return scored_jobs


def evaluate_weights(profile_scores, similarity_weight, skill_weight):
    results = []

    for profile, scored_jobs in profile_scores:
        weighted_jobs = calculate_final_score(
            scored_jobs,
            similarity_weight=similarity_weight,
            skill_weight=skill_weight
        )

        recommendations = weighted_jobs.sort_values(
            by="final_score",
            ascending=False,
            kind="stable"
        ).head(10)

        expected_category = profile["expected_category"]

        results.append({
            "precision_5": precision_at_k(
                recommendations.head(5),
                expected_category
            ),
            "precision_10": precision_at_k(
                recommendations,
                expected_category
            ),
            "reciprocal_rank": reciprocal_rank(
                recommendations,
                expected_category
            ),
            "top_1_correct": (
                not recommendations.empty
                and recommendations.iloc[0]["category"]
                == expected_category
            )
        })

    metrics = pd.DataFrame(results)

    return {
        "similarity_weight": similarity_weight,
        "skill_weight": skill_weight,
        "precision_at_5": metrics["precision_5"].mean(),
        "precision_at_10": metrics["precision_10"].mean(),
        "mrr": metrics["reciprocal_rank"].mean(),
        "top_1_accuracy": metrics["top_1_correct"].mean()
    }


def optimize_weights(jobs):
    vectorizer, job_vectors = create_job_vectors(jobs)

    profile_scores = []

    for profile in TEST_PROFILES:
        scored_jobs = prepare_profile_scores(
            profile,
            jobs,
            vectorizer,
            job_vectors
        )

        profile_scores.append((profile, scored_jobs))

    results = []

    for step in range(11):
        similarity_weight = round(step / 10, 1)
        skill_weight = round(1 - similarity_weight, 1)

        result = evaluate_weights(
            profile_scores,
            similarity_weight,
            skill_weight
        )

        results.append(result)

    results_df = pd.DataFrame(results)

    results_df = results_df.sort_values(
        by=["precision_at_5", "mrr", "precision_at_10"],
        ascending=False
    ).reset_index(drop=True)

    print("\nWEIGHT OPTIMIZATION RESULTS")
    print("=" * 90)

    print(results_df.round(4).to_string(index=False))

    best_result = results_df.iloc[0]

    print("\nBEST WEIGHT COMBINATION")
    print("=" * 50)

    print(
        f"Similarity weight: "
        f"{best_result['similarity_weight']:.0%}"
    )

    print(
        f"Skill weight: "
        f"{best_result['skill_weight']:.0%}"
    )

    print(
        f"Precision@5: "
        f"{best_result['precision_at_5']:.2%}"
    )

    print(
        f"Precision@10: "
        f"{best_result['precision_at_10']:.2%}"
    )

    print(f"MRR: {best_result['mrr']:.4f}")

    print(
        f"Top-1 Accuracy: "
        f"{best_result['top_1_accuracy']:.2%}"
    )

    return results_df


if __name__ == "__main__":
    jobs = prepare_job_data(load_jobs())

    optimize_weights(jobs)