
import fitz
from docx import Document


def parse_document(uploaded_file):

    filename = uploaded_file.name.lower()
    text = ""

    if filename.endswith(".pdf"):

        pdf = fitz.open(
            stream=uploaded_file.getvalue(),
            filetype="pdf"
        )

        for page in pdf:
            text += page.get_text() + "\n"

        pdf.close()

    elif filename.endswith(".docx"):

        document = Document(uploaded_file)

        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"

    elif filename.endswith(".txt"):

        text = uploaded_file.getvalue().decode(
            "utf-8",
            errors="ignore"
        )

    else:
        raise ValueError("Unsupported document format")

    if not text.strip():
        raise ValueError("No readable text found in document")

    return text


def extract_sections(text):

    sections = []
    current_heading = "Introduction"
    current_content = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        if (
            len(line) < 100
            and len(line.split()) <= 12
            and line.endswith(":")
        ):

            if current_content:
                sections.append({
                    "heading": current_heading,
                    "content": " ".join(current_content)
                })

            current_heading = line.rstrip(":")
            current_content = []

        else:
            current_content.append(line)

    if current_content:
        sections.append({
            "heading": current_heading,
            "content": " ".join(current_content)
        })

    return sections
