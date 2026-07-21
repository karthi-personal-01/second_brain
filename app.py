import os
import json
import uuid
import datetime
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

PROJECT_ROOT = Path(__file__).resolve().parent


def load_environment_file():
    env_path = PROJECT_ROOT / ".env"
    if not env_path.exists():
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_environment_file()

# Import local pipeline components
import capture
import classify
import link
import build_graph
import ask

# Page styling configuration
st.set_page_config(
    page_title="SecondSelf — Your AI Second Brain",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom css for premium appearance
st.markdown("""
<style>
    .reportview-container {
        background: #0e1117;
    }
    .main {
        background-color: #0e1117;
    }
    .stTextInput>div>div>input {
        background-color: #1f2937;
        color: #f9fafb;
    }
    .stTextArea>div>div>textarea {
        background-color: #1f2937;
        color: #f9fafb;
    }
    .stButton>button {
        background-color: #3b82f6;
        color: white;
        border-radius: 8px;
        font-weight: bold;
    }
    .stButton>button:hover {
        background-color: #2563eb;
    }
</style>
""", unsafe_allow_html=True)

# Helper function to check environment
def get_groq_api_key():
    return os.getenv("GROQ_API_KEY") or ""


def get_groq_status():
    return bool(get_groq_api_key())

def get_all_notes_dict():
    """Load notes as a lookup dict for details panel in iframe."""
    notes = ask.scan_wiki("wiki")
    notes_dict = {}
    for n in notes:
        # Load tags and summary from raw parsing if available
        # But we already scan_wiki which returns a parsed dict. We can add tags/summary to it.
        # Let's read full info
        notes_dict[n["id"]] = {
            "title": n["title"],
            "category": n["category"],
            "content": n["content"],
            # To get summary & tags, we re-parse using parse_markdown_note
            "summary": "",
            "tags": []
        }
        
    # Re-fill summary and tags using parse_markdown_note directly
    for n in notes:
        file_path = ""
        # Search path
        for root, _, files in os.walk("wiki"):
            for file in files:
                if file.lower().endswith(".md"):
                    path = os.path.join(root, file)
                    parsed = link.parse_markdown_note(path)
                    if parsed and parsed["id"] == n["id"]:
                        notes_dict[n["id"]]["summary"] = parsed["summary"]
                        notes_dict[n["id"]]["tags"] = parsed["tags"]
                        break
    return notes_dict

# Load/Initialize system
def run_rebuild():
    with st.spinner("Processing & linking captures..."):
        api_key = get_groq_api_key()
        client = None
        if api_key:
            try:
                from groq import Groq
                client = Groq(api_key=api_key)
            except Exception as exc:
                st.warning(f"Groq client could not be initialized: {exc}")
        else:
            st.info("No GROQ_API_KEY detected. Using local classification fallback.")

        raw_files = [os.path.join("raw", f) for f in os.listdir("raw") if f.lower().endswith(".json")]
        for file in raw_files:
            classify.process_single_capture(client, file, "wiki")

        link.main()
        build_graph.main()
        st.success("SecondSelf brain database updated successfully!")
        return True

def generate_visjs_html(highlight_ids=[]):
    graph_path = "data/graph.json"
    if not os.path.exists(graph_path):
        return "<div style='color: white; text-align: center; margin-top: 100px;'>No graph compiled yet. Add notes and click 'Sync & Rebuild Brain'.</div>"
        
    try:
        with open(graph_path, "r", encoding="utf-8") as f:
            graph_data = json.load(f)
    except Exception as e:
        return f"<div style='color: white;'>Error loading graph: {e}</div>"
        
    all_notes = get_all_notes_dict()
    
    html_template = """
<!DOCTYPE html>
<html>
<head>
  <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
  <script type="text/javascript" src="https://cdn.jsdelivr.net/npm/marked/marked.min.js"></script>
  <style type="text/css">
    body {
      font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
      margin: 0;
      padding: 0;
      background-color: #0e1117;
      color: #fafafa;
      display: flex;
      height: 100vh;
      overflow: hidden;
    }
    #network-container {
      flex: 1;
      height: 100%;
    }
    #detail-panel {
      width: 320px;
      background-color: #161b22;
      border-left: 1px solid #30363d;
      padding: 20px;
      overflow-y: auto;
      box-sizing: border-box;
      display: none;
      flex-shrink: 0;
    }
    .badge {
      display: inline-block;
      padding: 4px 8px;
      border-radius: 12px;
      font-size: 12px;
      font-weight: bold;
      text-transform: capitalize;
      margin-right: 5px;
      margin-bottom: 5px;
    }
    .projects { background-color: #ff6b6b; color: white; }
    .areas { background-color: #20c997; color: white; }
    .resources { background-color: #339af0; color: white; }
    .archives { background-color: #868e96; color: white; }
    .tag { background-color: #21262d; border: 1px solid #30363d; color: #8b949e; border-radius: 6px; padding: 2px 6px; font-size: 11px; margin-right: 4px; display: inline-block; }
    h3 { margin-top: 0; color: #58a6ff; }
    .section-title { font-size: 12px; color: #8b949e; text-transform: uppercase; margin-top: 15px; margin-bottom: 5px; font-weight: 600; }
    .note-body { font-size: 14px; line-height: 1.5; color: #c9d1d9; border-top: 1px solid #30363d; padding-top: 10px; margin-top: 15px; }
  </style>
</head>
<body>
  <div id="network-container"></div>
  <div id="detail-panel">
    <div id="detail-content">
      <p style="color: #8b949e;">Click a node to view details.</p>
    </div>
  </div>

  <script type="text/javascript">
    const graphData = {graph_data_placeholder};
    const highlightIds = {highlight_ids_placeholder};
    const allNotes = {all_notes_placeholder};

    // Color definitions
    const colors = {
      projects: { background: '#ff6b6b', border: '#e05353', highlight: { background: '#ff8787', border: '#e05353' } },
      areas: { background: '#20c997', border: '#12b886', highlight: { background: '#38d9a9', border: '#12b886' } },
      resources: { background: '#339af0', border: '#1c7ed6', highlight: { background: '#4dabf7', border: '#1c7ed6' } },
      archives: { background: '#868e96', border: '#495057', highlight: { background: '#adb5bd', border: '#495057' } }
    };

    // Apply colors and highlight styling to nodes
    const nodesArray = graphData.nodes.map(node => {
      const isHighlighted = highlightIds.includes(node.id);
      const catColor = colors[node.category] || colors.resources;
      
      return {
        id: node.id,
        label: node.label,
        shape: 'dot',
        size: isHighlighted ? 25 : 15,
        color: catColor,
        borderWidth: isHighlighted ? 4 : 1,
        borderWidthSelected: 2,
        shadow: isHighlighted ? { enabled: true, color: '#fcc419', size: 10 } : false,
        font: {
          color: isHighlighted ? '#fcc419' : '#fafafa',
          size: isHighlighted ? 16 : 12,
          face: 'Segoe UI'
        }
      };
    });

    const edgesArray = graphData.edges.map(edge => {
      return {
        id: edge.id,
        from: edge.from,
        to: edge.to,
        color: { color: '#30363d', highlight: '#58a6ff' },
        width: 1.5
      };
    });

    const container = document.getElementById('network-container');
    const data = {
      nodes: new vis.DataSet(nodesArray),
      edges: new vis.DataSet(edgesArray)
    };

    const options = {
      physics: {
        forceAtlas2Based: {
          gravitationalConstant: -50,
          centralGravity: 0.01,
          springLength: 100,
          springConstant: 0.08
        },
        maxVelocity: 50,
        solver: 'forceAtlas2Based',
        timestep: 0.35,
        stabilization: { iterations: 150 }
      },
      interaction: {
        hover: true,
        tooltipDelay: 200
      }
    };

    const network = new vis.Network(container, data, options);

    // Event listener for click
    network.on("click", function (params) {
      const detailPanel = document.getElementById('detail-panel');
      const detailContent = document.getElementById('detail-content');
      
      if (params.nodes.length > 0) {
        const nodeId = params.nodes[0];
        const note = allNotes[nodeId];
        
        if (note) {
          detailPanel.style.display = 'block';
          
          let tagsHtml = (note.tags || []).map(t => `<span class="tag">${t}</span>`).join('');
          let markdownBody = note.content;
          let renderedBody = marked.parse(markdownBody);
          
          detailContent.innerHTML = `
            <h3>${note.title}</h3>
            <div>
              <span class="badge ${note.category}">${note.category}</span>
            </div>
            <div class="section-title">Tags</div>
            <div>${tagsHtml || '<span style="color: #484f58; font-size: 12px;">No tags</span>'}</div>
            <div class="section-title">Summary</div>
            <p style="margin: 0; font-size: 13px; color: #8b949e;">${note.summary || 'No summary available.'}</p>
            <div class="note-body">
              ${renderedBody}
            </div>
          `;
        }
      } else {
        detailPanel.style.display = 'none';
      }
    });
  </script>
</body>
</html>
"""
    # Interpolate JSON structures safely
    html = html_template.replace("{graph_data_placeholder}", json.dumps(graph_data))
    html = html.replace("{highlight_ids_placeholder}", json.dumps(highlight_ids))
    html = html.replace("{all_notes_placeholder}", json.dumps(all_notes))
    
    return html

# App Layout Structure
st.title("🧠 SecondSelf — Personal AI Second Brain")
st.markdown("Your self-organizing knowledge base visualizer and intelligent conversational Q&A system.")

# Check API configurations
groq_active = get_groq_status()
if not groq_active:
    st.info("ℹ️ GROQ_API_KEY was not detected, so the app will use the built-in local classification fallback. Add a key later if you want LLM-based classification and Q&A.")

# Initialize sessions
if "highlighted_nodes" not in st.session_state:
    st.session_state.highlighted_nodes = []
if "query_answer" not in st.session_state:
    st.session_state.query_answer = None
if "query_sources" not in st.session_state:
    st.session_state.query_sources = None
if "last_query" not in st.session_state:
    st.session_state.last_query = ""

# Sidebar panel
with st.sidebar:
    st.header("Capture Ingestion")
    
    capture_option = st.selectbox("Capture Type", ["Quick Note", "Web Link", "Document Upload"])
    
    if capture_option == "Quick Note":
        note_text = st.text_area("Note Content", placeholder="Write down your thoughts here...")
        if st.button("Capture Note"):
            if note_text.strip():
                # Perform note ingestion
                capture_id = str(uuid.uuid4())
                timestamp = datetime.datetime.utcnow().isoformat() + "Z"
                title = note_text[:30] + ("..." if len(note_text) > 30 else "")
                
                output_data = {
                    "id": capture_id,
                    "timestamp": timestamp,
                    "type": "note",
                    "source": "Web UI Ingestion",
                    "title": title,
                    "content": note_text
                }
                
                os.makedirs("raw", exist_ok=True)
                with open(f"raw/capture_{capture_id}.json", "w", encoding="utf-8") as f:
                    json.dump(output_data, f, indent=2, ensure_ascii=False)
                st.success(f"Captured Quick Note: '{title}'!")
            else:
                st.error("Note cannot be empty.")
                
    elif capture_option == "Web Link":
        web_url = st.text_input("URL Link", placeholder="https://example.com/article")
        if st.button("Scrape & Capture Link"):
            if web_url.strip():
                with st.spinner("Scraping webpage..."):
                    try:
                        title, content = capture.scrape_link(web_url)
                        capture_id = str(uuid.uuid4())
                        timestamp = datetime.datetime.utcnow().isoformat() + "Z"
                        
                        output_data = {
                            "id": capture_id,
                            "timestamp": timestamp,
                            "type": "link",
                            "source": web_url,
                            "title": title,
                            "content": content
                        }
                        os.makedirs("raw", exist_ok=True)
                        with open(f"raw/capture_{capture_id}.json", "w", encoding="utf-8") as f:
                            json.dump(output_data, f, indent=2, ensure_ascii=False)
                        st.success(f"Scraped & Ingested: '{title}'!")
                    except Exception as e:
                        st.error(f"Error scraping url: {e}")
            else:
                st.error("URL cannot be empty.")
                
    elif capture_option == "Document Upload":
        uploaded_file = st.file_uploader("Choose a file", type=["txt", "md", "pdf"])
        if uploaded_file is not None:
            if st.button("Extract & Capture File"):
                capture_id = str(uuid.uuid4())
                timestamp = datetime.datetime.utcnow().isoformat() + "Z"
                filename = uploaded_file.name

                os.makedirs("raw", exist_ok=True)

                # Save the uploaded binary permanently so it can be re-read later
                safe_name = f"capture_{capture_id}_{filename}"
                saved_file_path = os.path.normpath(
                    os.path.abspath(os.path.join("raw", safe_name))
                )
                with open(saved_file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                try:
                    if filename.lower().endswith(".pdf"):
                        content = capture.read_pdf(saved_file_path)
                    else:
                        content = capture.read_text_file(saved_file_path)

                    if not content or not content.strip():
                        raise RuntimeError(
                            "No text could be extracted from the uploaded file."
                        )

                    output_data = {
                        "id": capture_id,
                        "timestamp": timestamp,
                        "type": "file",
                        "source": saved_file_path,
                        "title": filename,
                        "content": content
                    }
                    with open(f"raw/capture_{capture_id}.json", "w", encoding="utf-8") as f:
                        json.dump(output_data, f, indent=2, ensure_ascii=False)

                    st.success(f"Ingested file: '{filename}'!")

                    # Auto-trigger classification, linking, and graph rebuild
                    run_rebuild()
                    st.rerun()

                except Exception as e:
                    st.error(f"Error processing file: {e}")
                    # Clean up the saved binary if extraction failed
                    if os.path.exists(saved_file_path):
                        os.remove(saved_file_path)
                        
    st.markdown("---")
    st.header("Sync Operations")
    if st.button("Sync & Rebuild Brain"):
        if run_rebuild():
            # Force UI reload
            st.rerun()

    if st.button("Clear Brain"):
        # 1. Delete all embeddings from ChromaDB
        try:
            import chromadb
        except Exception:
            pass

        embeddings_path = PROJECT_ROOT / "data" / "embeddings.json"
        if embeddings_path.exists():
            try:
                embeddings_path.unlink()
            except Exception:
                pass

        # 2. Delete all uploaded notes and PDFs from raw/ and wiki/
        raw_dir = PROJECT_ROOT / "raw"
        if raw_dir.exists():
            for f in raw_dir.iterdir():
                if f.is_file():
                    try:
                        f.unlink()
                    except Exception:
                        pass

        wiki_dir = PROJECT_ROOT / "wiki"
        if wiki_dir.exists():
            for root, _, files in os.walk(wiki_dir):
                for file in files:
                    if file.lower().endswith(".md"):
                        try:
                            os.unlink(os.path.join(root, file))
                        except Exception:
                            pass

        # 3. Clear the knowledge graph
        graph_path = PROJECT_ROOT / "data" / "graph.json"
        if graph_path.exists():
            try:
                graph_path.unlink()
            except Exception:
                pass

        # 4. Reset the session state
        st.session_state.clear()
        st.session_state.highlighted_nodes = []
        st.session_state.query_answer = None
        st.session_state.query_sources = None
        st.session_state.last_query = ""

        # 5. Show success message
        st.success("Brain cleared successfully.")
            
    st.markdown("---")
    st.markdown("### Category Legends")
    st.markdown("🔴 **Projects** (Goal/Deadline)<br>"
                "🟢 **Areas** (Ongoing Standards)<br>"
                "🔵 **Resources** (Reference Guides)<br>"
                "⚪ **Archives** (Inactive Notes)", unsafe_allow_html=True)

# Main dashboard layout
col_graph, col_rag = st.columns([3, 2])

with col_graph:
    st.subheader("Interactive Knowledge Brain Graph")
    st.caption("Drag nodes to arrange, hover to view summaries, and click to view full content details.")
    
    # Display vis.js component
    highlighted = st.session_state.highlighted_nodes
    graph_html = generate_visjs_html(highlighted)
    components.html(graph_html, height=600)
    
    if highlighted:
        if st.button("Clear Search Highlights"):
            st.session_state.highlighted_nodes = []
            st.session_state.query_answer = None
            st.session_state.query_sources = None
            st.session_state.last_query = ""
            st.rerun()

with col_rag:
    st.subheader("Ask Your Second Brain")
    st.caption("Ask questions about your notes and documents. Answers are synthesized with references.")
    
    with st.form("query_form"):
        query_text = st.text_input("Ask a question:", value=st.session_state.last_query, placeholder="What do my notes say about running LLMs locally?")
        submit_button = st.form_submit_button("Query Brain")
        
    if submit_button:
        if query_text.strip():
            with st.spinner("Retrieving notes and generating response..."):
                answer, sources = ask.ask_question(query_text)
                st.session_state.query_answer = answer
                st.session_state.query_sources = sources
                st.session_state.last_query = query_text
                if sources:
                    st.session_state.highlighted_nodes = [src['id'] for src in sources]
                else:
                    st.session_state.highlighted_nodes = []
                st.rerun()
        else:
            st.error("Please enter a question.")

    # Render query results if present
    if st.session_state.query_answer is not None:
        st.markdown("### Answer")
        st.markdown(st.session_state.query_answer)

        if st.session_state.query_sources:
            st.markdown("### Cited Sources")
            for idx, src in enumerate(st.session_state.query_sources):
                st.info(f"**{idx+1}. [{src['category'].upper()}] {src['title']}** (Relevance: {int(src['similarity']*100)}%)")
            
    # Simple list of notes
    st.markdown("---")
    st.subheader("All Notes in Brain")
    notes = ask.scan_wiki("wiki")
    if notes:
        for note in notes:
            with st.expander(f"[{note['category'].upper()}] {note['title']}"):
                st.markdown(note['content'])
    else:
        st.write("No notes found. Capture some items and rebuild your brain database.")
