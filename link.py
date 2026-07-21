import os
import sys
import json
import re
import hashlib
import yaml
import numpy as np
from collections import Counter

_VOCAB_HASH_KEY = "__vocab_hash__"


def build_embedding_vector(text, vocabulary=None):
    """Create a lightweight bag-of-words embedding from text."""
    tokens = re.findall(r"[a-z0-9]+", (text or "").lower())
    if not tokens:
        return []

    if vocabulary is None:
        vocabulary = sorted(set(tokens))

    counts = Counter(tokens)
    return [float(counts.get(term, 0)) for term in vocabulary]


def cosine_similarity(v1, v2):
    v1 = np.array(v1, dtype=float).reshape(-1)
    v2 = np.array(v2, dtype=float).reshape(-1)
    if v1.shape != v2.shape:
        raise ValueError(
            f"Embedding dimension mismatch: {v1.shape[0]} vs {v2.shape[0]}. "
            "Re-run link.py to rebuild embeddings with a consistent vocabulary."
        )

    norm1 = np.linalg.norm(v1)
    norm2 = np.linalg.norm(v2)
    if norm1 == 0 or norm2 == 0:
        return 0.0
    return float(np.dot(v1, v2) / (norm1 * norm2))


def _vocab_fingerprint(vocabulary: list) -> str:
    """Return a short SHA-256 hex digest of the sorted vocabulary list."""
    raw = json.dumps(sorted(vocabulary), separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()[:16]


def keyword_overlap_score(text_a, text_b):
    tokens_a = set(re.findall(r"[a-z0-9]+", (text_a or "").lower()))
    tokens_b = set(re.findall(r"[a-z0-9]+", (text_b or "").lower()))
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)

def parse_markdown_note(file_path):
    """Parse frontmatter and raw content of a markdown note."""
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
            "file_path": file_path,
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

def scan_wiki(wiki_dir="wiki"):
    """Find and parse all markdown notes in wiki/."""
    notes = []
    if not os.path.exists(wiki_dir):
        return notes
        
    for root, _, files in os.walk(wiki_dir):
        for file in files:
            if file.lower().endswith(".md"):
                file_path = os.path.join(root, file)
                note = parse_markdown_note(file_path)
                if note and note["id"]:
                    notes.append(note)
    return notes

def load_embeddings(cache_path="data/embeddings.json", vocab_hash=None):
    """
    Load the embeddings cache.

    If *vocab_hash* is supplied and does not match the hash stored in the
    cache file, the cache is treated as fully stale and an empty dict is
    returned.  This is the primary guard against dimension mismatches:
    whenever the corpus vocabulary changes size, all old vectors are
    discarded and regenerated.
    """
    if not os.path.exists(cache_path):
        return {}
    try:
        with open(cache_path, "r", encoding="utf-8") as f:
            raw = json.load(f)
    except Exception as e:
        print(f"Error reading embeddings cache: {e}", file=sys.stderr)
        return {}

    if not isinstance(raw, dict):
        return {}

    # Validate vocabulary fingerprint.
    stored_hash = raw.get(_VOCAB_HASH_KEY)
    if vocab_hash is not None and stored_hash != vocab_hash:
        print(
            f"Vocabulary changed (stored={stored_hash!r}, current={vocab_hash!r}). "
            "Discarding stale embeddings — all notes will be re-embedded."
        )
        return {}

    # Strip the metadata sentinel before returning.
    return {k: v for k, v in raw.items() if k != _VOCAB_HASH_KEY}


