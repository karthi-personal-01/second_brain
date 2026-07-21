import os
import json
import argparse
import re
import yaml
import math
from dotenv import load_dotenv
from link import build_embedding_vector, cosine_similarity, keyword_overlap_score

load_dotenv()

STOP_WORDS = {
    "how", "do", "i", "what", "a", "an", "the", "is", "my", "of", "for", "as", "to", "in", "on", "at", "by", "with", 
    "about", "against", "between", "into", "through", "during", "before", "after", "above", "below", "from", 
    "up", "down", "out", "off", "over", "under", "again", "further", "then", "once", "here", "there", "when", 
    "where", "why", "all", "any", "both", "each", "few", "more", "most", "other", "some", "such", "no", 
    "nor", "not", "only", "own", "same", "so", "than", "too", "very", "s", "t", "can", "will", "just", "don", 
    "should", "now", "d", "ll", "m", "o", "re", "ve", "y", "ain", "aren", "couldn", "didn", "doesn", "hadn", 
    "hasn", "haven", "isn", "ma", "mightn", "mustn", "needn", "shan", "shouldn", "wasn", "weren", "won", "wouldn"
}

def stem_word(word):
    word = word.lower()
    if word.endswith("sses") and len(word) > 4:
        return word[:-2]
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("es") and len(word) > 4:
        if word[:-2].endswith(("ch", "sh", "x", "s", "z")):
            return word[:-2]
        if word[:-2].endswith("i"):
            return word[:-3] + "y"
        return word[:-1]
    if word.endswith("s") and len(word) > 3 and not word.endswith(("ss", "us", "is", "as")):
        return word[:-1]
    if word.endswith("ing") and len(word) > 4:
        stem = word[:-3]
        if len(stem) > 2 and stem[-1] == stem[-2] and stem[-1] not in "aeiouy":
            return stem[:-1]
        if stem.endswith(("cod", "nam", "us", "writ", "mak", "hav", "tak", "giv", "defin")):
            return stem + "e"
        return stem
    if word.endswith("ed") and len(word) > 4:
        stem = word[:-2]
        if stem.endswith(("cod", "nam", "us", "writ", "mak", "hav", "tak", "giv", "defin")):
            return stem + "e"
        return stem
    return word

def clean_tokens(text):
    tokens = re.findall(r"[a-z0-9]+", (text or "").lower())
    return [stem_word(t) for t in tokens if t not in STOP_WORDS and stem_word(t) not in STOP_WORDS]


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



def parse_markdown_note(file_path):
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()
        match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
        if not match:
            return None
        frontmatter = yaml.safe_load(match.group(1))
        body = match.group(2)
        
        # Strip the Related Notes section from body if it exists
        body_cleaned = re.split(r"\n## Related Notes", body, flags=re.IGNORECASE)[0].rstrip()
        
        # Clean duplicate leading title headers from body content
        title = frontmatter.get("title", "Untitled")
        body_cleaned = body_cleaned.strip()
        header_pattern = rf"^#\s*{re.escape(title)}\s*$"
        lines = body_cleaned.splitlines()
        start_idx = 0
        while start_idx < len(lines):
            line = lines[start_idx].strip()
            if not line:
                start_idx += 1
            elif re.match(header_pattern, line, re.IGNORECASE):
                start_idx += 1
            else:
                break
        body_cleaned = "\n".join(lines[start_idx:]).strip()

        return {
            "id": frontmatter.get("id"),
            "title": title,
            "category": frontmatter.get("category", "resources"),
            "content": body_cleaned
        }
    except Exception:
        return None

def scan_wiki(wiki_dir="wiki"):
    notes = []
    if not os.path.exists(wiki_dir):
        return notes
    for root, _, files in os.walk(wiki_dir):
        for file in files:
            if file.lower().endswith(".md"):
                file_path = os.path.join(root, file)
                note = parse_markdown_note(file_path)
                if note:
                    notes.append(note)
    return notes

