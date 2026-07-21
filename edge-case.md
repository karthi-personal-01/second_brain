# SecondSelf AI Second Brain — Edge Cases & Corner Scenarios

This document analyzes the technical edge cases, error conditions, and corner scenarios for the **SecondSelf** personal AI second brain, along with their proposed architectural mitigations.

---

## 1. Ingestion & Capture Pipeline (`capture.py`)

### 1.1 Web Scraping Failures
*   **Scenario**: User attempts to capture a link (`--link`) that is behind a paywall/login, protected by Cloudflare/CAPTCHA, or built entirely as a client-side Single Page Application (SPA) with JavaScript rendering.
*   **Implication**: BeautifulSoup receives empty content, cookie wall headers, or dynamic JS scripts rather than page text.
*   **Mitigation**:
    *   Implement user-agent masking to bypass basic bot-detection blockers.
    *   Set a strict request timeout (15 seconds) to prevent infinite hanging.
    *   Check length of parsed text; if below a minimum threshold (e.g., 100 characters), save the HTTP response header or a warning note that content extraction failed, falling back to saving the raw URL only.

### 1.2 Non-Extractable Document Files
*   **Scenario**: User uploads or points to a PDF containing scanned images (OCR required) or an encrypted/password-protected file.
*   **Implication**: `pypdf` extracts empty text strings or throws decryption errors, saving empty captures to `raw/`.
*   **Mitigation**:
    *   Log decryption errors gracefully instead of crashing.
    *   If extracted text is empty, check PDF metadata to verify if it has pages and write a fallback capture note: *"Scanned PDF Document: [Filename] - OCR required to extract text content."*

### 1.3 Charset Encodings & Huge File Inputs
*   **Scenario**: User captures a multi-gigabyte text log file, or a file with legacy non-UTF-8 encodings (e.g., ISO-8859-1 or Windows-1252).
*   **Implication**: Script crashes due to memory exhaustion (OOM) or throws decoding/unicodedecode errors.
*   **Mitigation**:
    *   Open files with `encoding="utf-8", errors="ignore"` or `errors="replace"` to prevent crash on non-UTF-8 bytes.
    *   Cap file capture size at 10MB; display an warning message if file size exceeds the cap.

---

## 2. Classification & Processing Pipeline (`classify.py`)

### 2.1 Context Window Constraints
*   **Scenario**: Scraped web contents or large document captures exceed the LLM's prompt context limit (e.g. Llama 3's limit of 8,192 tokens).
*   **Implication**: Groq API returns a context-overflow error (HTTP 400).
*   **Mitigation**:
    *   Truncate raw capture body text (e.g., `content[:6000]` or character-limit caps) before sending to the LLM.
    *   Ensure the summary is still generated from the truncated chunk, preserving essential metadata.

### 2.2 LLM JSON Output Deviations
*   **Scenario**: LLM response fails to return valid JSON, is truncated, or returns non-standard categories (e.g. "personal" instead of "areas").
*   **Implication**: Python's `json.loads()` throws a `ValueError`, halting the categorization pipeline.
*   **Mitigation**:
    *   Force structured outputs using the Groq JSON response format parameter: `response_format={"type": "json_object"}`.
    *   Implement fallback parser that uses regular expressions to find categories or falls back to category `"resources"` when parsing completely fails.

### 2.3 Filename Collisions
*   **Scenario**: User captures two separate notes titled "Meeting Notes" or scrapes different pages containing the same header title.
*   **Implication**: The system sanitizes both titles to `meeting-notes.md`, causing one note to overwrite the other in `wiki/`.
*   **Mitigation**:
    *   Check if the destination path `wiki/<category>/<sanitized-title>.md` already exists.
    *   If it exists, append the first 8 characters of the capture's unique UUID to the filename (e.g., `meeting-notes-a9f3b8c2.md`).

---

## 3. Semantic Auto-Linker (`link.py`)

### 3.1 Extremely Short Notes / Empty Content
*   **Scenario**: User captures a single sentence (e.g., "Buy milk") or an empty capture file.
*   **Implication**: Embeddings vector might fail to resolve or create false-positive high similarity matches across other notes due to low information density.
*   **Mitigation**:
    *   Do not run similarity matching for notes with fewer than 10 words.
    *   Pre-populate the embedding payload with the note title and summary alongside its body text to provide structural semantic context.

