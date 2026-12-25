import pdfplumber
import docx
import re
import os


# -----------------------------
# Read PDF
# -----------------------------
def read_pdf(file_path):
    text = ""

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

    return text


# -----------------------------
# Read DOCX
# -----------------------------
def read_docx(file_path):
    document = docx.Document(file_path)

    text = ""

    # Read normal paragraphs
    for para in document.paragraphs:
        if para.text.strip():
            text += para.text + "\n"

    # Read tables
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text.strip():
                    text += cell.text + "\n"

    return text

# -----------------------------
# Extract Text
# -----------------------------
def extract_text(file_path):

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        text = read_pdf(file_path)

    elif extension == ".docx":
        text = read_docx(file_path)

    else:
        raise Exception("Unsupported File")

    return clean_text(text)


# -----------------------------
# Clean Resume
# -----------------------------
# -----------------------------
# Clean Resume
# -----------------------------
def clean_text(text):

    # Normalize Windows line endings
    text = text.replace("\r\n", "\n")
    text = text.replace("\r", "\n")

    # Remove excessive spaces/tabs but KEEP line breaks
    text = re.sub(r'[ \t]+', ' ', text)

    # Remove excessive blank lines
    text = re.sub(r'\n\s*\n+', '\n', text)

    return text.strip()


# -----------------------------
# Detect Resume Sections
# -----------------------------
def detect_sections(text):

    sections = []

    headings = {

        "summary":["summary","profile","objective"],

        "education":["education","academic"],

        "skills":["skills","technical skills"],

        "projects":["projects"],

        "experience":["experience","work experience","employment"],

        "internship":["internship","internships"],

        "certifications":["certification","certifications"],

        "achievements":["achievement","achievements"],

        "languages":["languages"]

    }

    lower = text.lower()

    for key, words in headings.items():

        for word in words:

            if word in lower:

                sections.append(key)

                break

    return sections
