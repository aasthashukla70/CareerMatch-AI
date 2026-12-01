from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def combine_job_features(jobs):
    return (
        jobs["job_title"].str.lower() + " " +
        jobs["cleaned_description"] + " " +
        jobs["cleaned_skills"].apply(lambda skills: " ".join(skills))
    )

def create_job_vectors(jobs):
    vectorizer = TfidfVectorizer(
        stop_words="english",
        ngram_range=(1, 2),
        max_features=10000
    )

    job_vectors = vectorizer.fit_transform(
    combine_job_features(jobs)
)

    return vectorizer, job_vectors

def create_resume_vector(resume_text, vectorizer):
    resume_vector = vectorizer.transform([resume_text])

    return resume_vector

def calculate_similarity(resume_vector, job_vectors):
    similarity_scores = cosine_similarity(
        resume_vector, job_vectors
    ).flatten()

    return similarity_scores

def rank_jobs(jobs, similarity_scores):
    ranked_jobs = jobs.copy()
    ranked_jobs["similarity_score"] = similarity_scores

    return ranked_jobs.sort_values(
        by="similarity_score",
        ascending=False
    ).reset_index(drop=True)

def recommend_jobs(resume_text, jobs, top_n=10):
    vectorizer, job_vectors = create_job_vectors(jobs)

    resume_vector = create_resume_vector(
        resume_text, vectorizer
    )

    similarity_scores = calculate_similarity(
        resume_vector, job_vectors
    )

    ranked_jobs = rank_jobs(jobs, similarity_scores)

    return ranked_jobs.head(top_n)

if __name__ == "__main__":
    from job_loader import load_jobs
    from job_preprocessor import prepare_job_data

    jobs = prepare_job_data(load_jobs())

    sample_resume = """
    Python developer with experience in machine learning,
    data analysis, SQL, pandas, NumPy and scikit-learn.
    """

    recommendations = recommend_jobs(sample_resume, jobs)

    print(recommendations[
        ["job_title", "category", "similarity_score"]
    ].to_string(index=False))