def save_embeddings(embeddings, cache_path="data/embeddings.json", vocab_hash=None):
    """
    Persist the embeddings cache, optionally writing the vocabulary fingerprint.
    """
    os.makedirs(os.path.dirname(cache_path), exist_ok=True)
    payload = dict(embeddings)
    if vocab_hash is not None:
        payload[_VOCAB_HASH_KEY] = vocab_hash
    try:
        with open(cache_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving embeddings cache: {e}", file=sys.stderr)

def main():
    wiki_dir = "wiki"
    embeddings_cache_path = "data/embeddings.json"
    similarity_threshold = 0.65

    notes = scan_wiki(wiki_dir)
    if not notes:
        print("No notes found in wiki/. Run classify.py first.")
        return

    print(f"Found {len(notes)} notes in wiki/.")

    # Build a single shared vocabulary from all note text (title + summary + body).
    # Every note's embedding uses exactly this vocabulary, guaranteeing consistent
    # vector lengths across all runs.
    combined_text = "\n".join(
        f"Title: {note['title']}\nSummary: {note['summary']}\nContent: {note['body']}"
        for note in notes
    )
    vocabulary = sorted(set(re.findall(r"[a-z0-9]+", combined_text.lower())))

    # Compute vocabulary fingerprint for this run.
    vocab_hash = _vocab_fingerprint(vocabulary)
    print(f"Vocabulary size: {len(vocabulary)} tokens (fingerprint: {vocab_hash}).")

    # Load cache — automatically invalidated if the vocabulary changed.
    embeddings_cache = load_embeddings(embeddings_cache_path, vocab_hash=vocab_hash)

    # Identify notes that still need (re-)embedding.
    missing_ids = [
        note["id"] for note in notes
        if note["id"] not in embeddings_cache
    ]

    if missing_ids:
        print(f"Generating embeddings for {len(missing_ids)} note(s)...")
        for note in notes:
            if note["id"] not in missing_ids:
                continue
            note_id = note["id"]
            print(f"  Embedding: '{note['title']}'")
            text_to_embed = (
                f"Title: {note['title']}\n"
                f"Summary: {note['summary']}\n"
                f"Content: {note['body']}"
            )
            embeddings_cache[note_id] = build_embedding_vector(
                text_to_embed, vocabulary=vocabulary
            )
        save_embeddings(embeddings_cache, embeddings_cache_path, vocab_hash=vocab_hash)
        print("Embeddings saved.")
    else:
        print("All embeddings are up to date.")
        
    # Calculate relationships (adjacency list)
    relationships = {note["id"]: [] for note in notes}
    
    for i in range(len(notes)):
        for j in range(i + 1, len(notes)):
            note_a = notes[i]
            note_b = notes[j]
            
            emb_a = embeddings_cache.get(note_a["id"])
            emb_b = embeddings_cache.get(note_b["id"])
            
            if emb_a and emb_b:
                sim = cosine_similarity(emb_a, emb_b)
                if sim >= similarity_threshold:
                    relationships[note_a["id"]].append((note_b["id"], note_b["title"], sim))
                    relationships[note_b["id"]].append((note_a["id"], note_a["title"], sim))
                    
    # Update markdown files with related links
    print("\nUpdating notes with related links...")
    id_to_note = {note["id"]: note for note in notes}
    
    for note_id, related_list in relationships.items():
        note = id_to_note[note_id]
        file_path = note["file_path"]
        body = note["body"]
        
        # Clean existing Related Notes section if it exists
        # Look for ## Related Notes and everything following it
        body_cleaned = re.split(r"\n## Related Notes", body, flags=re.IGNORECASE)[0].rstrip()
        
        if related_list:
            related_section = "\n\n## Related Notes\n"
            # Sort by similarity descending
            related_list.sort(key=lambda x: x[2], reverse=True)
            for rel_id, rel_title, score in related_list:
                related_section += f"- [[{rel_id}]] - {rel_title} (Similarity: {int(score * 100)}%)\n"
        else:
            related_section = ""
            
        new_content = body_cleaned + related_section
        
        # Rewrite the note with updated relations
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write("---\n")
                yaml.safe_dump(note["frontmatter"], f, default_flow_style=False, sort_keys=False)
                f.write("---\n\n")
                f.write(f"# {note['title']}\n\n")
                f.write(new_content.strip() + "\n")
            print(f"Updated links for: '{note['title']}' (Found {len(related_list)} relations)")
        except Exception as e:
            print(f"Error updating links for {file_path}: {e}", file=sys.stderr)
            
    print("\nSelf-organization and linking phase complete.")

if __name__ == "__main__":
    main()
