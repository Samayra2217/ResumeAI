from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pypdf import PdfReader
from PIL import Image
import pytesseract
import fitz
import io
import re
import os
import uuid
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from fastapi.responses import StreamingResponse
from starlette.concurrency import run_in_threadpool

# Tesseract OCR location
if os.name == "nt":
    pytesseract.pytesseract.tesseract_cmd = (
        r"C:\Program Files\Tesseract-OCR\tesseract.exe"
    )
else:
    pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

app = FastAPI(
    title="ResumeAI",
    description="AI-Powered Resume Analyzer",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://resumeai-static.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Resume skills database
SKILLS_DATABASE = [
    "Java", "Python", "JavaScript", "HTML", "CSS",
    "MySQL", "SQL", "React", "Node.js", "Spring Boot",
    "FastAPI", "REST API", "Git", "GitHub",
    "Communication", "Teamwork", "Problem Solving",
    "Leadership", "Time Management"
]


# ATS Resume Scoring
def calculate_ats_score(resume_text):
    text = resume_text.lower()

    checks = {
        "Contact Information": bool(
            re.search(r'[\w.-]+@[\w.-]+\.\w+', text)
        ),
        "Phone Number": bool(
            re.search(r'\+?\d[\d\s()-]{8,}\d', text)
        ),
        "Professional Summary": (
            "professional summary" in text or "summary" in text
        ),
        "Technical Skills": (
            "technical skills" in text or "skills" in text
        ),
        "Work Experience": (
            "experience" in text or "employment" in text
        ),
        "Projects": "projects" in text or "project" in text,
        "Education": "education" in text,
        "Certifications": (
            "certifications" in text or "certification" in text
        )
    }

    total_checks = len(checks)
    passed_checks = sum(checks.values())
    score = round((passed_checks / total_checks) * 100)

    return {
        "ats_score": score,
        "checks": checks,
        "passed": passed_checks,
        "total": total_checks
    }


# Find resume skills
def find_resume_skills(resume_text):
    text = resume_text.lower()

    found_skills = [
        skill for skill in SKILLS_DATABASE
        if skill.lower() in text
    ]

    missing_skills = [
        skill for skill in SKILLS_DATABASE
        if skill not in found_skills
    ]

    return {
        "found_skills": found_skills,
        "missing_skills": missing_skills
    }


# Resume Strength Analysis
def analyze_resume_strengths(resume_text):
    text = resume_text.lower()
    strengths = []

    if re.search(r'[\w.-]+@[\w.-]+\.\w+', text):
        strengths.append("Your resume includes an email address.")

    if re.search(r'\+?\d[\d\s()-]{8,}\d', text):
        strengths.append("Your resume includes a contact number.")

    if "summary" in text:
        strengths.append("Your resume includes a professional summary.")

    if "skills" in text:
        strengths.append("Your resume includes a skills section.")

    if "experience" in text:
        strengths.append("Your resume includes experience details.")

    if "project" in text:
        strengths.append("Your resume highlights projects.")

    if "education" in text:
        strengths.append("Your educational background is included.")

    if "certification" in text:
        strengths.append("Your resume includes certifications.")

    return strengths


# Job Description Matcher
def match_job_description(resume_text, job_description):
    resume_text = resume_text.lower()
    job_description = job_description.lower()

    required_skills = [
        skill for skill in SKILLS_DATABASE
        if skill.lower() in job_description
    ]

    matched_skills = [
        skill for skill in required_skills
        if skill.lower() in resume_text
    ]

    missing_skills = [
        skill for skill in required_skills
        if skill not in matched_skills
    ]

    total_skills = len(required_skills)

    match_percentage = (
        round((len(matched_skills) / total_skills) * 100)
        if total_skills > 0 else 0
    )

    return {
        "match_percentage": match_percentage,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills
    }


# Career Recommendations
def recommend_careers(resume_text):
    text = resume_text.lower()

    career_profiles = {
        "Java Developer": {
            "skills": ["Java", "MySQL", "Spring Boot", "REST API"],
            "learn": ["Spring Boot", "REST API", "Git"]
        },
        "Python Developer": {
            "skills": ["Python", "SQL", "FastAPI"],
            "learn": ["FastAPI", "REST API", "Git"]
        },
        "Frontend Developer": {
            "skills": ["HTML", "CSS", "JavaScript", "React"],
            "learn": ["CSS", "JavaScript", "React"]
        },
        "Backend Developer": {
            "skills": ["Java", "Python", "MySQL", "SQL", "REST API"],
            "learn": ["Spring Boot", "FastAPI", "REST API"]
        },
        "Full Stack Developer": {
            "skills": ["HTML", "CSS", "JavaScript", "React", "Node.js", "SQL"],
            "learn": ["React", "Node.js", "REST API"]
        }
    }

    recommendations = []

    for role, details in career_profiles.items():
        matched_skills = [
            skill for skill in details["skills"]
            if skill.lower() in text
        ]

        if not matched_skills:
            continue

        match_percentage = round(
            len(matched_skills) / len(details["skills"]) * 100
        )

        skills_to_learn = [
            skill for skill in details["learn"]
            if skill.lower() not in text
        ]

        recommendations.append({
            "job_role": role,
            "match_percentage": match_percentage,
            "matched_skills": matched_skills,
            "skills_to_learn": skills_to_learn
        })

    recommendations.sort(
        key=lambda item: item["match_percentage"],
        reverse=True
    )

    return recommendations[:3]

# Resume Improvement Suggestions
def generate_suggestions(resume_text):
    text = resume_text.lower()
    suggestions = []

    if "summary" not in text:
        suggestions.append(
            "Add a professional summary to introduce your qualifications."
        )

    if "projects" not in text and "project" not in text:
        suggestions.append(
            "Add relevant projects to demonstrate your practical skills."
        )

    if "certifications" not in text and "certification" not in text:
        suggestions.append(
            "Include relevant certifications to strengthen your profile."
        )

    if "experience" not in text:
        suggestions.append(
            "Include internships, work experience, or relevant practical experience."
        )

    if "education" not in text:
        suggestions.append(
            "Add your educational qualifications."
        )

    if not re.search(
        r'\b\d+\s*(%|users|clients|projects|sales|customers)\b',
        text
    ):
        suggestions.append(
            "Add measurable achievements, such as project counts, percentages, or results."
        )

    if not suggestions:
        suggestions.append(
            "Great start! Review your resume for measurable achievements and clear descriptions."
        )

    return suggestions


# Connect frontend files
app.mount("/static", StaticFiles(directory="static"), name="static")


# Homepage
@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/style.css")
def get_stylesheet():
    return FileResponse(
        "static/style.css",
        media_type="text/css"
    )


# Upload and Analyze Resume
@app.post("/analyze")
async def analyze_resume(
    resume: UploadFile = File(...),
    job_description: str = Form("")
):
    allowed_extensions = [".pdf", ".jpg", ".jpeg", ".png"]
    filename = resume.filename or ""

    file_extension = (
        "." + filename.rsplit(".", 1)[-1].lower()
        if "." in filename else ""
    )

    if file_extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF, JPG, JPEG, or PNG file."
        )

    file_content = await resume.read()

    if not file_content:
        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty."
        )

    resume_id = str(uuid.uuid4())

    os.makedirs("uploaded_resumes", exist_ok=True)

    original_file_path = os.path.join(
        "uploaded_resumes",
        resume_id + file_extension
    )

    try:
        with open(original_file_path, "wb") as file:
            file.write(file_content)

        resume_text = ""

        if file_extension == ".pdf":
            def extract_pdf_text():
                pdf = PdfReader(io.BytesIO(file_content))
                return "".join(
                    page.extract_text() or ""
                    for page in pdf.pages
                )

            resume_text = await run_in_threadpool(extract_pdf_text)

        else:
             def extract_image_text():
                 with Image.open(io.BytesIO(file_content)) as image:
                    # Reduce large image dimensions
                    image.thumbnail((1000, 1000))

                    # Convert image to grayscale for OCR
                    processed_image = image.convert("L")

                    return pytesseract.image_to_string(
                         processed_image,
                         config="--psm 6",
                        timeout=60
                 )

             resume_text = await run_in_threadpool(extract_image_text)

    except Exception as exc:
        print("FILE PROCESSING ERROR:", repr(exc), flush=True)
        if os.path.exists(original_file_path):
            os.remove(original_file_path)

        raise HTTPException(
            status_code=400,
            detail="Unable to read this file. Please upload a valid resume."
        ) from exc

    if not resume_text.strip():
        if os.path.exists(original_file_path):
            os.remove(original_file_path)

        raise HTTPException(
            status_code=400,
            detail="No readable text found. Please upload a clearer resume."
        )

    def analyze_resume_text():
        ats_result = calculate_ats_score(resume_text)
        skills_result = find_resume_skills(resume_text)
        suggestions = generate_suggestions(resume_text)
        strengths = analyze_resume_strengths(resume_text)
        job_match = match_job_description(resume_text, job_description)
        career_recommendations = recommend_careers(resume_text)

        return (
            ats_result,
            skills_result,
            suggestions,
            strengths,
            job_match,
            career_recommendations
        )

    (
        ats_result,
        skills_result,
        suggestions,
        strengths,
        job_match,
        career_recommendations
    ) = await run_in_threadpool(analyze_resume_text)

    print(
        "DEBUG:",
        filename,
        file_extension,
        resume_id
    )

    return {
        "message": "Resume analyzed successfully!",
        "filename": filename,
        "resume_id": resume_id,
        "extracted_text": resume_text,
        "ats_score": ats_result["ats_score"],
        "checks": ats_result["checks"],
        "passed": ats_result["passed"],
        "total": ats_result["total"],
        "found_skills": skills_result["found_skills"],
        "missing_skills": skills_result["missing_skills"],
        "suggestions": suggestions,
        "strengths": strengths,
        "job_match_percentage": job_match["match_percentage"],
        "matched_skills": job_match["matched_skills"],
        "missing_job_skills": job_match["missing_skills"],
        "career_recommendations": career_recommendations
    }

