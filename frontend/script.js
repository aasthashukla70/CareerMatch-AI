// ==========================================
// CAREERMATCH AI - FRONTEND APPLICATION
// ==========================================

const MAX_FILE_SIZE = 5 * 1024 * 1024;

const resumeForm = document.getElementById("resume-form");
const fileInput = document.getElementById("resume-file");
const dropZone = document.getElementById("drop-zone");
const selectedFile = document.getElementById("selected-file");
const topN = document.getElementById("top-n");
const analyzeButton = document.getElementById("analyze-button");
const errorMessage = document.getElementById("error-message");
const loadingSection = document.getElementById("loading-section");
const resultsSection = document.getElementById("results-section");

let isAnalyzing = false;


// ==========================================
// ERROR HANDLING
// ==========================================

function showError(message) {
    errorMessage.textContent = message;
    errorMessage.hidden = false;
}

function clearError() {
    errorMessage.textContent = "";
    errorMessage.hidden = true;
}


// ==========================================
// FILE VALIDATION
// ==========================================

function validateFile(file) {

    if (!file) {
        return "Please select a PDF resume.";
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        return "Only PDF resumes are supported.";
    }

    if (file.size === 0) {
        return "The selected file is empty.";
    }

    if (file.size > MAX_FILE_SIZE) {
        return "File size must not exceed 5 MB.";
    }

    return null;
}


function updateSelectedFile(file) {

    clearError();
    resultsSection.hidden = true;

    const validationError = validateFile(file);

    if (validationError) {

        showError(validationError);

        fileInput.value = "";
        selectedFile.hidden = true;

        return;
    }

    const sizeKB = (file.size / 1024).toFixed(2);

    selectedFile.textContent =
        `Selected: ${file.name} (${sizeKB} KB)`;

    selectedFile.hidden = false;
}


fileInput.addEventListener("change", () => {

    if (fileInput.files.length === 0) {
        selectedFile.hidden = true;
        return;
    }

    updateSelectedFile(fileInput.files[0]);

});


// ==========================================
// DRAG AND DROP
// ==========================================

["dragenter", "dragover"].forEach(eventName => {

    dropZone.addEventListener(eventName, event => {

        event.preventDefault();

        if (!isAnalyzing) {
            dropZone.classList.add("dragover");
        }

    });

});


["dragleave", "drop"].forEach(eventName => {

    dropZone.addEventListener(eventName, event => {

        event.preventDefault();

        dropZone.classList.remove("dragover");

    });

});


dropZone.addEventListener("drop", event => {

    if (isAnalyzing) {
        return;
    }

    const files = event.dataTransfer.files;

    if (files.length === 0) {
        return;
    }

    const file = files[0];

    const validationError = validateFile(file);

    if (validationError) {

        showError(validationError);

        fileInput.value = "";
        selectedFile.hidden = true;
        resultsSection.hidden = true;

        return;
    }

    const transfer = new DataTransfer();

    transfer.items.add(file);

    fileInput.files = transfer.files;

    updateSelectedFile(file);

});


// ==========================================
// LOADING STATE
// ==========================================

function setLoading(isLoading) {

    isAnalyzing = isLoading;

    loadingSection.hidden = !isLoading;

    analyzeButton.disabled = isLoading;
    fileInput.disabled = isLoading;
    topN.disabled = isLoading;

    analyzeButton.textContent = isLoading
        ? "Analyzing..."
        : "Analyze Resume";

}


// ==========================================
// API REQUEST
// ==========================================

