import os
import sys
import json
import re
import yaml
from dotenv import load_dotenv

load_dotenv()


def load_environment_file():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.exists(env_path):
        return

    for raw_line in open(env_path, "r", encoding="utf-8").read().splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_environment_file()


def get_groq_client():
    """Create a Groq client using the configured environment variable."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        return None

    try:
        from groq import Groq
        return Groq(api_key=api_key)
    except Exception as exc:
        print(f"Warning: could not initialize Groq client: {exc}", file=sys.stderr)
        return None

def check_already_classified(capture_id, wiki_dir="wiki"):
    """Check if the capture ID already exists in any markdown files in the wiki directory."""
    if not os.path.exists(wiki_dir):
        return False
    
    # Recursively scan md files
    for root, _, files in os.walk(wiki_dir):
        for file in files:
            if file.lower().endswith(".md"):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                        # Simple regex to check for id in yaml frontmatter
                        match = re.search(r"^id:\s*([a-fA-F0-9-]+)", content, re.MULTILINE)
                        if match and match.group(1) == capture_id:
                            return True
                except Exception:
                    pass
    return False

def sanitize_filename(name):
    """Convert name to lowercase and replace non-alphanumeric characters with hyphens."""
    name = name.lower()
    name = re.sub(r"[^a-z0-9]+", "-", name)
    name = re.sub(r"-+", "-", name)
    return name.strip("-")

def classify_capture_local(capture_data):
    """Local fallback classification without LLM - uses keyword analysis."""
    title = capture_data.get("title", "Untitled Note")
    content = capture_data.get("content", "")
    capture_type = capture_data.get("type", "note")
    
    # Keywords for different categories
    project_keywords = ["project", "build", "goal", "deadline", "task", "sprint", "todo", "complete", "finish", "launch"]
    area_keywords = ["area", "standard", "responsibility", "skill", "learn", "practice", "maintain", "improve", "fitness", "finance"]
    resource_keywords = ["tutorial", "guide", "reference", "howto", "tip", "best practice", "pattern", "framework", "library", "tool", "api"]
    archive_keywords = ["archive", "old", "deprecated", "legacy", "outdated", "finished", "complete", "done", "closed"]
    
    combined_text = (title + " " + content).lower()
    
    # Count matches
    project_count = sum(combined_text.count(kw) for kw in project_keywords)
    area_count = sum(combined_text.count(kw) for kw in area_keywords)
    resource_count = sum(combined_text.count(kw) for kw in resource_keywords)
    archive_count = sum(combined_text.count(kw) for kw in archive_keywords)
    
    # Determine category
    counts = {"projects": project_count, "areas": area_count, "resources": resource_count, "archives": archive_count}
    category = max(counts, key=counts.get) if max(counts.values()) > 0 else "resources"
    
    # Extract tags from keywords and title words
    words = re.findall(r'\b[a-z]{3,}\b', combined_text)
    tag_freq = {}
    for word in words:
        if len(word) > 3 and word not in ["the", "and", "for", "with", "from", "that", "this", "are", "have", "been"]:
            tag_freq[word] = tag_freq.get(word, 0) + 1
    tags = sorted(tag_freq, key=tag_freq.get, reverse=True)[:5]
    
    # Create summary from title and first 100 chars of content
    summary = title[:100] if len(title) > 10 else (title + " - " + content[:80])[:100]
    
    # Use content as clean_content
    clean_content = f"""## Overview

{content}
"""
    return {
        "category": category,
        "tags": tags,
        "summary": summary,
        "clean_content": clean_content
    }


def classify_capture(client, capture_data):
    """Classify a capture using LLM if available, otherwise use local classification."""
    title = capture_data.get("title", "Untitled Note")
    content = capture_data.get("content", "")
    capture_type = capture_data.get("type", "note")
    source = capture_data.get("source", "")
    
    # Try API-based classification if client is available
    if client:
        prompt = f"""
Analyze the following raw capture:
Type: {capture_type}
Source: {source}
Title: {title}

Content:
{content[:6000]}

Your task is to classify this content and output structured JSON.
Categorize the item into one of the four categories of the PARA framework:
1. 'projects': Active goals or commitments with specific deadlines (e.g. build a website, finish a course).
2. 'areas': Ongoing activities or responsibilities with standards to maintain over time, but no fixed end date (e.g. personal finance, fitness, programming skills, parenting).
3. 'resources': General reference materials, articles, tutorials, tools, or notes of general interest.
4. 'archives': Completed projects, outdated notes, or items that are no longer active.

