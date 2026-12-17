# Evaluation

The evaluation runner measures answer token recall, context precision, citation correctness, and end-to-end latency against an explicit JSON dataset. Run it only after uploading the matching evaluation PDF and pass its document ID:

```powershell
python -m app.evaluation.evaluation_runner <document-id>
```

No performance score is claimed in this repository. Results depend on the uploaded corpus, provider, model, threshold, and questions.

## Limitations

Lexical answer recall does not establish semantic equivalence or factual faithfulness. Context precision uses token overlap and can miss paraphrases. Citation correctness checks document/page identity but cannot alone prove that a claim follows from an excerpt. A serious evaluation should add human review, adversarial prompt-injection cases, a larger domain-specific dataset, and model-graded metrics whose own uncertainty is reported.
