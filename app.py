from flask import Flask, render_template, request
import os
import pdfplumber
import re

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ===========================
# Skills Database
# ===========================

SKILLS = [
    "Python",
    "Flask",
    "Django",
    "HTML",
    "CSS",
    "JavaScript",
    "Bootstrap",
    "SQL",
    "MySQL",
    "Git",
    "GitHub",
    "Java",
    "C",
    "C++",
    "React",
    "Machine Learning",
    "REST API",
    "Docker",
    "AWS"
]

# ===========================
# Education Keywords
# ===========================

EDUCATION = [
    "B.E",
    "B.Tech",
    "B.Sc",
    "BCA",
    "MCA",
    "MBA",
    "M.Tech",
    "Diploma",
    "HSC",
    "SSLC"
]

# ===========================
# Certifications
# ===========================

CERTIFICATIONS = [
    "AWS",
    "NPTEL",
    "Coursera",
    "Udemy",
    "Python Certification",
    "Java Certification",
    "Azure"
]


# ===========================
# PDF TEXT
# ===========================

def extract_text(pdf_path):

    text = ""

    with pdfplumber.open(pdf_path) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text


# ===========================
# EMAIL
# ===========================

def extract_email(text):

    match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', text)

    return match.group() if match else "Not Found"


# ===========================
# PHONE
# ===========================

def extract_phone(text):

    match = re.search(r'\+?\d[\d\s\-]{8,15}', text)

    return match.group() if match else "Not Found"


# ===========================
# SKILLS
# ===========================

def extract_skills(text):

    found = []

    for skill in SKILLS:

        if skill.lower() in text.lower():

            found.append(skill)

    return list(set(found))


# ===========================
# EDUCATION
# ===========================

def extract_education(text):

    edu = []

    for item in EDUCATION:

        if item.lower() in text.lower():

            edu.append(item)

    return list(set(edu))


# ===========================
# EXPERIENCE
# ===========================

def extract_experience(text):

    if "fresher" in text.lower():
        return "Fresher"

    match = re.search(r'(\d+)\+?\s*years?', text, re.IGNORECASE)

    if match:
        return match.group()

    return "Not Mentioned"


# ===========================
# PROJECTS
# ===========================

def extract_projects(text):

    projects = []

    keywords = [
        "Employee Management",
        "Weather Dashboard",
        "Blog",
        "Portfolio",
        "Resume Analyzer"
    ]

    for project in keywords:

        if project.lower() in text.lower():

            projects.append(project)

    return list(set(projects))


# ===========================
# CERTIFICATIONS
# ===========================

def extract_certifications(text):

    certs = []

    for cert in CERTIFICATIONS:

        if cert.lower() in text.lower():

            certs.append(cert)

    return list(set(certs))


# ===========================
# ATS MATCH
# ===========================

def ats_match(resume_text, job_description):

    jd_skills = []

    resume_skills = extract_skills(resume_text)

    for skill in SKILLS:

        if skill.lower() in job_description.lower():

            jd_skills.append(skill)

    matched = []

    missing = []

    for skill in jd_skills:

        if skill in resume_skills:

            matched.append(skill)

        else:

            missing.append(skill)

    if len(jd_skills) == 0:

        ats_score = 0

    else:

        ats_score = int((len(matched) / len(jd_skills)) * 100)

    return ats_score, matched, missing


# ===========================
# SCORE
# ===========================

def calculate_score(email, phone, skills,
                    education, experience,
                    projects, certifications):

    score = 0

    if email != "Not Found":
        score += 10

    if phone != "Not Found":
        score += 10

    score += min(len(skills) * 5, 30)

    if education:
        score += 15

    if experience != "Not Mentioned":
        score += 10

    score += min(len(projects) * 5, 15)

    score += min(len(certifications) * 5, 10)

    return min(score, 100)


# ===========================
# SUGGESTIONS
# ===========================

def generate_suggestions(skills,
                         education,
                         experience,
                         certifications):

    suggestions = []

    if "GitHub" not in skills:
        suggestions.append("Add GitHub profile or projects.")

    if "SQL" not in skills:
        suggestions.append("Learn SQL and mention it in your resume.")

    if len(skills) < 6:
        suggestions.append("Add more technical skills.")

    if not education:
        suggestions.append("Mention your education details.")

    if experience == "Not Mentioned":
        suggestions.append("Add internship or work experience.")

    if not certifications:
        suggestions.append("Include certifications.")

    if len(suggestions) == 0:
        suggestions.append("Excellent Resume!")

    return suggestions


# ===========================
# HOME
# ===========================

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        file = request.files["resume"]

        if file.filename == "":

            return render_template(
                "index.html",
                error="Please upload a resume."
            )

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            file.filename
        )

        file.save(filepath)

        resume_text = extract_text(filepath)

        email = extract_email(resume_text)

        phone = extract_phone(resume_text)

        skills = extract_skills(resume_text)

        education = extract_education(resume_text)

        experience = extract_experience(resume_text)

        projects = extract_projects(resume_text)

        certifications = extract_certifications(resume_text)

        score = calculate_score(
            email,
            phone,
            skills,
            education,
            experience,
            projects,
            certifications
        )

        suggestions = generate_suggestions(
            skills,
            education,
            experience,
            certifications
        )

        job_description = request.form.get(
            "job_description",
            ""
        )

        ats_score, matched, missing = ats_match(
            resume_text,
            job_description
        )

        stats = {
            "skills": len(skills),
            "projects": len(projects),
            "certifications": len(certifications)
        }

        return render_template(
            "result.html",
            email=email,
            phone=phone,
            skills=skills,
            education=education,
            experience=experience,
            projects=projects,
            certifications=certifications,
            score=score,
            ats_score=ats_score,
            matched=matched,
            missing=missing,
            suggestions=suggestions,
            stats=stats
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)