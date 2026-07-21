"""Debug Q&A to understand why 'about secondself' doesn't match PDF content."""
import re
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from ask import clean_tokens, scan_wiki, stem_word

# Show what the query tokenizes to
query = "about secondself"
query_tokens = clean_tokens(query)
print(f"Query: '{query}'")
print(f"Query tokens after cleaning: {query_tokens}")
print()

# Check "about" - is it a stop word?
print(f"'about' in STOP_WORDS: {'about' in {'how', 'do', 'i', 'what', 'a', 'an', 'the', 'is', 'my', 'of', 'for', 'as', 'to', 'in', 'on', 'at', 'by', 'with', 'about'}}")
print(f"stem_word('secondself') = '{stem_word('secondself')}'")
print()

# Scan wiki notes and check if any contain 'secondself'
notes = scan_wiki("wiki")
print(f"Total wiki notes: {len(notes)}")
print()

for note in notes:
    text = f"Title: {note['title']}\nCategory: {note['category']}\nContent: {note['content']}"
    tokens = clean_tokens(text)
    # Check if 'secondself' appears
    if 'secondself' in tokens or any('second' in t for t in tokens):
        print(f"  Note '{note['title']}' has secondself-related tokens: {[t for t in tokens if 'second' in t or t == 'secondself']}")
    
    # Check for 'secondself' in raw text
    if 'secondself' in text.lower() or 'second self' in text.lower():
        content_preview = note['content'][:200].replace('\n', ' ')
        print(f"  Note '{note['title']}' RAW text contains secondself/second self")
        print(f"    Content preview: {content_preview}...")
        # Show what tokens match query
        overlap = set(query_tokens) & set(tokens)
        print(f"    Token overlap with query: {overlap}")
        print()
