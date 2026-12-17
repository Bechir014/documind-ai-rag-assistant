import argparse
import json
from pathlib import Path

import requests

from app.evaluation.metrics import citation_correct, context_precision, token_recall


def run(dataset_path: Path, api_url: str, document_id: str) -> list[dict]:
    dataset = json.loads(dataset_path.read_text(encoding="utf-8"))
    results = []
    for case in dataset:
        response = requests.post(
            f"{api_url.rstrip('/')}/api/chat/ask",
            json={"question": case["question"], "document_id": document_id}, timeout=120,
        )
        response.raise_for_status()
        actual = response.json()
        results.append({
            "question": case["question"],
            "answer_token_recall": token_recall(actual["answer"], case["expected_answer"]),
            "context_precision": context_precision(actual["citations"], case["expected_answer"]),
            "citation_correct": citation_correct(actual["citations"], case["expected_document"], case["expected_page"]),
            "response_ms": actual["response_ms"],
        })
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate a previously uploaded DocuMind document.")
    parser.add_argument("document_id", help="ID returned by POST /api/documents/upload")
    parser.add_argument("--dataset", type=Path, default=Path("evaluation/dataset.json"))
    parser.add_argument("--api-url", default="http://localhost:8000")
    args = parser.parse_args()
    print(json.dumps(run(args.dataset, args.api_url, args.document_id), indent=2))
