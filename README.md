# DevOps Job Automation Agent

A full-stack automation agent specializing in **DevOps**, **Cloud**, and **SRE** roles. This tool automates the job search, resume tailoring, and application process.

## 🌟 Key Features

### 1. Multi-Platform Search 🔍
- Scrapes **LinkedIn**, **Indeed**, and **Glassdoor**.
- Targets roles: `DevOps Engineer`, `Cloud Engineer`, `SRE`.
- **Filters**: Posted in the last 24 hours.
- **Output**:
    - `jobs_found.csv`: Full detailed data for the bot.
    - `jobs_summary.csv`: Clean, readable summary for you (Title, Company, Link, Location).

### 2. Advanced Resume Tailoring 📄
- **Context-Aware Summary**: Generates a rich **5-6 sentence summary** unique to every job, emphasizing the specific cloud provider (AWS/Azure) or tools (Kubernetes/Terraform) mentioned in the JD.
- **Intelligent Experience**: dynamically selects the **top 6 most relevant bullet points** from your experience library tailored to the job's requirements.
- **Best-Match Project**: Automatically picks the **single most relevant project** (e.g., Voting App for K8s roles, Serverless API for AWS roles) to keep the resume focused and within one page.
- **Single-Page Optimized**: Uses **Times New Roman** (12pt Body, 13pt Headers) with narrow margins for a professional, density-optimized layout.
- **Hyperlinks**: Clickable links for Email, LinkedIn, and GitHub.
- **PDF Generation**: Auto-converts to **PDF** and cleans up intermediate files.

### 3. Application Bot 🤖
- Uses **Selenium** with `undetected-chromedriver` (forced to v142).
- Logs into LinkedIn.
- Navigates to job links and identifies "Easy Apply" buttons.
- **Safety**: Limits applications per run to prevent account flagging.

### 4. Utilities 🛠️
- **`view_resume.py`**: CLI tool to inspect resume content directly in the terminal.
- **`setup_resume.py`**: Generates the master resume template with dynamic placeholders.

---

## 🚀 Installation & Setup

### Prerequisites
- Python 3.10+
- Google Chrome
- Microsoft Word (for PDF conversion)

### 1. Install Dependencies
```bash
c:/Users/CHID/jobautomation/.venv/Scripts/python.exe -m pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` file in the project root:
```ini
LINKEDIN_USER=your_email@example.com
LINKEDIN_PASS=your_password
EMAIL_USER=your_gmail@gmail.com
EMAIL_PASS=your_app_password
```

### 3. Generate Master Resume
Initialize the content and layout of your resume template:
```bash
c:/Users/CHID/jobautomation/.venv/Scripts/python.exe setup_resume.py
```
*Check `master_resume.docx` to verify the single-page layout and hyperlinks.*

---

## 🏃 Usage

### Run the Agent
The main orchestrator will search for jobs, tailor your resume for each (generating a unique PDF), and attempt to apply.
```bash
c:/Users/CHID/jobautomation/.venv/Scripts/python.exe main.py
```

### View Generated Resumes
After a run, PDF resumes are stored in `generated_resumes/`. Inspect the text content:
```bash
c:/Users/CHID/jobautomation/.venv/Scripts/python.exe view_resume.py
```

---

## 📂 File Structure
- **`tailor_resume.py`**: The "Brain". Contains the logic for selecting bullets, projects, and writing summaries.
- **`setup_resume.py`**: Defines the layout (Fonts, Margins) and placeholders (`{{DYNAMIC_EXPERIENCE}}`).
- **`apply_bot.py`**: Selenium automation logic.
- **`search_jobs.py`**: Job scraping logic.
- **`main.py`**: Main workflow controller.

## ⚠️ Troubleshooting
- **WinError 6**: Harmless warning on cleanup, automatically suppressed.
- **PDF Conversion**: Ensure Word is installed.
