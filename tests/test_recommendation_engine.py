import unittest
import pandas as pd

from src.recommendation.recommendation_engine import (
    calculate_final_score,
    recommend_jobs
)
from src.recommendation.skill_matcher import (
    calculate_skill_match
)


class TestRecommendationEngine(unittest.TestCase):

    def setUp(self):
        self.jobs = pd.DataFrame({
            "job_id": [1, 2, 3],
            "job_title": [
                "Python Developer",
                "HR Manager",
                "Data Scientist"
            ],
            "category": [
                "INFORMATION-TECHNOLOGY",
                "HR",
                "INFORMATION-TECHNOLOGY"
            ],
            "cleaned_description": [
                "python programming sql software development",
                "recruitment employee relations payroll",
                "python machine learning data analysis"
            ],
            "cleaned_skills": [
                ["python", "sql"],
                ["recruitment", "payroll"],
                ["python", "machine learning", "data analysis"]
            ]
        })

    def test_perfect_skill_match(self):
        result = calculate_skill_match(
            ["Python", "SQL"],
            ["python", "sql"]
        )

        self.assertEqual(result["skill_match_score"], 1.0)
        self.assertEqual(result["missing_skills"], [])

    def test_partial_skill_match(self):
        result = calculate_skill_match(
            ["python"],
            ["python", "sql"]
        )

        self.assertEqual(result["skill_match_score"], 0.5)
        self.assertEqual(result["matched_skills"], ["python"])
        self.assertEqual(result["missing_skills"], ["sql"])

    def test_no_skill_match(self):
        result = calculate_skill_match(
            ["python"],
            ["recruitment", "payroll"]
        )

        self.assertEqual(result["skill_match_score"], 0.0)
        self.assertEqual(result["matched_skills"], [])

    def test_empty_resume_skills(self):
        result = calculate_skill_match(
            [],
            ["python", "sql"]
        )

        self.assertEqual(result["skill_match_score"], 0.0)
        self.assertEqual(
            result["missing_skills"],
            ["python", "sql"]
        )

    def test_empty_job_skills(self):
        result = calculate_skill_match(["python"], [])

        self.assertEqual(result["skill_match_score"], 0.0)
        self.assertEqual(result["missing_skills"], [])

    def test_duplicate_skills(self):
        result = calculate_skill_match(
            ["Python", "python", "SQL"],
            ["python", "sql", "sql"]
        )

        self.assertEqual(result["skill_match_score"], 1.0)

    def test_final_score_calculation(self):
        jobs = pd.DataFrame({
            "similarity_score": [0.8],
            "skill_match_score": [0.5]
        })

        result = calculate_final_score(jobs)

        self.assertAlmostEqual(
            result["final_score"].iloc[0],
            0.68
        )

        self.assertAlmostEqual(
            result["match_percentage"].iloc[0],
            68.0
        )

    def test_invalid_weight_sum(self):
        with self.assertRaises(ValueError):
            calculate_final_score(
                pd.DataFrame(),
                similarity_weight=0.8,
                skill_weight=0.5
            )

    def test_negative_weights(self):
        with self.assertRaises(ValueError):
            calculate_final_score(
                pd.DataFrame(),
                similarity_weight=-0.2,
                skill_weight=1.2
            )

    def test_recommendation_count(self):
        result = recommend_jobs(
            "python machine learning data analysis",
            ["python", "machine learning", "data analysis"],
            self.jobs,
            top_n=2
        )

        self.assertEqual(len(result), 2)

    def test_recommendation_relevance(self):
        result = recommend_jobs(
            "python machine learning data analysis",
            ["python", "machine learning", "data analysis"],
            self.jobs,
            top_n=3
        )

        self.assertEqual(
            result.iloc[0]["job_title"],
            "Data Scientist"
        )

    def test_recommendation_sorting(self):
        result = recommend_jobs(
            "python programming sql",
            ["python", "sql"],
            self.jobs,
            top_n=3
        )

        self.assertTrue(
            result["final_score"].is_monotonic_decreasing
        )

    def test_score_range(self):
        result = recommend_jobs(
            "python programming sql",
            ["python", "sql"],
            self.jobs,
            top_n=3
        )

        self.assertTrue(
            result["final_score"].between(0, 1).all()
        )

        self.assertTrue(
            result["match_percentage"].between(0, 100).all()
        )


if __name__ == "__main__":
    unittest.main()