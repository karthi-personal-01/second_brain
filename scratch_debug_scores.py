"""Debug the actual similarity scoring for 'about secondself'."""
import re
import sys
import os
import math
sys.path.insert(0, os.path.dirname(__file__))

from ask import clean_tokens, scan_wiki
from link import cosine_similarity

question = "about secondself"
query_tokens = clean_tokens(question)
print(f"Query tokens: {query_tokens}")

notes = scan_wiki("wiki")
note_texts = [
    f"Title: {note['title']}\nCategory: {note['category']}\nContent: {note['content']}"
    for note in notes
]

all_tokens_list = [clean_tokens(text) for text in note_texts]

# Build vocabulary
vocabulary = sorted(set(t for tokens in all_tokens_list for t in tokens) | set(query_tokens))
print(f"Vocabulary size: {len(vocabulary)}")

# Check if 'secondself' is in vocabulary
print(f"'secondself' in vocabulary: {'secondself' in vocabulary}")
idx = vocabulary.index('secondself') if 'secondself' in vocabulary else -1
print(f"'secondself' index in vocabulary: {idx}")

# Build query vector
query_vector = [1.0 if term in query_tokens else 0.0 for term in vocabulary]
print(f"Query vector non-zero count: {sum(1 for v in query_vector if v > 0)}")

# Build note vectors
note_vectors = []
for tokens in all_tokens_list:
    note_vectors.append([1.0 if term in tokens else 0.0 for term in vocabulary])

# TF-IDF
N = len(note_vectors)
df = [0] * len(vocabulary)
for vec in note_vectors:
    for i, val in enumerate(vec):
        if val > 0:
            df[i] += 1

idf = [math.log(1.0 + N / (1.0 + doc_freq)) for doc_freq in df]

# Check IDF for 'secondself'
if idx >= 0:
    print(f"'secondself' document frequency: {df[idx]} out of {N} notes")
    print(f"'secondself' IDF: {idf[idx]}")

scaled_query = [val * idf[i] for i, val in enumerate(query_vector)]
scaled_notes = [[val * idf[i] for i, val in enumerate(vec)] for vec in note_vectors]

def custom_keyword_overlap(q_tokens, n_tokens):
    set_q = set(q_tokens)
    set_n = set(n_tokens)
    if not set_q or not set_n:
        return 0.0
    return len(set_q & set_n) / len(set_q | set_n)

# Score all notes
scored = []
for note, scaled_note, note_tokens in zip(notes, scaled_notes, all_tokens_list):
    semantic_sim = cosine_similarity(scaled_query, scaled_note)
    keyword_sim = custom_keyword_overlap(query_tokens, note_tokens)
    combined_sim = max(semantic_sim, keyword_sim * 0.9)
    if semantic_sim > 0 and keyword_sim > 0:
        combined_sim = max(combined_sim, semantic_sim * 0.7 + keyword_sim * 0.3)
    scored.append((note['title'], combined_sim, semantic_sim, keyword_sim, len(note_tokens)))

scored.sort(key=lambda x: x[1], reverse=True)
print(f"\nTop 10 scored notes:")
for title, combined, semantic, keyword, n_tokens in scored[:10]:
    print(f"  {title:<45} combined={combined:.4f}  semantic={semantic:.4f}  keyword={keyword:.4f}  tokens={n_tokens}")

print(f"\nThreshold is 0.15. Notes above threshold: {sum(1 for _, c, _, _, _ in scored if c >= 0.15)}")