# Analyze text extracted by browser-based OCR
@app.post("/analyze-text")
async def analyze_resume_text_endpoint(data: dict):

    resume_text = data.get("extracted_text", "")
    job_description = data.get("job_description", "")

    if not isinstance(resume_text, str) or not resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable resume text received."
        )

    if not isinstance(job_description, str):
        raise HTTPException(
            status_code=400,
            detail="Invalid job description."
        )

    def perform_analysis():
        ats_result = calculate_ats_score(resume_text)
        skills_result = find_resume_skills(resume_text)
        suggestions = generate_suggestions(resume_text)
        strengths = analyze_resume_strengths(resume_text)
        job_match = match_job_description(
            resume_text, job_description
        )
        career_recommendations = recommend_careers(resume_text)

        return (
            ats_result,
            skills_result,
            suggestions,
            strengths,
            job_match,
            career_recommendations
        )

    (
        ats_result,
        skills_result,
        suggestions,
        strengths,
        job_match,
        career_recommendations
    ) = await run_in_threadpool(perform_analysis)

    return {
        "message": "Resume analyzed successfully!",
        "filename": "Browser OCR Resume",
        "resume_id": str(uuid.uuid4()),
        "extracted_text": resume_text,
        "ats_score": ats_result["ats_score"],
        "checks": ats_result["checks"],
        "passed": ats_result["passed"],
        "total": ats_result["total"],
        "found_skills": skills_result["found_skills"],
        "missing_skills": skills_result["missing_skills"],
        "suggestions": suggestions,
        "strengths": strengths,
        "job_match_percentage": job_match["match_percentage"],
        "matched_skills": job_match["matched_skills"],
        "missing_job_skills": job_match["missing_skills"],
        "career_recommendations": career_recommendations
    }

