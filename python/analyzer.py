import sys
import json
import re
import spacy

from nltk.tokenize import RegexpTokenizer

from parser import extract_text, detect_sections
from skills import ALL_SKILLS


# ==========================================
# Load spaCy English Model
# ==========================================

nlp = spacy.load("en_core_web_sm")

# NLTK tokenizer that does NOT require punkt/punkt_tab
tokenizer = RegexpTokenizer(r"\w+")


# ==========================================
# Extract Email
# ==========================================

def extract_email(text):

    match = re.search(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
        text
    )

    if match:
        return match.group().strip()

    return "Not Found"


# ==========================================
# Extract Phone
# ==========================================

def extract_phone(text):

    patterns = [
        r"\+91[\s-]?[6-9]\d{9}",
        r"\b[6-9]\d{9}\b"
    ]

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:
            return match.group().strip()

    return "Not Found"


# ==========================================
# Extract LinkedIn
# ==========================================

def extract_linkedin(text):

    match = re.search(
        r"(https?://)?(www\.)?linkedin\.com/in/[A-Za-z0-9_-]+",
        text,
        re.IGNORECASE
    )

    if match:
        return match.group().strip()

    return "Not Found"


# ==========================================
# Extract GitHub
# ==========================================

def extract_github(text):

    match = re.search(
        r"(https?://)?(www\.)?github\.com/[A-Za-z0-9_-]+",
        text,
        re.IGNORECASE
    )

    if match:
        return match.group().strip()

    return "Not Found"


# ==========================================
# Extract Candidate Name
# ==========================================
def extract_name(text):

    blacklist = {
        "resume",
        "curriculum vitae",
        "email",
        "contact",
        "location",
        "phone",
        "mobile",
        "profile",
        "summary",
        "objective",
        "education",
        "skills",
        "technical skills",
        "projects",
        "experience",
        "work experience",
        "internship",
        "internships",
        "certifications",
        "achievements",
        "languages",
        "developer",
        "student",
        "india",
        "tamil nadu",
        "chennai",
        "madurai",
        "tenkasi",
        "tirunelveli"
    }

    # --------------------------------------
    # Validate possible name
    # --------------------------------------
    def valid_name(name):

        name = name.strip(" :-|,\t\r\n")
        name = re.sub(r"\s+", " ", name)

        if not name:
            return False

        lower = name.lower()

        # Reject known headings/locations
        if lower in blacklist:
            return False

        # Name should contain 2-4 words
        words = name.split()

        if not (2 <= len(words) <= 4):
            return False

        # Reject blacklisted words
        for word in words:
            if word.lower() in blacklist:
                return False

        # Only allow normal name characters
        if not re.fullmatch(
            r"[A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3}",
            name
        ):
            return False

        return True

    # ======================================
    # METHOD 1: Explicit Name label
    # ======================================
    patterns = [
        r"(?im)^\s*name\s*[:\-]\s*([A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3})\s*$",

        r"(?im)^\s*candidate\s*name\s*[:\-]\s*([A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3})\s*$",

        r"(?im)^\s*full\s*name\s*[:\-]\s*([A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3})\s*$"
    ]

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:

            name = match.group(1).strip()

            if valid_name(name):
                return name

    # ======================================
    # METHOD 2: First meaningful lines
    # ======================================
    lines = text.splitlines()

    for line in lines[:15]:

        line = line.strip()

        if not line:
            continue

        # Remove email if present
        line = re.sub(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            "",
            line
        )

        # Remove phone if present
        line = re.sub(
            r"(?:\+91[\s-]?)?[6-9]\d{9}",
            "",
            line
        )

        line = line.strip(" :-|,")

        if valid_name(line):
            return line

    # ======================================
    # METHOD 3: spaCy PERSON detection
    # ======================================
    try:

        doc = nlp(text[:15000])

        candidates = []

        for ent in doc.ents:

            if ent.label_ != "PERSON":
                continue

            name = ent.text.strip()

            if valid_name(name):
                candidates.append(name)

        if candidates:
            return candidates[0]

    except Exception:
        pass

    # ======================================
    # Nothing found
    # ======================================
    return "Unknown"
    # ======================================
    # METHOD 1: Explicit "Name:" label
    # ======================================

    patterns = [
        r"(?im)^\s*name\s*[:\-]\s*([A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3})\s*$",

        r"(?im)\bname\s*[:\-]\s*([A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3})(?=\s+(?:roll|register|registration|email|mail|phone|mobile)\b)",

        r"(?im)\bcandidate\s*name\s*[:\-]\s*([A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3})",

        r"(?im)\bfull\s*name\s*[:\-]\s*([A-Za-z][A-Za-z.'-]*(?:\s+[A-Za-z][A-Za-z.'-]*){1,3})"
    ]

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:

            name = match.group(1).strip()

            if valid_name(name):
                return name

    # ======================================
    # METHOD 2: spaCy PERSON detection
    # ======================================

    try:

        doc = nlp(text[:15000])

        candidates = []

        for ent in doc.ents:

            if ent.label_ != "PERSON":
                continue

            name = ent.text.strip()

            if valid_name(name):
                candidates.append(name)

        if candidates:

            candidates.sort(
                key=lambda x: (
                    0 if 2 <= len(x.split()) <= 4 else 1,
                    len(x)
                )
            )

            return candidates[0]

    except Exception:
        pass

    # ======================================
    # METHOD 3: First lines of resume
    # ======================================

    lines = text.splitlines()

    for line in lines[:20]:

        line = line.strip()

        if not line:
            continue

        # Skip obvious headings
        if line.lower() in blacklist:
            continue

        # Remove email
        line = re.sub(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            "",
            line
        )

        # Remove phone
        line = re.sub(
            r"\+?\d[\d\s().-]{8,}\d",
            "",
            line
        )

        line = line.strip(" :-|,")

        if valid_name(line):
            return line

    return "Unknown"
    # --------------------------------------
    # Fallback: Examine first lines
    # --------------------------------------

    # Parser may have collapsed whitespace,
    # so create candidate chunks from the
    # beginning of the document.

    first_part = text[:500]

    possible_lines = re.split(
        r"[\r\n|]+",
        first_part
    )

    for line in possible_lines:

        line = line.strip()

        if not line:
            continue

        # Remove email/phone
        line = re.sub(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            "",
            line
        )

        line = re.sub(
            r"\+91[\s-]?[6-9]\d{9}",
            "",
            line
        )

        line = line.strip(" -|:")

        words = line.split()

        if not (2 <= len(words) <= 4):
            continue

        line_lower = line.lower()

        if line_lower in blacklist:
            continue

        if any(word in blacklist for word in line_lower.split()):
            continue

        if not re.fullmatch(
            r"[A-Za-z][A-Za-z .'-]+",
            line
        ):
            continue

        return line

    return "Unknown"


