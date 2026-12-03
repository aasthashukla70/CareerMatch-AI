import pytest

from pathlib import Path
from fastapi.testclient import TestClient

from src.main import app, MAX_FILE_SIZE


client = TestClient(app)


# ==========================================
# BASIC ENDPOINT TESTS
# ==========================================

def test_home_endpoint():

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to CareerMatch AI!"


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_frontend_endpoint():

    response = client.get("/app")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "CareerMatch AI" in response.text


@pytest.mark.parametrize(
    "filename",
    ["style.css", "script.js"]
)
def test_static_files(filename):

    response = client.get(f"/static/{filename}")

    assert response.status_code == 200
    assert len(response.content) > 0


# ==========================================
# FILE VALIDATION TESTS
# ==========================================

def test_non_pdf_upload():

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "resume.txt",
                b"Sample resume text",
                "text/plain"
            )
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "Only PDF resumes are supported."
    )


def test_empty_pdf():

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "The uploaded file is empty."
    )


def test_oversized_pdf():

    content = b"%PDF-" + b"0" * MAX_FILE_SIZE

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "oversized.pdf",
                content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413

    assert response.json()["detail"] == (
        "File size must not exceed 5 MB."
    )


def test_fake_pdf():

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "fake.pdf",
                b"This is not a real PDF file.",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "The uploaded file is not a valid PDF."
    )


def test_missing_file():

    response = client.post("/analyze-resume")

    assert response.status_code == 422


# ==========================================
# QUERY PARAMETER VALIDATION
# ==========================================

@pytest.mark.parametrize(
    "top_n",
    [0, -1, 51, 100, "abc", 2.5]
)
def test_invalid_top_n(top_n):

    response = client.post(
        f"/analyze-resume?top_n={top_n}",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 422

    errors = response.json()["detail"]

    assert any(
        error["loc"] == ["query", "top_n"]
        for error in errors
    )


# ==========================================
# MOCK RECOMMENDATION PIPELINE
# ==========================================

@pytest.fixture
def mock_resume_analysis(monkeypatch):

    calls = []

    def mock_analyze_resume(file_path, top_n=10):

        path = Path(file_path)

        assert path.exists()
        assert path.read_bytes().startswith(b"%PDF-")

        calls.append({
            "file_path": path,
            "top_n": top_n
        })

        return {
            "resume_profile": {
                "raw_text": "Sample resume",
                "cleaned_text": "sample resume",
                "character_count": 13,
                "skills": ["python", "sql"],
                "education": ["b.tech"],
                "experience": {
                    "experience_mentions": ["internship"],
                    "years_of_experience": []
                }
            },
            "total_jobs_analyzed": 1167,
            "total_recommendations": 1,
            "recommendations": [
                {
                    "job_id": 1,
                    "job_title": "Python Developer",
                    "category": "INFORMATION-TECHNOLOGY",
                    "similarity_score": 0.6,
                    "skill_match_score": 0.5,
                    "match_percentage": 56.0,
                    "matched_skills": ["python", "sql"],
                    "missing_skills": ["docker", "aws"]
                }
            ]
        }

    monkeypatch.setattr(
        "src.main.analyze_resume",
        mock_analyze_resume
    )

    return calls


# ==========================================
# SUCCESSFUL API RESPONSE TESTS
# ==========================================

def test_successful_resume_analysis(mock_resume_analysis):

    response = client.post(
        "/analyze-resume?top_n=10",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    payload = response.json()

    assert payload["status"] == "success"

    data = payload["data"]

    assert data["total_jobs_analyzed"] == 1167
    assert data["total_recommendations"] == 1

    assert data["resume_profile"]["skills"] == [
        "python", "sql"
    ]

    assert len(data["recommendations"]) == 1

    job = data["recommendations"][0]

    assert job["job_title"] == "Python Developer"
    assert job["match_percentage"] == 56.0
    assert job["matched_skills"] == ["python", "sql"]
    assert job["missing_skills"] == ["docker", "aws"]

    assert len(mock_resume_analysis) == 1


# ==========================================
# PRIVACY TEST
# ==========================================

def test_resume_text_not_exposed(mock_resume_analysis):

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    profile = response.json()["data"]["resume_profile"]

    assert "raw_text" not in profile
    assert "cleaned_text" not in profile


# ==========================================
# TEMPORARY FILE CLEANUP
# ==========================================

def test_temporary_file_cleanup(mock_resume_analysis):

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    temporary_path = mock_resume_analysis[0]["file_path"]

    assert not temporary_path.exists()
    assert not temporary_path.parent.exists()


# ==========================================
# VALID BOUNDARY VALUES
# ==========================================

@pytest.mark.parametrize("top_n", [1, 50])
def test_valid_top_n_boundaries(
    top_n,
    mock_resume_analysis
):

    response = client.post(
        f"/analyze-resume?top_n={top_n}",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    assert mock_resume_analysis[0]["top_n"] == top_n


def test_default_top_n(mock_resume_analysis):

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    assert mock_resume_analysis[0]["top_n"] == 10


# ==========================================
# BACKEND ERROR HANDLING
# ==========================================

def test_resume_processing_value_error(monkeypatch):

    def mock_failure(*args, **kwargs):

        raise ValueError(
            "No readable text found in the resume."
        )

    monkeypatch.setattr(
        "src.main.analyze_resume",
        mock_failure
    )

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400

    assert response.json()["detail"] == (
        "No readable text found in the resume."
    )


def test_internal_server_error(monkeypatch):

    def mock_failure(*args, **kwargs):

        raise RuntimeError("Simulated internal failure")

    monkeypatch.setattr(
        "src.main.analyze_resume",
        mock_failure
    )

    response = client.post(
        "/analyze-resume",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.4 mock content",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 500

    assert response.json()["detail"] == (
        "An error occurred while analyzing the resume."
    )