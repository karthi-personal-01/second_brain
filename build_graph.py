import os
import sys
import json
import re
import yaml

def parse_markdown_note(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
            
        # Parse YAML frontmatter
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
        if not match:
            return None
            
        frontmatter_text = match.group(1)
        body_content = match.group(2)
        
        frontmatter = yaml.safe_load(frontmatter_text)
        title = frontmatter.get("title", "Untitled")
        
        # Clean duplicate leading title headers from body content
        body_content = body_content.strip()
        header_pattern = rf"^#\s*{re.escape(title)}\s*$"
        lines = body_content.splitlines()
        start_idx = 0
        while start_idx < len(lines):
            line = lines[start_idx].strip()
            if not line:
                start_idx += 1
            elif re.match(header_pattern, line, re.IGNORECASE):
                start_idx += 1
            else:
                break
        body_content = "\n".join(lines[start_idx:]).strip()

        return {
            "frontmatter": frontmatter,
            "body": body_content,
            "id": frontmatter.get("id"),
            "title": title,
            "category": frontmatter.get("category", "resources"),
            "tags": frontmatter.get("tags", []),
            "summary": frontmatter.get("summary", "")
        }
    except Exception as e:
        print(f"Error parsing {file_path}: {e}", file=sys.stderr)
        return None

def main():
    wiki_dir = "wiki"
    output_path = "data/graph.json"
    
    if not os.path.exists(wiki_dir):
        print(f"Wiki directory '{wiki_dir}' does not exist. Run classify.py first.")
        return
        
    nodes = []
    edges = []
    
    # Store ID to titles for validation and debugging
    existing_ids = set()
    
    # First pass: gather all nodes
    parsed_notes = []
    for root, _, files in os.walk(wiki_dir):
        for file in files:
            if file.lower().endswith(".md"):
                file_path = os.path.join(root, file)
                note = parse_markdown_note(file_path)
                if note and note["id"]:
                    parsed_notes.append(note)
                    existing_ids.add(note["id"])
                    
    # Compile nodes list
    for note in parsed_notes:
        nodes.append({
            "id": note["id"],
            "label": note["title"],
            "category": note["category"],
            "summary": note["summary"],
            "tags": note["tags"]
        })
        
    # Second pass: gather edges (links)
    seen_edges = set() # Avoid duplicates: e.g. a->b and b->a
    
    for note in parsed_notes:
        source_id = note["id"]
        body = note["body"]
        
        # Regex search for links like [[uuid]]
        # UUID pattern: 8-4-4-4-12 hex chars
        link_pattern = r"\[\[([a-fA-F0-9-]{36})\]\]"
        links = re.findall(link_pattern, body)
        
        for target_id in links:
            # Check if target node actually exists in our brain
            if target_id in existing_ids and target_id != source_id:
                # Store edge in alphabetical order of IDs to prevent duplicates
                edge_key = tuple(sorted([source_id, target_id]))
                if edge_key not in seen_edges:
                    seen_edges.add(edge_key)
                    edges.append({
                        "id": f"edge_{source_id[:8]}_{target_id[:8]}",
                        "from": source_id,
                        "to": target_id
                    })
                    
    graph_data = {
        "nodes": nodes,
        "edges": edges
    }
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    try:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(graph_data, f, indent=2, ensure_ascii=False)
        print(f"Successfully compiled graph!")
        print(f"Nodes (Notes): {len(nodes)}")
        print(f"Edges (Links): {len(edges)}")
        print(f"Saved to: {output_path}")
    except Exception as e:
        print(f"Error saving graph JSON: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
