import re


def normalize(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.lower()))


def token_recall(actual: str, expected: str) -> float:
    expected_tokens = normalize(expected)
    if not expected_tokens:
        return 0.0
    return len(normalize(actual) & expected_tokens) / len(expected_tokens)


def citation_correct(citations: list[dict], expected_document: str, expected_page: int) -> bool:
    return any(
        item["document_name"] == expected_document and item["page_number"] == expected_page
        for item in citations
    )


def context_precision(citations: list[dict], expected_answer: str) -> float:
    if not citations:
        return 0.0
    expected_tokens = normalize(expected_answer)
    relevant = sum(bool(normalize(item["excerpt"]) & expected_tokens) for item in citations)
    return relevant / len(citations)