# Generate Updated Resume PDF
@app.post("/generate-resume")
async def generate_updated_resume(data: dict):
    resume_id = data.get("resume_id")
    selected_skills = data.get("selected_skills", [])

    if not resume_id:
        raise HTTPException(
            status_code=400,
            detail="Please upload and analyze a resume first."
        )

    try:
        resume_id = str(uuid.UUID(str(resume_id)))
    except (ValueError, TypeError, AttributeError) as exc:
        raise HTTPException(
            status_code=400,
            detail="Invalid resume ID."
        ) from exc

    if not isinstance(selected_skills, list) or not selected_skills:
        raise HTTPException(
            status_code=400,
            detail="Please select at least one skill."
        )

    if not all(
        isinstance(skill, str) and skill.strip()
        for skill in selected_skills
    ):
        raise HTTPException(
            status_code=400,
            detail="Invalid skill selection."
        )

    selected_skills = list(dict.fromkeys(
        skill.strip() for skill in selected_skills
    ))

    uploaded_folder = "uploaded_resumes"

    possible_extensions = [".pdf", ".jpg", ".jpeg", ".png"]

    original_file_path = None

    for extension in possible_extensions:
        candidate = os.path.join(
            uploaded_folder,
            resume_id + extension
        )

        if os.path.exists(candidate):
            original_file_path = candidate
            break

    if not original_file_path:
        raise HTTPException(
            status_code=404,
            detail="Original resume not found. Please upload it again."
        )

    os.makedirs("generated_resumes", exist_ok=True)

    output_filename = "updated_resume_" + uuid.uuid4().hex + ".pdf"
    output_path = os.path.join("generated_resumes", output_filename)

    try:
        if original_file_path.lower().endswith(".pdf"):
            document = fitz.open(original_file_path)

        else:
            image_pdf = io.BytesIO()

            with Image.open(original_file_path) as image:
                image.convert("RGB").save(
                    image_pdf,
                    format="PDF"
                )

            document = fitz.open(
                stream=image_pdf.getvalue(),
                filetype="pdf"
            )

        with document:
            page = document.new_page(width=595, height=842)

            page.insert_text(
                (55, 75),
                "ADDITIONAL SKILLS",
                fontsize=22,
                fontname="helv",
                color=(0.35, 0.20, 0.65)
            )

            skills_text = "\n".join(
                "- " + skill for skill in selected_skills
            )

            page.insert_textbox(
                fitz.Rect(55, 110, 540, 780),
                skills_text,
                fontsize=12,
                fontname="helv",
                color=(0.15, 0.15, 0.15),
                lineheight=1.6
            )

            document.save(
                output_path,
                garbage=4,
                deflate=True
            )

    except Exception as exc:
        if os.path.exists(output_path):
            os.remove(output_path)

        raise HTTPException(
            status_code=500,
            detail="Unable to update the PDF. Please try another resume."
        ) from exc

    return FileResponse(
        output_path,
        media_type="application/pdf",
        filename="Updated_Resume.pdf"
    )
