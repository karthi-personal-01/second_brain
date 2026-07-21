# SecondSelf: Your Personal AI Second Brain

SecondSelf is an end-to-end personal AI second brain that allows you to capture notes, links, and documents, automatically categorizes and tags them using LLM-based PARA organization, dynamically links them based on semantic embeddings, visualizes them as an interactive 2D graph, and lets you query your compiled knowledge using Retrieval-Augmented Generation (RAG).

---

## Features

1.  **Ingestion & Capture (`capture.py`)**: One command captures notes, scrapes HTML web content, or extracts text from PDF and text documents into `raw/` JSON records.
2.  **PARA Classification (`classify.py`)**: Uses Groq Llama 3 to classify raw captures into Projects, Areas, Resources, or Archives with automatic tag lists and executive summaries.
3.  **Semantic Auto-Linker (`link.py`)**: Generates embeddings locally using `sentence-transformers` and links related notes together via double brackets (`[[note-id]]`) automatically.
4.  **Graph Construction (`build_graph.py`)**: Compiles notes and relationships into a unified `data/graph.json` network structure.
5.  **RAG Q&A Engine (`ask.py`)**: Performs semantic similarity searches to retrieve matching context and synthesize accurate answers with citations.
6.  **Interactive Dashboard (`app.py`)**: Hosts a Streamlit interface featuring a force-directed Vis.js network visualization and an interactive RAG chat window.

---

## Installation & Setup

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/your-username/secondself.git
    cd secondself
    ```

2.  **Install Python Dependencies**:
    Make sure you have Python 3.9+ installed, then run:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Configure API Keys**:
    Export your Groq API key as an environment variable:
    ```bash
    # Windows PowerShell
    $env:GROQ_API_KEY="your-groq-api-key"
    
    # Linux / macOS
    export GROQ_API_KEY="your-groq-api-key"
    ```

---

## Usage Guide

### 1. Ingestion / Capture
Capture notes, web links, or local document files:
```bash
# Capture a quick thought
python capture.py --note "Remember to study transformers multi-head attention mechanism."

# Scrape and capture a web page
python capture.py --link "https://example.com/interesting-post"

# Ingest a PDF or Text Document
python capture.py --file "./path/to/notes.pdf"
```

### 2. Processing and Self-Organization
Run the sorting and linking pipelines:
```bash
# Classify captures into PARA directories (requires GROQ_API_KEY)
python classify.py

# Compute embeddings and establish related note links
python link.py

# Compile network representation of the brain
python build_graph.py
```

### 3. Ask Your Brain (RAG Search)
Query your notes library using natural language:
```bash
python ask.py "What did I write down about transformers?"
```

### 4. Open the Interactive Dashboard
Launch the Streamlit web dashboard to visualize your brain and interact with the chatbot:
```bash
streamlit run app.py
```

---

## Running Tests

Verify components using the built-in test suite:
```bash
python -m unittest tests/test_pipelines.py
```