resumeForm.addEventListener("submit", async event => {

    event.preventDefault();

    if (isAnalyzing) {
        return;
    }

    clearError();

    const file = fileInput.files[0];

    const validationError = validateFile(file);

    if (validationError) {

        showError(validationError);

        return;
    }

    const recommendationCount = Number(topN.value);

    if (
        !Number.isInteger(recommendationCount) ||
        recommendationCount < 1 ||
        recommendationCount > 50
    ) {
        showError("Select a valid recommendation count.");
        return;
    }

    const formData = new FormData();

    formData.append("file", file);

    resultsSection.hidden = true;

    setLoading(true);

    try {

        const response = await fetch(
            `/analyze-resume?top_n=${recommendationCount}`,
            {
                method: "POST",
                body: formData
            }
        );

        const payload = await response.json().catch(() => null);

        if (!response.ok) {

            let message = "Resume analysis failed.";

            if (typeof payload?.detail === "string") {
                message = payload.detail;
            }

            else if (Array.isArray(payload?.detail)) {

                message = payload.detail
                    .map(error => error.msg)
                    .join("; ");

            }

            throw new Error(message);
        }

        if (
            payload?.status !== "success" ||
            !payload.data
        ) {
            throw new Error("Unexpected server response.");
        }

        renderResults(payload.data);

        resultsSection.hidden = false;

        resultsSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {

        console.error("Analysis error:", error);

        if (error instanceof TypeError) {

            showError(
                "Unable to connect to the server. " +
                "Make sure the FastAPI backend is running."
            );

        } else {

            showError(
                error.message || "An unexpected error occurred."
            );

        }

    } finally {

        setLoading(false);

    }

});


// ==========================================
// DOM UTILITIES
// ==========================================

function createElement(tag, className = "", text = "") {

    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    if (text !== "") {
        element.textContent = String(text);
    }

    return element;
}


function formatPercentage(value) {

    const number = Number(value);

    if (!Number.isFinite(number)) {
        return "0.00%";
    }

    return `${number.toFixed(2)}%`;
}


function formatCategory(category) {

    return String(category || "Unknown category")
        .toLowerCase()
        .replace(/-/g, " ")
        .replace(/\b\w/g, character => character.toUpperCase());

}


// ==========================================
// SKILL TAGS
// ==========================================

function renderSkillTags(
    container,
    skills,
    type = "",
    emptyMessage = "No skills detected."
) {

    container.replaceChildren();

    if (!Array.isArray(skills) || skills.length === 0) {

        container.appendChild(
            createElement("p", "empty-state", emptyMessage)
        );

        return;
    }

    skills.forEach(skill => {

        const tag = createElement(
            "span",
            `skill-tag ${type}`.trim(),
            skill
        );

        container.appendChild(tag);

    });

}


// ==========================================
// PROFILE INFORMATION
// ==========================================

function renderList(container, items, emptyMessage) {

    container.replaceChildren();

    if (!Array.isArray(items) || items.length === 0) {

        container.appendChild(
            createElement("p", "empty-state", emptyMessage)
        );

        return;
    }

    const list = createElement("ul");

    items.forEach(item => {

        list.appendChild(
            createElement("li", "", item)
        );

    });

    container.appendChild(list);

}


function renderProfile(profile) {

    renderSkillTags(
        document.getElementById("extracted-skills"),
        profile.skills
    );

    renderList(
        document.getElementById("education-list"),
        profile.education,
        "No education details detected."
    );

    const experience = profile.experience || {};

    const experienceItems = [];

    if (Array.isArray(experience.experience_mentions)) {

        experience.experience_mentions.forEach(item => {

            experienceItems.push(item);

        });

    }

    if (Array.isArray(experience.years_of_experience)) {

        experience.years_of_experience.forEach(item => {

            experienceItems.push(
                `Experience duration: ${item}`
            );

        });

    }

    renderList(
        document.getElementById("experience-list"),
        experienceItems,
        "No experience details detected."
    );

}


// ==========================================
// JOB RECOMMENDATION CARDS
// ==========================================

function createJobCard(job, index) {

    const card = createElement("article", "job-card");

    // Job header

    const header = createElement("div", "job-header");

    const jobInfo = createElement("div");

    jobInfo.appendChild(
        createElement("span", "job-rank", `Rank #${index + 1}`)
    );

    jobInfo.appendChild(
        createElement("h3", "job-title", job.job_title)
    );

    jobInfo.appendChild(
        createElement(
            "span",
            "job-category",
            formatCategory(job.category)
        )
    );

    const scoreBox = createElement("div", "match-score");

    scoreBox.appendChild(
        createElement(
            "strong",
            "",
            formatPercentage(job.match_percentage)
        )
    );

    scoreBox.appendChild(
        createElement("span", "", "Match Score")
    );

    header.append(jobInfo, scoreBox);

    card.appendChild(header);


    // Match score progress bar

    const progressTrack = createElement(
        "div",
        "progress-track"
    );

    const progressFill = createElement(
        "div",
        "progress-fill"
    );

    const score = Math.max(
        0,
        Math.min(100, Number(job.match_percentage) || 0)
    );

    progressFill.style.width = `${score}%`;

    progressTrack.setAttribute("role", "progressbar");
    progressTrack.setAttribute("aria-label", "Job match score");
    progressTrack.setAttribute("aria-valuemin", "0");
    progressTrack.setAttribute("aria-valuemax", "100");
    progressTrack.setAttribute("aria-valuenow", String(score));

    progressTrack.appendChild(progressFill);

    card.appendChild(progressTrack);


    // Individual ML scores

    const breakdown = createElement(
        "div",
        "score-breakdown"
    );

    breakdown.appendChild(
        createElement(
            "span",
            "",
            `Text Similarity: ${
                formatPercentage(Number(job.similarity_score) * 100)
            }`
        )
    );

    breakdown.appendChild(
        createElement(
            "span",
            "",
            `Skill Compatibility: ${
                formatPercentage(Number(job.skill_match_score) * 100)
            }`
        )
    );

    card.appendChild(breakdown);


    // Matched and missing skills

    const skillGapGrid = createElement(
        "div",
        "skill-gap-grid"
    );

    const matchedSection = createElement(
        "div",
        "matched-skills"
    );

    const missingSection = createElement(
        "div",
        "missing-skills"
    );

    const matchedSkills = Array.isArray(job.matched_skills)
        ? job.matched_skills
        : [];

    const missingSkills = Array.isArray(job.missing_skills)
        ? job.missing_skills
        : [];

    matchedSection.appendChild(
        createElement(
            "h4",
            "",
            `Matched Skills (${matchedSkills.length})`
        )
    );

    missingSection.appendChild(
        createElement(
            "h4",
            "",
            `Missing Skills (${missingSkills.length})`
        )
    );

    const matchedTags = createElement("div", "skill-tags");

    const missingTags = createElement("div", "skill-tags");

    renderSkillTags(
        matchedTags,
        matchedSkills,
        "matched",
        "No matching skills detected."
    );

    renderSkillTags(
        missingTags,
        missingSkills,
        "missing",
        "No missing skills identified."
    );

    matchedSection.appendChild(matchedTags);

    missingSection.appendChild(missingTags);

    skillGapGrid.append(matchedSection, missingSection);

    card.appendChild(skillGapGrid);

    return card;

}


// ==========================================
// RENDER COMPLETE DASHBOARD
// ==========================================

function renderResults(data) {

    const profile = data.resume_profile || {};

    const recommendations = Array.isArray(data.recommendations)
        ? data.recommendations
        : [];

    const skills = Array.isArray(profile.skills)
        ? profile.skills
        : [];


    // Summary statistics

    document.getElementById("jobs-count").textContent =
        Number(data.total_jobs_analyzed || 0).toLocaleString();

    document.getElementById("skills-count").textContent =
        skills.length;

    document.getElementById("recommendations-count").textContent =
        recommendations.length;

    const highestScore = recommendations.reduce(
        (highest, job) => Math.max(
            highest,
            Number(job.match_percentage) || 0
        ),
        0
    );

    document.getElementById("best-match").textContent =
        formatPercentage(highestScore);


    // Candidate profile

    renderProfile(profile);


    // Job recommendation cards

    const jobResults = document.getElementById("job-results");

    jobResults.replaceChildren();

    if (recommendations.length === 0) {

        jobResults.appendChild(
            createElement(
                "p",
                "empty-state",
                "No job recommendations were generated."
            )
        );

        return;
    }

    recommendations.forEach((job, index) => {

        jobResults.appendChild(
            createJobCard(job, index)
        );

    });

}