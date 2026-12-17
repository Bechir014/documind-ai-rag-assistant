import hashlib
import re
from pathlib import Path

_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]+")


def safe_pdf_filename(filename: str) -> str:
    name = Path(filename).name
    stem = _SAFE_CHARS.sub("_", Path(name).stem).strip("._")[:100] or "document"
    return f"{stem}.pdf"


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def validate_pdf(content: bytes, filename: str, max_size_mb: int) -> None:
    if not filename.lower().endswith(".pdf"):
        raise ValueError("Only PDF files are accepted.")
    if not content.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF.")
    if len(content) > max_size_mb * 1024 * 1024:
        raise ValueError(f"File exceeds the {max_size_mb} MB limit.")
