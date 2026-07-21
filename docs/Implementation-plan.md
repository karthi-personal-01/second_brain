# Implementation Plan: SecondSelf AI Second Brain

This implementation plan divides the project development into four distinct phases (corresponding to the weekly milestones in [PROBLEM_STATEMNT.md](file:///c:/Users/karth/Desktop/project_A/PROBLEM_STATEMNT.md)), detailing tasks, files to create, schemas, and test/verification plans.

---

## User Review Required

> [!IMPORTANT]
> **API & Model Selection**: By default, this plan uses **Groq API** with Llama 3 for classification and Q&A synthesis, and a **local `sentence-transformers`** model for embedding notes. Please ensure you have a free Groq API key or notify me if you prefer to use local Ollama instead.

> [!WARNING]
> **Streamlit Cloud Storage Persistence**: Streamlit Cloud has ephemeral disk storage. Any new note captures on a deployed app will be lost when the container restarts. The recommended approach is to commit captures back to your GitHub repository using the GitHub API, or connect to a lightweight external database (e.g., Supabase / S3).

---

## Open Questions

> [!IMPORTANT]
> 1. **Groq vs. Local Ollama**: Do you have a Groq API key available, or would you prefer a fully local setup using Ollama?
> 2. **Streamlit Deployment Persistence**: Which persistence model do you prefer for Streamlit deployment: committing new files back to GitHub programmatically, or database-driven storage (e.g., Supabase)?
> 3. **Document Formats**: Are there specific file formats you plan to capture besides PDF, Markdown, and TXT?

---

## Proposed Changes

### Phase 1 — Ingestion & Capture Pipeline (Week 1)

Scaffold the directory tree, create standard capture schemas, and build a command-line script to ingest text, files, and URLs.

#### [NEW] [requirements.txt](file:///c:/Users/karth/Desktop/project_A/requirements.txt)
Initialize requirements file with core dependencies:
```text
groq>=0.9.0
sentence-transformers>=3.0.0
streamlit>=1.35.0
beautifulsoup4>=4.12.0
requests>=2.31.0
pypdf>=4.2.0
pyyaml>=6.0.0
pydantic>=2.7.0
```

#### [NEW] [capture.py](file:///c:/Users/karth/Desktop/project_A/capture.py)
*   Implements argparse CLI: `--note`, `--link`, and `--file`.
*   Scrapes links using `BeautifulSoup` to extract page content.
*   Parses `.pdf` files using `pypdf` and plain text files directly.
*   Generates a JSON record in `raw/capture_<uuid>.json` containing `id`, `timestamp`, `type`, `source`, `title`, and `content`.

---

### Phase 2 — Organization, PARA Classification, & Semantic Linking (Week 2)

Transform raw captures into formatted markdown notes inside the `wiki/` directory and calculate embeddings to construct relationships.

#### [NEW] [classify.py](file:///c:/Users/karth/Desktop/project_A/classify.py)
*   Reads files from `raw/`.
*   Queries Groq LLM (`llama3-8b-8192`) requesting structured JSON: category (`projects`, `areas`, `resources`, `archives`), tags, a one-line summary, and clean body text.
*   Writes the output as a Markdown file under `wiki/<category>/<sanitized-title>.md` with YAML frontmatter.

#### [NEW] [link.py](file:///c:/Users/karth/Desktop/project_A/link.py)
*   Initializes `sentence-transformers/all-MiniLM-L6-v2`.
*   Maintains a JSON embedding database `data/embeddings.json` mapped by file ID.
*   Computes cosine similarity between new and existing notes.
*   Appends `[[other-note-id]]` markdown links under a `## Related Notes` section for notes with similarity $\ge 0.65$.

---

### Phase 3 — Graph Construction & Visualization (Week 3)

Parse the Markdown notes and their auto-generated links to compile a graph network and render it interactively.

#### [NEW] [build_graph.py](file:///c:/Users/karth/Desktop/project_A/build_graph.py)
*   Scans `wiki/` recursively.
*   Parses frontmatter and regex-extracts target link IDs.
*   Outputs unified graph nodes and edges schema to `data/graph.json`.

#### [NEW] [app.py](file:///c:/Users/karth/Desktop/project_A/app.py)
*   Sets up the initial Streamlit dashboard structure.
*   Renders the network visualization by embedding a custom Vis.js force-directed HTML component via `streamlit.components.v1.html`.
*   Maps PARA categories to node colors and displays note summaries on hover.

---

### Phase 4 — Semantic Q&A Search & Deployment (Week 4)

Add a natural language query interface backed by retrieval-augmented generation and package the system for public hosting.

#### [NEW] [ask.py](file:///c:/Users/karth/Desktop/project_A/ask.py)
*   Embeds the user's search query.
*   Performs a similarity search against all active note embeddings in `data/embeddings.json`.
*   Retrieves the top-K relevant notes (e.g., top 3).
*   Constructs a prompt and queries Groq Llama 3 for a synthesized response referencing source files.

#### [MODIFY] [app.py](file:///c:/Users/karth/Desktop/project_A/app.py)
*   Integrates the query interface (chat interface or search bar) into the Streamlit UI.
*   Wires note retrieval and the graph component together: clicking a graph node shows its contents in a side drawer; answering a query highlights relevant nodes.

#### [NEW] [README.md](file:///c:/Users/karth/Desktop/project_A/README.md)
*   Provides instructions for setup, dependency installation, configuring API keys, and local/production deployments.

---

## Verification Plan

### Automated Tests
1.  **Unit Tests (`tests/test_pipelines.py`)**:
    *   Verify content extraction inside `capture.py` (link parsing and PDF text extraction).
    *   Verify cosine similarity threshold logic in `link.py`.
    *   Verify YAML parsing and graph export correctness in `build_graph.py`.

### Manual Verification
1.  **Ingestion Flow**: Capture a set of 15 sample notes covering mixed tech topics, verify they are classified into correct PARA folders, and check that similarity-based back-links appear.
2.  **Visual Graph Explorer**: Open the Streamlit dashboard, click-drag graph nodes, hover over them to view summaries, and verify clicking a node populates the sidebar note reader.
3.  **RAG Q&A Test**: Query the dashboard with specific questions from the captured dataset, verifying citations are returned and match the underlying documents.
