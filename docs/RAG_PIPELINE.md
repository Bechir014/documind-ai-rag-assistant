# RAG pipeline

1. PyMuPDF extracts text page by page. Very low text density produces an explicit `ocr_required` state.
2. Text cleaning repairs PDF hyphenation, whitespace, and control characters.
3. Page-local chunks preserve `document_id`, `document_name`, `page_number`, and `chunk_id`.
4. `all-MiniLM-L6-v2` creates normalized local embeddings; Chroma stores them persistently using cosine distance.
5. A question may search the complete collection or a single document. Results below the configured relevance threshold are discarded.
6. With no relevant result, the application refuses to guess before calling an LLM.
7. Relevant blocks are marked as untrusted data in a strict grounded prompt.
8. The answer and exact retrieved excerpts are returned separately, so citations do not depend on invented LLM references.

The default mock provider makes the full retrieval and citation flow demonstrable without a paid key. It quotes the strongest passage rather than attempting fluent synthesis.
