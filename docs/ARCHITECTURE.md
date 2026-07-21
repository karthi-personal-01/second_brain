# SecondSelf: Personal AI Second Brain — Architectural Blueprint

This document outlines the detailed system architecture, data models, processing pipelines, and deployment strategies for **SecondSelf**, a self-organizing personal knowledge base.

---

## 1. System Overview & Data Flow

SecondSelf is organized as a pipeline where raw captures are transformed into structured, linked, and searchable knowledge, visualized as an interactive graph and queried using Retrieval-Augmented Generation (RAG).

```mermaid
graph TD
    %% Ingestion Phase
    A[User Capture: Note/Link/File] -->|capture.py| B[(raw/ Directory)]
    
    %% Processing Phase
    B -->|classify.py| C[Groq LLM Llama 3]
    C -->|PARA Classify + Summary| D[wiki/ Markdown File]
    
    %% Linking Phase
    D -->|link.py| E[Embedding Model: sentence-transformers]
    E -->|Note Embeddings| F[(Embeddings Database / Cache)]
    F -->|Cosine Similarity Matrix| G[Auto-Link Linker]
    G -->|Update Markdown Links| D
    
    %% Graph Construction
    D -->|build_graph.py| H[Graph Compiler]
    H -->|Extract frontmatter & links| I[graph.json]
    
    %% User Interface & RAG
    J[User Query] -->|app.py Q&A| K[RAG Engine ask.py]
    I -->|Visualize Graph| L[Streamlit Frontend App]
    K -->|Query Embedding| E
    K -->|Retrieve Top-K Notes| D
    K -->|Synthesize Response| C
    C -->|Answer with Citations| L
```

---

## 2. Directory Structure & Organization

The project will follow a modular Python structure designed for easy command-line usage during ingestion and clean integration into the Streamlit UI.

```text
secondself/
├── raw/                      # Raw incoming notes, scraped web content, or text copies of files
├── wiki/                     # Self-organized notes grouped by PARA categories (Projects, Areas, Resources, Archives)
│   ├── projects/             # Active commitments with a deadline/goal
│   ├── areas/                # Ongoing responsibilities or long-term standards
│   ├── resources/            # Topics or interests of general reference
│   └── archives/             # Inactive items from the other three categories
├── data/
│   ├── embeddings.json       # Cache storing note filepaths mapped to their embedding vectors
│   └── graph.json            # Generated nodes and edges schema for the UI
├── capture.py                # CLI tool to ingest notes, URLs, or files into raw/
├── classify.py               # Module to classify raw/ files via LLM and move to wiki/
├── link.py                   # Embedding extraction and note-to-note similarity linker
├── build_graph.py            # Parser to compile markdown files and frontmatter into nodes/edges JSON
├── ask.py                    # Core RAG querying logic integrating embeddings and LLM
├── app.py                    # Streamlit dashboard containing the Vis.js graph and search interface
├── requirements.txt          # Python dependency specifications
└── README.md                 # Setup and run guide
```

---

## 3. Data Schema & File Formats

### 3.1 Raw Captures (`raw/`)
Every capture is saved as a JSON file to preserve metadata (source, captured timestamp, unique ID) and content integrity.

**Example `raw/capture_<uuid>.json`:**
```json
{
  "id": "a9f3b8c2-4d2a-4f8a-9e1b-8c6d7e9f0a2b",
  "timestamp": "2026-07-08T22:07:20Z",
  "type": "link", 
  "source": "https://simonwillison.net/2024/Jun/25/llms-in-the-browser/",
  "title": "Running LLMs in the browser",
  "content": "Full text scraped from the website content goes here..."
}
```

### 3.2 Processed Wiki Notes (`wiki/`)
Notes in the wiki are saved as Markdown files. Metadata is stored in a YAML frontmatter block, and connections are represented via inline double-bracket links (e.g., `[[related-note-id]]`).

