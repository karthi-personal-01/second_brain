"""Audit raw captures to find duplicates and understand the data."""
import json
import os

raw_dir = "raw"
files = [f for f in os.listdir(raw_dir) if f.endswith(".json")]

print(f"Total capture JSON files: {len(files)}\n")
print(f"{'File':<58} | {'Title':<35} | {'Timestamp':<28} | Size")
print("-" * 155)

results = []
for f in sorted(files):
    path = os.path.join(raw_dir, f)
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    results.append({
        "file": f,
        "title": data.get("title", "?"),
        "ts": data.get("timestamp", "?"),
        "sz": os.path.getsize(path),
        "id": data.get("id", "?"),
        "content_len": len(data.get("content", ""))
    })

for r in sorted(results, key=lambda x: (x["title"], x["ts"])):
    print(f'{r["file"]:<58} | {r["title"]:<35} | {r["ts"]:<28} | {r["sz"]:>6}  content_len={r["content_len"]}')

# Find duplicates by title
from collections import Counter
title_counts = Counter(r["title"] for r in results)
print("\n\n=== DUPLICATE TITLES ===")
for title, count in title_counts.most_common():
    if count > 1:
        print(f"  '{title}' appears {count} times")
        for r in results:
            if r["title"] == title:
                print(f"    -> {r['file']}  (id={r['id']}, ts={r['ts']})")

# Show wiki/projects ProblemStatement files
print("\n=== Wiki Projects PDF Notes ===")
wiki_projects = "wiki/projects"
if os.path.exists(wiki_projects):
    for f in sorted(os.listdir(wiki_projects)):
        if "problem" in f.lower() or "ps-" in f.lower():
            print(f"  {f}")
