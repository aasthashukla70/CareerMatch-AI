def normalize_skills(skills):
    return {
        skill.lower().strip()
        for skill in skills
        if isinstance(skill, str) and skill.strip()
    }


def calculate_skill_match(resume_skills, job_skills):
    resume_skills = normalize_skills(resume_skills)
    job_skills = normalize_skills(job_skills)

    matched_skills = resume_skills.intersection(job_skills)
    missing_skills = job_skills.difference(resume_skills)

    if job_skills:
        skill_match_score = len(matched_skills) / len(job_skills)
    else:
        skill_match_score = 0.0

    return {
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "skill_match_score": skill_match_score
    }


def add_skill_match_scores(jobs, resume_skills):
    jobs = jobs.copy()

    results = jobs["cleaned_skills"].apply(
        lambda job_skills: calculate_skill_match(
            resume_skills, job_skills
        )
    )

    jobs["matched_skills"] = results.apply(
        lambda result: result["matched_skills"]
    )

    jobs["missing_skills"] = results.apply(
        lambda result: result["missing_skills"]
    )

    jobs["skill_match_score"] = results.apply(
        lambda result: result["skill_match_score"]
    )

    return jobs


if __name__ == "__main__":
    from job_loader import load_jobs
    from job_preprocessor import prepare_job_data

    jobs = prepare_job_data(load_jobs())

    resume_skills = [
        "Python",
        "Machine Learning",
        "Data Analysis",
        "SQL",
        "Pandas",
        "NumPy",
        "Scikit-learn"
    ]

    scored_jobs = add_skill_match_scores(jobs, resume_skills)

    ranked_jobs = scored_jobs.sort_values(
        by="skill_match_score",
        ascending=False
    )

    print("\nTop 10 jobs based on skill matching:\n")

    print(
        ranked_jobs[
            [
                "job_title",
                "skill_match_score",
                "matched_skills",
                "missing_skills"
            ]
        ].head(10).to_string(index=False)
    )