**Example `wiki/resources/running-llms-in-the-browser.md`:**
```markdown
---
id: a9f3b8c2-4d2a-4f8a-9e1b-8c6d7e9f0a2b
title: Running LLMs in the browser
category: resources
tags: [webgpu, local-llm, javascript, chrome]
summary: A comprehensive review of browser-based AI inference technologies using WebGPU and WASM.
captured_at: 2026-07-08T22:07:20Z
---

# Running LLMs in the browser

Original Source: https://simonwillison.net/2024/Jun/25/llms-in-the-browser/

Full text scraped from the website content goes here...

## Related Notes
- [[another-note-id-1]] (Auto-linked based on semantic similarity)
- [[another-note-id-2]]
```

### 3.3 Graph Data Schema (`data/graph.json`)
This structure is ready to be consumed by the frontend Javascript visualization library.

```json
{
  "nodes": [
    {
      "id": "a9f3b8c2-4d2a-4f8a-9e1b-8c6d7e9f0a2b",
      "label": "Running LLMs in the browser",
      "category": "resources",
      "summary": "A comprehensive review of browser-based AI inference technologies using WebGPU and WASM.",
      "tags": ["webgpu", "local-llm", "javascript"]
    }
  ],
  "edges": [
    {
      "id": "edge_a9f3..._another-note-id-1",
      "from": "a9f3b8c2-4d2a-4f8a-9e1b-8c6d7e9f0a2b",
      "to": "another-note-id-1",
      "value": 0.82
    }
  ]
}
```

---

## 4. Pipeline Details & Component Design

### 4.1 Ingestion Pipeline (`capture.py`)
Responsible for accepting diverse inputs and writing formatted records to `raw/`.
*   **Notes CLI**: `python capture.py --note "Idea about local vector stores..."`
*   **Web Scraping**: `python capture.py --link "https://example.com/article"`
    *   Uses `requests` + `beautifulsoup4` to fetch content, extract title, and clean up HTML tag boilerplate (or `trafilatura` for clean main-body text extraction).
*   **Files CLI**: `python capture.py --file "c:/path/to/research_paper.pdf"`
    *   Uses text extraction libraries (like `pypdf` for PDFs, or plain read for `.txt`/`.md`).
*   **UUID**: Generates a version 4 UUID as the primary identifier.

### 4.2 Auto-Classify Pipeline (`classify.py`)
Converts raw JSON captures to the structured Markdown format in `wiki/`.
*   Uses a free LLM on **Groq** (e.g., `llama3-8b-8192`) with a structured system prompt.
*   **Prompt design**: Must return JSON matching a specific schema:
    ```json
    {
      "category": "projects | areas | resources | archives",
      "tags": ["tag1", "tag2"],
      "summary": "One-line executive summary",
      "cleaned_markdown_content": "# Title\n\nBody content formatting..."
    }
    ```
*   Based on the returned `"category"`, the script moves/saves the file to the corresponding folder: `wiki/<category>/<sanitized-title>.md`.

### 4.3 Embedding & Similarity Auto-Linker (`link.py`)
Runs offline or as a post-classification hook to create the network structure of the second brain.
*   **Embedding Extraction**: Uses local `sentence-transformers/all-MiniLM-L6-v2` (fast, lightweight, and requires no API keys).
*   **Embedding Database**: For simplicity and low-footprint, maintains a `data/embeddings.json` mapping `note_id -> embedding_vector`.
*   **Semantic Matching**:
    1.  Load all embeddings.
    2.  For a new note $N$, compute the cosine similarity against all other notes.
    3.  If similarity score exceeds a configured threshold (e.g., $\text{sim} \ge 0.65$), register an edge.
    4.  Auto-append markdown link references (e.g., `[[other-note-id]]`) inside the note file or in a designated `## Related Notes` section.

### 4.4 Graph Generation (`build_graph.py`)
*   Scans the `wiki/` directory recursively.
*   Parses frontmatter of all `.md` files to extract node labels, IDs, categories, and tags.
*   Regex matches link patterns (e.g., `\[\[(.*?)\]\]`) inside the note content to extract target IDs.
*   Outputs the parsed data structures into `data/graph.json`.

---

## 5. Q&A Engine & RAG Architecture (`ask.py`)

A pure Retrieval-Augmented Generation implementation over local notes.