Provide a list of 2-5 relevant tags, a clear one-line summary, and a cleaned up Markdown body for the note.
The markdown body should be nicely formatted (use headings, lists, or code blocks where appropriate to make it readable).

Respond ONLY with a valid JSON object matching this schema:
{{
  "category": "projects" | "areas" | "resources" | "archives",
  "tags": ["tag1", "tag2"],
  "summary": "one-line summary of the content",
  "clean_content": "Cleaned up markdown body representation of the content"
}}
"""
        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional knowledge organization AI. You specialize in the PARA methodology and structured categorization. You only output valid JSON.",
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model="llama-3.3-70b-versatile",
                response_format={"type": "json_object"},
                temperature=0.1
            )
            
            response_text = chat_completion.choices[0].message.content
            return json.loads(response_text)
        except Exception as e:
            print(f"Warning: Groq API failed: {e}. Using local classification instead.", file=sys.stderr)
    
    # Fall back to local classification
    return classify_capture_local(capture_data)

def process_single_capture(client, file_path, wiki_dir="wiki"):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            capture_data = json.load(f)
    except Exception as e:
        print(f"Error reading capture file {file_path}: {e}", file=sys.stderr)
        return False
        
    capture_id = capture_data.get("id")
    title = capture_data.get("title", "Untitled Note")
    timestamp = capture_data.get("timestamp")
    
    if not capture_id:
        print(f"Capture in {file_path} is missing an ID. Skipping.", file=sys.stderr)
        return False
        
    if check_already_classified(capture_id, wiki_dir):
        print(f"Capture {capture_id} already exists in {wiki_dir}. Skipping.")
        return True
        
    print(f"Classifying: '{title}' (ID: {capture_id}) ...")
    classification = classify_capture(client, capture_data)
    
    if not classification:
        print(f"Failed to classify capture {capture_id}", file=sys.stderr)
        return False
        
    category = classification.get("category", "resources").lower()
    if category not in ["projects", "areas", "resources", "archives"]:
        category = "resources"
        
    tags = classification.get("tags", [])
    summary = classification.get("summary", "")
    clean_content = classification.get("clean_content", "")
    
    # Normalize title for filename
    safe_title = sanitize_filename(title)
    if not safe_title:
        safe_title = f"note-{capture_id[:8]}"
        
    dest_dir = os.path.join(wiki_dir, category)
    os.makedirs(dest_dir, exist_ok=True)
    
    dest_path = os.path.join(dest_dir, f"{safe_title}.md")
    
    # If file exists, append uuid snippet to name to avoid overwrite
    if os.path.exists(dest_path):
        dest_path = os.path.join(dest_dir, f"{safe_title}-{capture_id[:8]}.md")
        
    # Write yaml frontmatter & clean markdown
    frontmatter = {
        "id": capture_id,
        "title": title,
        "category": category,
        "tags": tags,
        "summary": summary,
        "captured_at": timestamp
    }
    
    try:
        with open(dest_path, "w", encoding="utf-8") as f:
            f.write("---\n")
            yaml.safe_dump(frontmatter, f, default_flow_style=False, sort_keys=False)
            f.write("---\n\n")
            f.write(f"# {title}\n\n")
            f.write(clean_content)
            f.write("\n")
        print(f"Successfully filed under: {dest_path}")
        return True
    except Exception as e:
        print(f"Error saving processed note: {e}", file=sys.stderr)
        return False

def main():
    client = get_groq_client()
    if client is None:
        print("Note: GROQ_API_KEY not set or Groq unavailable. Using local classification fallback.")
    
    raw_dir = "raw"
    wiki_dir = "wiki"
    
    if not os.path.exists(raw_dir):
        print(f"Raw directory '{raw_dir}' does not exist. Run capture.py first.")
        sys.exit(1)
        
    captures = [os.path.join(raw_dir, f) for f in os.listdir(raw_dir) if f.lower().endswith(".json")]
    
    if not captures:
        print("No raw capture files found in raw/ directory.")
        return
        
    print(f"Found {len(captures)} raw capture(s) to process.")
    success_count = 0
    for file_path in captures:
        if process_single_capture(client, file_path, wiki_dir):
            success_count += 1
            
    print(f"\nProcessing complete: {success_count}/{len(captures)} files successfully processed.")

if __name__ == "__main__":
    main()
