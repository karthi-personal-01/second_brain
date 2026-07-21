import os
import sys
import unittest
import tempfile

# Add current workspace to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import capture
import link
import build_graph
import ask

class TestSecondSelfPipelines(unittest.TestCase):
    
    def test_clean_text(self):
        dirty_text = "  Hello   World!   \n\n  New   Line  "
        cleaned = capture.clean_text(dirty_text)
        self.assertIn("Hello\nWorld!\nNew\nLine", cleaned.replace(" ", ""))

    def test_cosine_similarity(self):
        v1 = [1.0, 0.0, 0.0]
        v2 = [1.0, 0.0, 0.0]
        v3 = [0.0, 1.0, 0.0]
        
        self.assertAlmostEqual(link.cosine_similarity(v1, v2), 1.0)
        self.assertAlmostEqual(link.cosine_similarity(v1, v3), 0.0)

    def test_sanitize_filename(self):
        from classify import sanitize_filename
        self.assertEqual(sanitize_filename("Hello World 123!"), "hello-world-123")
        self.assertEqual(sanitize_filename("--Testing--Filename--"), "testing-filename")

    def test_parse_markdown_note(self):
        # Create a temp file simulating a wiki note
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False, mode="w", encoding="utf-8") as temp_file:
            temp_file.write("""---
id: test-uuid-12345
title: Test Note Title
category: resources
tags: [test, py]
summary: Brief test description.
captured_at: 2026-07-08T22:22:22Z
---

# Test Note Title

This is a test note content.
## Related Notes
- [[other-uuid]]
""")
            temp_path = temp_file.name
            
        try:
            parsed = link.parse_markdown_note(temp_path)
            self.assertIsNotNone(parsed)
            self.assertEqual(parsed["id"], "test-uuid-12345")
            self.assertEqual(parsed["title"], "Test Note Title")
            self.assertEqual(parsed["category"], "resources")
            self.assertEqual(parsed["tags"], ["test", "py"])
            self.assertIn("This is a test note content.", parsed["body"])
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_parse_markdown_note_deduplicates_headers(self):
        # Create a temp file simulating a wiki note with duplicated headers
        with tempfile.NamedTemporaryFile(suffix=".md", delete=False, mode="w", encoding="utf-8") as temp_file:
            temp_file.write("""---
id: test-uuid-999
title: ProblemStatement.pdf
category: projects
tags: [test]
summary: Test duplicate headers.
captured_at: 2026-07-08T22:22:22Z
---

# ProblemStatement.pdf

# ProblemStatement.pdf

# ProblemStatement.pdf

Actual clean content of the note starts here.
""")
            temp_path = temp_file.name
            
        try:
            parsed = link.parse_markdown_note(temp_path)
            self.assertIsNotNone(parsed)
            self.assertEqual(parsed["body"].strip(), "Actual clean content of the note starts here.")
        finally:
            if os.path.exists(temp_path):
                os.remove(temp_path)

    def test_local_embedding_fallback(self):
        vocabulary = {"python": 0, "machine": 1, "learning": 2, "tutorial": 3}
        vec_a = link.build_embedding_vector("python machine learning tutorial", vocabulary)
        vec_b = link.build_embedding_vector("python tutorial for machine learning", vocabulary)
        self.assertEqual(len(vec_a), len(vocabulary))
        self.assertGreater(link.cosine_similarity(vec_a, vec_b), 0.5)

    def test_branch_naming_question_returns_relevant_note(self):
        answer, sources = ask.ask_question("How do I name git branches?", top_k=3)
        self.assertTrue(answer)
        self.assertTrue(sources, "Expected at least one relevant source for branch naming")
        self.assertIn("branch", answer.lower())

if __name__ == "__main__":
    unittest.main()
