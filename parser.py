import io
import re


def extract_resume_text(uploaded_file) -> str:
    """
    Extracts plain text from an uploaded PDF resume.
    Uses PyMuPDF (fitz) to read each page and join the text.
    """
    try:
        import fitz  # PyMuPDF
        file_bytes = io.BytesIO(uploaded_file.read())
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text())
        doc.close()
        full_text = "\n".join(pages_text).strip()
        if not full_text:
            return ""
        return full_text
    except Exception as e:
        raise RuntimeError(f"Failed to read PDF: {str(e)}")


def clean_text(text: str) -> str:
    """
    Removes excessive whitespace and blank lines from extracted text.
    """
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)
    return text.strip()