```mermaid
sequenceDiagram
    actor User
    participant App as app.py (UI)
    participant Ask as ask.py (RAG)
    participant Embed as Sentence-Transformers
    participant DB as Embeddings Store
    participant LLM as Groq (Llama 3)
    
    User->>App: Submits question: "What are the limits of WebGPU?"
    App->>Ask: Invoke ask("What are the limits of WebGPU?")
    Ask->>Embed: Embed question string
    Embed-->>Ask: Return query vector
    Ask->>DB: Fetch all note vectors
    Ask->>Ask: Calculate cosine similarities
    Ask->>Ask: Select top-K most similar notes (e.g., top 3)
    Ask->>LLM: Send system prompt + contexts + question
    Note over LLM: Synthesizes answer using only retrieved context
    LLM-->>Ask: Return structured response (Answer + Citations)
    Ask-->>App: Pass response
    App-->>User: Render text answer with interactive note source tags
```

### Prompt Engineering for RAG
The prompt sent to Groq Llama 3 will explicitly restrict model hallucinations by forcing it to rely exclusively on the provided context:
```text
System Prompt:
You are SecondSelf, a personal AI second brain. Answer the user's question using ONLY the retrieved notes context provided below. If the answer cannot be found in the context, state "I do not have notes referencing this information." Do not use external knowledge. Always cite your sources by referencing the note titles.

---
Context Notes:
[Note Title 1]
[Note Content 1]

[Note Title 2]
[Note Content 2]
---

User Question: {question}
```

---

## 6. Frontend Visualization & Search Interface (`app.py`)

The user interface will be built using **Streamlit**, featuring a double-column layout or a stacked split layout for the visualization and Q&A features.

### 6.1 Interactive Graph Layout
*   **Embedding Javascript**: Because Streamlit has limited native interactive plotting, the force-directed graph will be rendered in a custom HTML template using **Vis.js Network** (or Cytoscape.js) and embedded using `streamlit.components.v1.html()`.
*   **Vis.js Configurations**:
    *   **Nodes**: Styled with colors mapped to PARA categories (e.g., Projects = Coral, Areas = Emerald, Resources = Sapphire, Archives = Slate). Pulse/fade micro-animations can be achieved using Vis.js custom physics options or simple CSS transition attributes.
    *   **Edges**: Straight lines representing semantic link connections.
    *   **Hover popups**: Show node titles, summary, and categories immediately on cursor hover.
    *   **Interactivity**: Left-click on a node inside the iframe registers an event that updates the Streamlit sidebar/panel to show the full note content.

### 6.2 Streamlit User Interface Draft
*   **Main Window**: Interactive 2D knowledge graph taking up 70% of the screen height.
*   **Interactive Sidebar**:
    *   **Note viewer**: Shows full markdown content of the note currently selected/clicked on the graph.
    *   **Capture drawer**: A simple text field to quickly ingest new notes on the fly.
*   **Bottom Pane (Search & Chat)**:
    *   A clean chatbot message history style component.
    *   Ask a question → RAG responds → returns answer + clickable citations. Click on a citation to focus/highlight that node on the graph.

---

## 7. Verification & Deployment Plan

### 7.1 Local Verification
*   **Unit Tests**: Standardize verification of text extraction in `capture.py`, prompt formats in `classify.py`, and cosine similarity math in `link.py`.
*   **Integration Test**: Mock 15 mock note records representing overlapping topics, run ingestion pipelines, assert that the graph correctly connects related notes, and assert that the RAG model successfully retrieves correct contextual files to answer test questions.

### 7.2 Deployment (Public URL)
*   **Streamlit Cloud**: Deploy directly from a GitHub repository.
*   **Secret Management**: Configure `GROQ_API_KEY` and other sensitive environmental tokens in Streamlit Cloud's built-in Secret Manager.
*   **Data Persistence**: Since Streamlit Cloud's filesystem is ephemeral, the application can either:
    1.  Commit wiki content changes back to the repository via GitHub API when new captures are made (re-triggering building).
    2.  Use a lightweight cloud file storage backend (e.g., Supabase, Amazon S3, or a clean Git Integration pipeline) to store and load notes dynamically. For a fully self-contained setup, checking files into a private GitHub repository and using git pulls/pushes programmatically is the most elegant approach.