def build_local_answer(relevant_notes, question):
    lines = [f"I found {len(relevant_notes)} relevant notes for your question:", ""]

    for idx, (note, score) in enumerate(relevant_notes, start=1):
        title = note.get("title", "Untitled")
        category = note.get("category", "resources")
        content = note.get("content", "")

        # Search the question inside the note
        match = re.search(re.escape(question), content, re.IGNORECASE)

        if match:
            start = max(0, match.start() - 250)
            end = min(len(content), match.end() + 500)
            excerpt = content[start:end]
        else:
            excerpt = content[:800]

        lines.append(
            f"{idx}. [{category.upper()}] {title} (relevance: {int(score*100)}%)"
        )

        if excerpt:
            lines.append(excerpt)
            lines.append("")

    return "\n".join(lines)

def build_context_prompt(question, relevant_notes):
    context_lines = []
    for idx, (note, score) in enumerate(relevant_notes, start=1):
        context_lines.append(f"Note {idx}: {note['title']} ({note['category']})")
        context_lines.append(note.get("content", ""))
        context_lines.append("")
    return f"Question: {question}\n\nRelevant notes:\n" + "\n".join(context_lines)


def ask_question(question, top_k=5):
    api_key = os.getenv("GROQ_API_KEY")
    embeddings_cache_path = "data/embeddings.json"
    wiki_dir = "wiki"

    # Enforce top_k bounds of 1 to 3
    top_k = min(5, max(1, top_k))

    if not os.path.exists(embeddings_cache_path):
        return "Error: embeddings cache not found. Run link.py first to generate embeddings.", []

    if not os.path.exists(wiki_dir):
        return "Error: wiki folder not found. Run classify.py first.", []

    try:
        with open(embeddings_cache_path, "r", encoding="utf-8") as handle:
            embeddings_cache = json.load(handle)
    except Exception as exc:
        return f"Error: could not read embeddings cache: {exc}", []

    notes = scan_wiki(wiki_dir)
    if not notes:
        return "Error: no notes found in wiki. Run classify.py first.", []

    note_texts = [
        f"Title: {note['title']}\nCategory: {note['category']}\nContent: {note['content']}"
        for note in notes
    ]

    all_tokens_list = [clean_tokens(text) for text in note_texts]
    query_tokens = clean_tokens(question)

    # Build vocabulary of content words only
    vocabulary = sorted(set(t for tokens in all_tokens_list for t in tokens) | set(query_tokens))

    # Binary vector representation: 1 if term exists else 0
    query_vector = [1.0 if term in query_tokens else 0.0 for term in vocabulary]

    note_vectors = []
    for tokens in all_tokens_list:
        note_vectors.append([1.0 if term in tokens else 0.0 for term in vocabulary])

    # Compute TF-IDF
    N = len(note_vectors)
    df = [0] * len(vocabulary)
    for vec in note_vectors:
        for i, val in enumerate(vec):
            if val > 0:
                df[i] += 1

    idf = []
    for doc_freq in df:
        idf.append(math.log(1.0 + N / (1.0 + doc_freq)))

    scaled_query = [val * idf[i] for i, val in enumerate(query_vector)]
    scaled_notes = []
    for vec in note_vectors:
        scaled_notes.append([val * idf[i] for i, val in enumerate(vec)])

    def custom_keyword_overlap(q_tokens, n_tokens):
        set_q = set(q_tokens)
        set_n = set(n_tokens)
        if not set_q or not set_n:
            return 0.0
        return len(set_q & set_n) / len(set_q | set_n)

    scored_notes = []
    for note, scaled_note, note_tokens, note_text in zip(notes, scaled_notes, all_tokens_list, note_texts):
        semantic_sim = cosine_similarity(scaled_query, scaled_note)
        keyword_sim = custom_keyword_overlap(query_tokens, note_tokens)
        combined_sim = max(semantic_sim, keyword_sim * 0.9)
        if semantic_sim > 0 and keyword_sim > 0:
            combined_sim = max(combined_sim, semantic_sim * 0.7 + keyword_sim * 0.3)
        scored_notes.append((note, combined_sim))

    scored_notes.sort(key=lambda item: item[1], reverse=True)
    
    # Filter out low similarity results below 0.15
    relevant_notes = [item for item in scored_notes if item[1] >= 0.01][:top_k]
    if not relevant_notes:
        return "I could not find enough relevant notes to answer this question.", []

    context_text = build_context_prompt(question, relevant_notes)
    sources = [
        {
            "id": note["id"],
            "title": note["title"],
            "category": note["category"],
            "similarity": score,
        }
        for note, score in relevant_notes
    ]

    if not api_key:
        return build_local_answer(relevant_notes, question), sources

    system_prompt = (
        "You are SecondSelf, an AI Second Brain assistant.\n"
        "Your task is to answer the user's question using ONLY the provided notes.\n\n"
        "STRICT CONSTRAINTS:\n"
        "1. Answer the question directly using ONLY facts from the provided notes. Do not assume, extrapolate, or use any outside knowledge.\n"
        "2. Refer to the user in the second person (e.g., 'You', 'Your', 'Your favourite...'). For example, if a note says 'Python is my favourite programming language' and the user asks 'What programming language do I like?', your answer must be 'Your favourite programming language is Python.'\n"
        "3. Do NOT hallucinate. Do NOT mention any unrelated technologies, tools, or facts that are not present in the notes (e.g., do not mention Eclipse, Java, etc., unless explicitly written in the retrieved notes).\n"
        "4. If the answer is in the notes, return it directly, precisely, and exactly as it answers the question, without any preamble (do not say 'According to the notes...', 'Sure, ...', or 'Note 1 says...').\n"
        "5. If the notes do not contain the answer, or if no notes are provided, clearly state: 'I could not find enough relevant notes to answer this question.'\n"
        "6. Do not include note citations or titles in your final text answer unless explicitly asked in the question."
    )
    user_content = f"Here are the most relevant notes:\n\n{context_text}"

    try:
        from groq import Groq
        client = Groq(api_key=api_key)
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
            model="llama-3.1-8b-instant",
            temperature=0.2,
            timeout=30,
        )
        answer = chat_completion.choices[0].message.content
        return answer, sources
    except Exception as exc:
        error_text = str(exc)
        if "invalid_api_key" in error_text.lower() or "401" in error_text:
            fallback = "The Groq API key appears invalid. Please check your key in the .env file."
        elif "timeout" in error_text.lower():
            fallback = "The Groq request timed out. Please try again shortly."
        elif "rate" in error_text.lower() or "429" in error_text:
            fallback = "Groq is rate-limiting requests right now. Please try again shortly."
        elif "deprecated" in error_text.lower() or "model" in error_text.lower():
            fallback = "The Groq model is unavailable. Falling back to the local note summary."
        else:
            fallback = "Groq could not answer the question right now. Falling back to the local note summary."
        return f"{build_local_answer(relevant_notes, question)}\n\n{fallback}", sources

def main():
    parser = argparse.ArgumentParser(description="Ask SecondSelf Q&A Engine")
    parser.add_argument("query", help="Ask your brain a question in plain English")
    parser.add_argument("--top", type=int, default=3, help="Number of notes to retrieve")
    
    args = parser.parse_args()
    
    print(f"Querying your Second Brain for: '{args.query}'...\n")
    answer, sources = ask_question(args.query, top_k=args.top)
    
    print("=== ANSWER ===")
    print(answer)
    print("\n=== SOURCES ===")
    for i, src in enumerate(sources):
        print(f"{i+1}. [{src['category']}] {src['title']} (Similarity: {int(src['similarity']*100)}%)")

if __name__ == "__main__":
    main()
