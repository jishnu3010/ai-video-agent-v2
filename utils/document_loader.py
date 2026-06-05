"""
Document Loader - Extracts text from PDF or plain text input.
"""

import os


def load_context(pdf_path: str = None, text: str = None) -> str:
    """Load and return text context from PDF or raw text."""
    if text:
        return text.strip()

    if pdf_path:
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        try:
            import pypdf
            reader = pypdf.PdfReader(pdf_path)
            pages = [page.extract_text() for page in reader.pages if page.extract_text()]
            content = "\n\n".join(pages)
            print(f"   Extracted {len(pages)} pages, {len(content)} characters")
            return content
        except ImportError:
            raise ImportError("pypdf not installed. Run: pip install pypdf")

    raise ValueError("Provide either pdf_path or text.")