# ==========================================
# Extract Skills
# ==========================================

def extract_skills(text):

    text_lower = text.lower()

    # Use NLTK without requiring punkt
    tokens = tokenizer.tokenize(text_lower)

    token_text = " ".join(tokens)

    found = []

    for skill in ALL_SKILLS:

        skill_lower = skill.lower().strip()

        if not skill_lower:
            continue

        # ----------------------------------
        # Multi-word skills
        # ----------------------------------

        if " " in skill_lower:

            if re.search(
                r"(?<!\w)" +
                re.escape(skill_lower) +
                r"(?!\w)",
                text_lower
            ):
                found.append(skill)

        # ----------------------------------
        # Single-word skills
        # ----------------------------------

        else:

            if re.search(
                r"(?<!\w)" +
                re.escape(skill_lower) +
                r"(?!\w)",
                token_text
            ):
                found.append(skill)

    return sorted(
        list(set(found)),
        key=lambda x: x.lower()
    )


# ==========================================
# Extract Education
# ==========================================

def extract_education(text):

    education = []

    lower = text.lower()

    education_patterns = {

        "BCA": [
            r"\bbca\b",
            r"\bbachelor of computer applications\b"
        ],

        "BSC": [
            r"\bb\.?sc\b",
            r"\bbachelor of science\b"
        ],

        "BTECH": [
            r"\bb\.?tech\b",
            r"\bbachelor of technology\b"
        ],

        "BE": [
            r"\bb\.?e\b",
            r"\bbachelor of engineering\b"
        ],

        "MCA": [
            r"\bmca\b",
            r"\bmaster of computer applications\b"
        ],

        "MSC": [
            r"\bm\.?sc\b",
            r"\bmaster of science\b"
        ],

        "MBA": [
            r"\bmba\b",
            r"\bmaster of business administration\b"
        ],

        "PHD": [
            r"\bph\.?d\b",
            r"\bdoctor of philosophy\b"
        ],

        "DIPLOMA": [
            r"\bdiploma\b"
        ]
    }

    for degree, patterns in education_patterns.items():

        for pattern in patterns:

            if re.search(pattern, lower):

                education.append(degree)

                break

    return education


