import fitz
import pytest


class FakeEmbedder:
    """Small deterministic semantic-ish embedder for offline integration tests."""

    terms = ["revenue", "risk", "security", "customer", "profit", "energy"]

    def embed(self, texts: list[str]) -> list[list[float]]:
        vectors = []
        for text in texts:
            lowered = text.lower()
            vector = [float(lowered.count(term)) for term in self.terms]
            if not any(vector):
                vector[-1] = 0.01
            norm = sum(value * value for value in vector) ** 0.5
            vectors.append([value / norm for value in vector])
        return vectors


@pytest.fixture
def sample_pdf_bytes() -> bytes:
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "Annual report 2025. Revenue reached 42 million euros. Customer security is a key risk.")
    content = document.tobytes()
    document.close()
    return content