### 3.2 Out-of-Sync / Stale Embeddings
*   **Scenario**: User manually edits notes in the `wiki/` folder, changing their core content, but the cached embedding in `data/embeddings.json` is not updated.
*   **Implication**: Auto-linker calculates similarity based on stale content, producing irrelevant relations.
*   **Mitigation**:
    *   Track file modification times (mtime) or hash the note contents, comparing them against saved hashes in `data/embeddings.json`. If a hash mismatch occurs, re-compute the note's embedding.

### 3.3 Large Scale Computations ($O(N^2)$ Pairwise Comparisons)
*   **Scenario**: The user accumulates a large number of notes (e.g., $N > 1000$).
*   **Implication**: Pairwise cosine similarity matrix checks become noticeably slow on local execution.
*   **Mitigation**:
    *   Cache computed embeddings and compute similarities vectorially using NumPy matrix operations (`np.dot` over standard nested loops).

---

## 4. Graph Construction (`build_graph.py`)

### 4.1 Dangling / Broken References
*   **Scenario**: User deletes a markdown file in `wiki/` manually, but other notes still contain the double-bracket reference (e.g. `[[deleted-note-id]]`).
*   **Implication**: The compiler writes an edge pointing to a non-existent node ID, which crashes or renders blank nodes in the Vis.js interface.
*   **Mitigation**:
    *   Verify target node existence before adding the edge to `graph.json`. If the ID is not in the set of existing IDs, ignore the link.

### 4.2 Code Block Link False Positives
*   **Scenario**: A code snippet captured in a note contains double brackets for arrays (e.g. `matrix[[i]]` in R or Python).
*   **Implication**: The regex matching parses `[[i]]` as a reference link.
*   **Mitigation**:
    *   Refine the link regex pattern to enforce UUID structures: `\[\[([a-fA-F0-9-]{36})\]\]`.
    *   Strip markdown code blocks (e.g. content between ` ``` `) before running link regex matchers.

---

## 5. Q&A Engine (`ask.py`)

### 5.1 Retrieval of Irrelevant / Out-of-Context Materials
*   **Scenario**: User asks a query completely unrelated to their second brain (e.g., "What is the capital of France?").
*   **Implication**: The RAG search retrieves the top-3 closest (but still irrelevant) notes, forcing them into the context, and the LLM attempts to synthesize an answer.
*   **Mitigation**:
    *   Enforce a strict similarity threshold for retrieved context notes (e.g., cosine similarity $\ge 0.35$).
    *   Instruct the LLM in the system prompt to explicitly state *"I do not have notes referencing this information"* if the retrieved documents do not contain the answer.

### 5.2 Context Window Overflows during Synthesis
*   **Scenario**: Top-K retrieved documents contain long technical guides, exceeding the context limit of the chat completion API.
*   **Implication**: Groq API call fails.
*   **Mitigation**:
    *   Compute context token counts prior to dispatching. If the limit is exceeded, reduce $K$ dynamically or summarize/truncate individual documents.

---

## 6. Dashboard Interface (`app.py`)

### 6.1 Missing Cache Files on Initial Launch
*   **Scenario**: A new user launches the Streamlit app before running the CLI capture or sync scripts.
*   **Implication**: `embeddings.json` and `graph.json` do not exist, causing file-not-found crashes on start.
*   **Mitigation**:
    *   Check for file existence in `app.py`. If absent, render a clean walkthrough/onboarding screen instructing them on how to capture their first note or click "Sync & Rebuild Brain" to initialize directories.

### 6.2 Streamlit Dynamic UI Reset / Graph Refresh Lag
*   **Scenario**: When the user queries the chatbot, Streamlit refreshes, reloading the Vis.js iframe and resetting its zoom/physics.
*   **Implication**: Frustrating UX where the network graph bounces and re-stabilizes on every chat event.
*   **Mitigation**:
    *   Persist the graph HTML component container by disabling re-renders when inputs are focused, or configure Vis.js physics stabilization to run instantly on loading.