# ==========================================
# Extract Experience
# ==========================================

def extract_experience(text):

    experience = []

    lower = text.lower()

    # --------------------------------------
    # Years of experience
    # --------------------------------------

    year_matches = re.findall(
        r"\b(\d+(?:\.\d+)?)\+?\s+years?\b",
        lower
    )

    for years in year_matches:

        experience.append(
            f"{years} years of experience"
        )

    # --------------------------------------
    # Work experience keywords
    # --------------------------------------

    work_keywords = [
        "work experience",
        "professional experience",
        "employment",
        "worked at",
        "software developer",
        "software engineer",
        "web developer",
        "python developer",
        "java developer",
        "full stack developer"
    ]

    for keyword in work_keywords:

        if keyword in lower:

            experience.append(
                "Work experience section detected"
            )

            break

    # --------------------------------------
    # Internship
    # --------------------------------------

    if "internship" in lower or "intern" in lower:

        experience.append(
            "Internship experience detected"
        )

    return list(dict.fromkeys(experience))


# ==========================================
# Detect Projects
# ==========================================

def extract_projects(text):

    projects = []

    lower = text.lower()

    if re.search(
        r"\bprojects?\b",
        lower
    ):

        projects.append(
            "Projects section detected"
        )

    return projects


# ==========================================
# Detect Certifications
# ==========================================

def extract_certifications(text):

    certifications = []

    lower = text.lower()

    if re.search(
        r"\bcertifications?\b",
        lower
    ):

        certifications.append(
            "Certifications section detected"
        )

    return certifications


# ==========================================
# Detect Missing Sections
# ==========================================

def missing_sections(sections):

    required = [
        "summary",
        "education",
        "skills",
        "projects",
        "experience"
    ]

    missing = []

    for section in required:

        if section not in sections:

            missing.append(section)

    return missing


# ==========================================
# Resume Score
# ==========================================

def calculate_resume_score(
    skills,
    education,
    experience,
    projects,
    certifications,
    sections,
    email,
    phone
):

    score = 0

    # --------------------------------------
    # Contact Information - 10
    # --------------------------------------

    if email != "Not Found":
        score += 5

    if phone != "Not Found":
        score += 5

    # --------------------------------------
    # Skills - 20
    # --------------------------------------

    skill_count = len(skills)

    if skill_count >= 15:

        score += 20

    elif skill_count >= 10:

        score += 15

    elif skill_count >= 5:

        score += 10

    elif skill_count > 0:

        score += 5

    # --------------------------------------
    # Education - 15
    # --------------------------------------

    if education:

        score += 15

    # --------------------------------------
    # Experience - 20
    # --------------------------------------

    if experience:

        score += 20

    # --------------------------------------
    # Projects - 10
    # --------------------------------------

    if projects:

        score += 10

    # --------------------------------------
    # Certifications - 10
    # --------------------------------------

    if certifications:

        score += 10

    # --------------------------------------
    # Sections - 5
    # --------------------------------------

    section_count = len(sections)

    if section_count >= 6:

        score += 5

    elif section_count >= 4:

        score += 4

    elif section_count >= 2:

        score += 2

    return min(score, 100)


# ==========================================
# ATS Score
# ==========================================

def calculate_ats_score(
    resume_score,
    missing,
    skills,
    email,
    phone
):

    ats = resume_score

    # Missing sections
    ats -= len(missing) * 4

    # Few skills
    if len(skills) < 5:

        ats -= 5

    # Missing contact information
    if email == "Not Found":

        ats -= 5

    if phone == "Not Found":

        ats -= 5

    return max(
        0,
        min(100, ats)
    )


# ==========================================
# ATS Level
# ==========================================

def get_ats_level(score):

    if score >= 90:

        return "Excellent"

    elif score >= 75:

        return "Good"

    elif score >= 60:

        return "Average"

    else:

        return "Needs Improvement"


# ==========================================
# Generate Suggestions
# ==========================================

