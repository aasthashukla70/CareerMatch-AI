from pathlib import Path
from tempfile import TemporaryDirectory
import logging

from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from src.recommendation.resume_recommender import analyze_resume


logger = logging.getLogger(__name__)

MAX_FILE_SIZE = 5 * 1024 * 1024

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"


app = FastAPI(
    title="CareerMatch AI",
    description="AI-powered Job Recommendation and Skill Gap Analyzer",
    version="1.0.0"
)


# Serve frontend CSS and JavaScript

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR)),
    name="static"
)


# Home endpoint

@app.get("/")
def home():
    return {
        "message": "Welcome to CareerMatch AI!",
        "status": "Application is running successfully"
    }


# Frontend website

@app.get("/app", include_in_schema=False)
def frontend():
    return FileResponse(
        FRONTEND_DIR / "index.html"
    )


# Health check endpoint

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Resume analysis endpoint

@app.post("/analyze-resume")
def analyze_resume_endpoint(
    file: UploadFile = File(...),
    top_n: int = Query(default=10, ge=1, le=50)
):

    try:

        if not file.filename or not file.filename.lower().endswith(".pdf"):
            raise HTTPException(
                status_code=400,
                detail="Only PDF resumes are supported."
            )

        content = file.file.read(MAX_FILE_SIZE + 1)

        if not content:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is empty."
            )

        if len(content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 5 MB."
            )

        if not content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="The uploaded file is not a valid PDF."
            )

        with TemporaryDirectory() as temp_dir:

            temp_path = Path(temp_dir) / "resume.pdf"

            temp_path.write_bytes(content)

            results = analyze_resume(
                file_path=str(temp_path),
                top_n=top_n
            )

        results["resume_profile"].pop("raw_text", None)
        results["resume_profile"].pop("cleaned_text", None)

        return {
            "status": "success",
            "data": results
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except Exception as error:

        logger.exception("Resume analysis failed.")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while analyzing the resume."
        ) from error

    finally:
        file.file.close()