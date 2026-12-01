from src.recommendation.job_loader import load_jobs
from src.recommendation.job_preprocessor import prepare_job_data
from src.recommendation.recommendation_engine import recommend_jobs


TEST_PROFILES = [
    {
        "name": "Software Developer",
        "resume_text": (
            "Software developer experienced in Python, Java, "
            "SQL, REST APIs, Git, software development, "
            "debugging and database management."
        ),
        "skills": [
            "python", "java", "sql", "rest apis",
            "git", "software development", "debugging",
            "database management"
        ],
        "expected_category": "INFORMATION-TECHNOLOGY"
    },
    {
        "name": "Data Scientist",
        "resume_text": (
            "Data scientist experienced in machine learning, "
            "Python, statistics, data analysis, SQL, "
            "deep learning and data visualization."
        ),
        "skills": [
            "python", "machine learning", "statistics",
            "data analysis", "sql", "deep learning",
            "data visualization"
        ],
        "expected_category": "INFORMATION-TECHNOLOGY"
    },
    {
        "name": "HR Professional",
        "resume_text": (
            "Human resources professional experienced in "
            "recruitment, employee relations, payroll, "
            "talent acquisition, performance management "
            "and employee benefits."
        ),
        "skills": [
            "recruitment", "employee relations", "payroll",
            "talent acquisition", "performance management",
            "employee benefits"
        ],
        "expected_category": "HR"
    },
    {
        "name": "Financial Analyst",
        "resume_text": (
            "Financial analyst experienced in financial "
            "modeling, budgeting, forecasting, accounting, "
            "financial reporting, Excel and risk management."
        ),
        "skills": [
            "financial modeling", "budgeting", "forecasting",
            "accounting", "financial reporting", "excel",
            "risk management"
        ],
        "expected_category": "FINANCE"
    },
    {
        "name": "Sales Professional",
        "resume_text": (
            "Sales professional experienced in lead generation, "
            "customer relationship management, negotiation, "
            "Salesforce, account management and sales strategy."
        ),
        "skills": [
            "lead generation", "customer relationship management",
            "negotiation", "salesforce", "account management",
            "sales strategy"
        ],
        "expected_category": "SALES"
    },
    {
        "name": "Business Development Executive",
        "resume_text": (
            "Business development professional experienced in "
            "market research, strategic partnerships, lead "
            "generation, business strategy, client acquisition "
            "and relationship management."
        ),
        "skills": [
            "market research", "strategic partnerships",
            "lead generation", "business strategy",
            "client acquisition", "relationship management"
        ],
        "expected_category": "BUSINESS-DEVELOPMENT"
    }
]


def precision_at_k(recommendations, expected_category):
    if recommendations.empty:
        return 0.0

    relevant_jobs = (
        recommendations["category"] == expected_category
    ).sum()

    return relevant_jobs / len(recommendations)


def reciprocal_rank(recommendations, expected_category):
    for rank, category in enumerate(
        recommendations["category"], start=1
    ):
        if category == expected_category:
            return 1.0 / rank

    return 0.0


def evaluate_profile(profile, jobs, top_n=10):
    recommendations = recommend_jobs(
        profile["resume_text"],
        profile["skills"],
        jobs,
        top_n=top_n
    )

    expected_category = profile["expected_category"]

    precision_5 = precision_at_k(
        recommendations.head(5),
        expected_category
    )

    precision_10 = precision_at_k(
        recommendations.head(10),
        expected_category
    )

    rr = reciprocal_rank(
        recommendations,
        expected_category
    )

    top_1_correct = (
        not recommendations.empty
        and recommendations.iloc[0]["category"]
        == expected_category
    )

    print("\n" + "=" * 80)
    print("Profile:", profile["name"])
    print("Expected category:", expected_category)
    print("=" * 80)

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

    print(f"\nPrecision@5: {precision_5:.2%}")
    print(f"Precision@10: {precision_10:.2%}")
    print(f"Reciprocal Rank: {rr:.4f}")
    print(f"Top-1 Category Match: {top_1_correct}")

    return {
        "precision_5": precision_5,
        "precision_10": precision_10,
        "reciprocal_rank": rr,
        "top_1_correct": top_1_correct
    }


def evaluate_recommendation_engine(jobs):
    results = []

    for profile in TEST_PROFILES:
        result = evaluate_profile(profile, jobs)
        results.append(result)

    total_profiles = len(results)

    mean_precision_5 = sum(
        result["precision_5"] for result in results
    ) / total_profiles

    mean_precision_10 = sum(
        result["precision_10"] for result in results
    ) / total_profiles

    mean_reciprocal_rank = sum(
        result["reciprocal_rank"] for result in results
    ) / total_profiles

    top_1_accuracy = sum(
        result["top_1_correct"] for result in results
    ) / total_profiles

    print("\n" + "=" * 80)
    print("OVERALL EVALUATION RESULTS")
    print("=" * 80)

    print("Total profiles evaluated:", total_profiles)
    print("Total jobs:", len(jobs))

    print(f"Mean Precision@5: {mean_precision_5:.2%}")
    print(f"Mean Precision@10: {mean_precision_10:.2%}")
    print(f"Mean Reciprocal Rank: {mean_reciprocal_rank:.4f}")
    print(f"Top-1 Category Accuracy: {top_1_accuracy:.2%}")


if __name__ == "__main__":
    jobs = prepare_job_data(load_jobs())

    evaluate_recommendation_engine(jobs)