# Generate Resume Analysis Report PDF
@app.post("/generate-report")
async def generate_analysis_report(data: dict):

    buffer = io.BytesIO()

    pdf = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    content = []

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#6543A5"),
        fontSize=24,
        spaceAfter=20
    )

    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#6543A5"),
        spaceBefore=14,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    from xml.sax.saxutils import escape

    def add_section(title, items):
        content.append(Paragraph(escape(title), heading_style))

        if not items:
            items = ["No information available."]

        for item in items:
            content.append(
                Paragraph("• " + escape(str(item)), normal_style)
            )
            content.append(Spacer(1, 5))

    content.append(
        Paragraph("ResumeAI Analysis Report", title_style)
    )

    content.append(
        Paragraph(
            "Your Resume Analysis Summary",
            normal_style
        )
    )

    content.append(Spacer(1, 15))

    content.append(
        Paragraph(
            f"ATS Score: {data.get('ats_score', 0)}%",
            heading_style
        )
    )

    add_section(
        "ATS Checklist",
        [
            f"{name}: {'Passed' if passed else 'Missing'}"
            for name, passed in data.get("checks", {}).items()
        ]
    )

    add_section(
        "Skills Found",
        data.get("found_skills", [])
    )

    add_section(
        "Missing Skills",
        data.get("missing_skills", [])
    )

    content.append(
        Paragraph(
            f"Job Description Match: "
            f"{data.get('job_match_percentage', 0)}%",
            heading_style
        )
    )

    add_section(
        "Matched Job Skills",
        data.get("matched_skills", [])
    )

    add_section(
        "Missing Job Skills",
        data.get("missing_job_skills", [])
    )

    add_section(
        "Resume Strengths",
        data.get("strengths", [])
    )

    add_section(
        "Improvement Suggestions",
        data.get("suggestions", [])
    )

    content.append(
        Paragraph("Career Recommendations", heading_style)
    )

    for career in data.get("career_recommendations", []):
        content.append(
            Paragraph(
                escape(career.get("job_role", "Career")),
                styles["Heading3"]
            )
        )

        content.append(
            Paragraph(
                f"Skill Match: {career.get('match_percentage', 0)}%",
                normal_style
            )
        )

        content.append(
            Paragraph(
                "Skills to Learn: " +
                escape(", ".join(career.get("skills_to_learn", []))),
                normal_style
            )
        )

        content.append(Spacer(1, 10))

    pdf.build(content)

    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition":
            "attachment; filename=ResumeAI_Analysis_Report.pdf"
        }
    )
