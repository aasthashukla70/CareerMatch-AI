import pandas as pd

from src.recommendation.job_loader import load_jobs
from src.recommendation.job_preprocessor import prepare_job_data
from src.recommendation.job_vectorizer import create_job_vectors
from src.recommendation.optimize_weights import (
    prepare_profile_scores,
    evaluate_weights
)


VALIDATION_PROFILES = [
    {
        "name": "Backend Developer",
        "resume_text": (
            "Backend developer experienced in Java, Spring Boot, "
            "REST APIs, PostgreSQL, Docker, Git and microservices."
        ),
        "skills": [
            "java", "spring boot", "rest apis",
            "postgresql", "docker", "git", "microservices"
        ],
        "expected_category": "INFORMATION-TECHNOLOGY"
    },
    {
        "name": "Data Analyst",
        "resume_text": (
            "Data analyst skilled in SQL, Excel, Power BI, "
            "Tableau, Python, data visualization and reporting."
        ),
        "skills": [
            "sql", "excel", "power bi", "tableau",
            "python", "data visualization", "reporting"
        ],
        "expected_category": "INFORMATION-TECHNOLOGY"
    },
    {
        "name": "Cybersecurity Analyst",
        "resume_text": (
            "Cybersecurity analyst experienced in network security, "
            "risk assessment, incident response, vulnerability "
            "management and security auditing."
        ),
        "skills": [
            "cybersecurity", "network security",
            "risk assessment", "incident response",
            "vulnerability management", "security auditing"
        ],
        "expected_category": "INFORMATION-TECHNOLOGY"
    },
    {
        "name": "Talent Acquisition Specialist",
        "resume_text": (
            "Recruitment specialist experienced in candidate "
            "screening, interviewing, onboarding, sourcing, "
            "talent management and applicant tracking systems."
        ),
        "skills": [
            "recruitment", "candidate screening",
            "interviewing", "onboarding", "sourcing",
            "talent management", "applicant tracking systems"
        ],
        "expected_category": "HR"
    },
    {
        "name": "Compensation and Benefits Specialist",
        "resume_text": (
            "HR specialist experienced in compensation planning, "
            "salary administration, employee benefits, payroll "
            "processing and employment law."
        ),
        "skills": [
            "compensation planning", "salary administration",
            "employee benefits", "payroll processing",
            "employment law"
        ],
        "expected_category": "HR"
    },
    {
        "name": "Accountant",
        "resume_text": (
            "Accountant experienced in bookkeeping, financial "
            "statements, accounts payable, accounts receivable, "
            "tax compliance and financial auditing."
        ),
        "skills": [
            "bookkeeping", "financial statements",
            "accounts payable", "accounts receivable",
            "tax compliance", "financial auditing"
        ],
        "expected_category": "FINANCE"
    },
    {
        "name": "Investment Analyst",
        "resume_text": (
            "Investment analyst skilled in portfolio management, "
            "financial analysis, valuation, equity research, "
            "financial modeling and investment strategies."
        ),
        "skills": [
            "portfolio management", "financial analysis",
            "valuation", "equity research",
            "financial modeling", "investment strategies"
        ],
        "expected_category": "FINANCE"
    },
    {
        "name": "Retail Sales Associate",
        "resume_text": (
            "Retail sales associate experienced in customer "
            "service, product demonstrations, sales targets, "
            "inventory management and point of sale systems."
        ),
        "skills": [
            "customer service", "product demonstrations",
            "sales targets", "inventory management",
            "point of sale systems"
        ],
        "expected_category": "SALES"
    },
    {
        "name": "Account Executive",
        "resume_text": (
            "Account executive experienced in B2B sales, "
            "prospecting, contract negotiation, pipeline "
            "management, CRM and closing deals."
        ),
        "skills": [
            "b2b sales", "prospecting",
            "contract negotiation", "pipeline management",
            "crm", "closing deals"
        ],
        "expected_category": "SALES"
    },
    {
        "name": "Strategic Partnerships Manager",
        "resume_text": (
            "Strategic partnerships manager experienced in "
            "business expansion, partnership development, "
            "market analysis, stakeholder management and "
            "commercial negotiations."
        ),
        "skills": [
            "business expansion", "partnership development",
            "market analysis", "stakeholder management",
            "commercial negotiations"
        ],
        "expected_category": "BUSINESS-DEVELOPMENT"
    }
]


def validate_weights(jobs):
    vectorizer, job_vectors = create_job_vectors(jobs)

    profile_scores = []

    for profile in VALIDATION_PROFILES:
        scored_jobs = prepare_profile_scores(
            profile,
            jobs,
            vectorizer,
            job_vectors
        )

        profile_scores.append((profile, scored_jobs))

    baseline = evaluate_weights(
        profile_scores,
        similarity_weight=0.6,
        skill_weight=0.4
    )

    optimized = evaluate_weights(
        profile_scores,
        similarity_weight=0.7,
        skill_weight=0.3
    )

    baseline["model"] = "Baseline (60:40)"
    optimized["model"] = "Optimized (70:30)"

    results = pd.DataFrame([baseline, optimized])

    results = results[
        [
            "model",
            "precision_at_5",
            "precision_at_10",
            "mrr",
            "top_1_accuracy"
        ]
    ]

    print("\nINDEPENDENT WEIGHT VALIDATION")
    print("=" * 80)

    print("Total validation profiles:", len(VALIDATION_PROFILES))
    print("Total jobs:", len(jobs))

    print("\nPerformance comparison:\n")
    print(results.round(4).to_string(index=False))

    print("\nPERFORMANCE DIFFERENCES")
    print("=" * 80)

    metrics = [
        "precision_at_5",
        "precision_at_10",
        "mrr",
        "top_1_accuracy"
    ]

    for metric in metrics:
        difference = optimized[metric] - baseline[metric]

        if metric == "mrr":
            print(f"{metric}: {difference:+.4f}")
        else:
            print(
                f"{metric}: "
                f"{difference * 100:+.2f} percentage points"
            )

    print("\nVALIDATION CONCLUSION")
    print("=" * 80)

    if optimized["precision_at_5"] > baseline["precision_at_5"]:
        print("Optimized weights performed better on Precision@5.")

    elif optimized["precision_at_5"] < baseline["precision_at_5"]:
        print("Baseline weights performed better on Precision@5.")

    else:
        print("Both weight combinations achieved equal Precision@5.")

    return results


if __name__ == "__main__":
    jobs = prepare_job_data(load_jobs())

    validate_weights(jobs)