def generate_suggestions(
    missing,
    skills,
    email,
    phone,
    experience,
    projects,
    certifications
):

    suggestions = []

    # --------------------------------------
    # Missing sections
    # --------------------------------------

    mapping = {

        "summary":
            "Add a professional summary describing your career goals and key strengths.",

        "projects":
            "Include academic or personal projects with technologies and your contributions.",

        "experience":
            "Include internships, work experience, or relevant practical experience.",

        "skills":
            "Add more relevant technical and soft skills.",

        "education":
            "Add your educational qualifications with degree, institution, and year."
    }

    for section in missing:

        if section in mapping:

            suggestions.append(
                mapping[section]
            )

    # --------------------------------------
    # Skills
    # --------------------------------------

    if len(skills) < 5:

        suggestions.append(
            "Add more relevant technical skills to improve ATS keyword matching."
        )

    # --------------------------------------
    # Email
    # --------------------------------------

    if email == "Not Found":

        suggestions.append(
            "Add a professional email address."
        )

    # --------------------------------------
    # Phone
    # --------------------------------------

    if phone == "Not Found":

        suggestions.append(
            "Add a valid phone number."
        )

    # --------------------------------------
    # Experience
    # --------------------------------------

    if not experience:

        suggestions.append(
            "If you are a fresher, include internships, training, or practical experience."
        )

    # --------------------------------------
    # Projects
    # --------------------------------------

    if not projects:

        suggestions.append(
            "Add 2-3 relevant projects and mention the technologies used."
        )

    # --------------------------------------
    # Certifications
    # --------------------------------------

    if not certifications:

        suggestions.append(
            "Consider adding relevant technical certifications."
        )

    # --------------------------------------
    # Default
    # --------------------------------------

    if not suggestions:

        suggestions.append(
            "Your resume contains the major sections. Continue improving it with measurable achievements and job-specific keywords."
        )

    # Remove duplicates
    return list(dict.fromkeys(suggestions))


# ==========================================
# Main Program
# ==========================================

if __name__ == "__main__":

    try:

        # ----------------------------------
        # Check argument
        # ----------------------------------

        if len(sys.argv) < 2:

            print(json.dumps({
                "error": "Resume file path was not provided."
            }))

            sys.exit(1)

        file_path = sys.argv[1]

        # ----------------------------------
        # Extract resume text
        # ----------------------------------

        resume_text = extract_text(file_path)

        if not resume_text.strip():

            print(json.dumps({
                "error": "Unable to extract text from resume."
            }))

            sys.exit(1)

        # ----------------------------------
        # Detect sections
        # ----------------------------------

        sections = detect_sections(
            resume_text
        )

        missing = missing_sections(
            sections
        )

        # ----------------------------------
        # Extract information
        # ----------------------------------

        candidate_name = extract_name(
            resume_text
        )

        email = extract_email(
            resume_text
        )

        phone = extract_phone(
            resume_text
        )

        linkedin = extract_linkedin(
            resume_text
        )

        github = extract_github(
            resume_text
        )

        skills = extract_skills(
            resume_text
        )

        education = extract_education(
            resume_text
        )

        experience = extract_experience(
            resume_text
        )

        projects = extract_projects(
            resume_text
        )

        certifications = extract_certifications(
            resume_text
        )

        # ----------------------------------
        # Resume Score
        # ----------------------------------

        resume_score = calculate_resume_score(
            skills,
            education,
            experience,
            projects,
            certifications,
            sections,
            email,
            phone
        )

        # ----------------------------------
        # ATS Score
        # ----------------------------------

        ats_score = calculate_ats_score(
            resume_score,
            missing,
            skills,
            email,
            phone
        )

        ats_level = get_ats_level(
            ats_score
        )

        # ----------------------------------
        # Suggestions
        # ----------------------------------

        suggestions = generate_suggestions(
            missing,
            skills,
            email,
            phone,
            experience,
            projects,
            certifications
        )

        # ----------------------------------
        # Final Result
        # ----------------------------------

        result = {

            "candidate_name": candidate_name,

            "email": email,

            "phone": phone,

            "linkedin": linkedin,

            "github": github,

            "skills": skills,

            "education": education,

            "experience": experience,

            "projects": projects,

            "certifications": certifications,

            "sections": sections,

            "missing_sections": missing,

            "resume_score": resume_score,

            "ats_score": ats_score,

            "ats_level": ats_level,

            "suggestions": suggestions

        }

        # ----------------------------------
        # IMPORTANT:
        # Print ONLY JSON
        # ----------------------------------

        print(
            json.dumps(
                result,
                ensure_ascii=False
            )
        )

    except Exception as e:

        # ----------------------------------
        # Return errors as JSON
        # ----------------------------------

        error_result = {

            "error": str(e)

        }

        print(
            json.dumps(
                error_result,
                ensure_ascii=False
            )
        )

        sys.exit(1)