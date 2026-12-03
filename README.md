# ResumeAI – AI-Powered Resume Analyzer

ResumeAI is a web-based resume analysis application that helps users understand and improve their resumes through automated analysis and personalized suggestions.

## Features

- **Resume Upload:** Upload PDF and image-based resumes.
- **ATS Score Checker:** Check important resume sections using an ATS-style checklist.
- **Skills Analysis:** Identify skills found and missing in the resume.
- **Job Description Matching:** Compare resume skills with a job description.
- **Resume Strength Analysis:** Highlight strengths in the resume.
- **Improvement Suggestions:** Get suggestions to improve resume quality.
- **Career Recommendations:** Explore job roles based on existing skills.
- **PDF Analysis Report:** Download a report of the resume analysis.

## Technology Stack

- Python
- FastAPI
- HTML
- CSS
- JavaScript
- PyMuPDF
- PyPDF
- Tesseract OCR
- ReportLab

## Project Structure

```text
ResumeAI/
├── static/
│   ├── index.html
│   └── style.css
├── app.py
├── main.py
├── requirements.txt
├── Dockerfile
└── .gitignore
```

## How to Run Locally

1. Clone the repository:

```bash
git clone https://github.com/Samayra2217/ResumeAI.git
```

2. Open the project folder:

```bash
cd ResumeAI
```

3. Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Start the application:

```bash
python -m uvicorn app:app --reload
```

6. Open `http://127.0.0.1:8000/` in your browser.

## Future Improvements

- Enhanced resume analysis
- Improved dashboard and visualizations
- More career recommendations
- Additional resume evaluation features

## Author

**Samayra Garg**

GitHub: https://github.com/Samayra2217
