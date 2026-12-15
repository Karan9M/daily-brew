import contextlib
import csv
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import baseline
import benchmark
import provider
import retrieval


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.index = retrieval.Search()

    def test_knowledge_base_and_evaluation_contract(self):
        self.assertEqual(len(self.index.docs), 18)
        self.assertEqual(set(self.index.by_id), {f"kb-{i:03}" for i in range(1, 19)})
        qs, rubric = benchmark.load_eval()
        for question, expected in zip(qs, rubric, strict=True):
            with self.subTest(question=question):
                ids = [doc["id"] for doc in self.index.search(question)]
                self.assertLessEqual(len(ids), 3)
                if expected["required_kb"]:
                    self.assertIn(expected["required_kb"], ids)
        self.assertEqual(self.index.search("Who won the IPL?"), [])

    def test_policy_and_hinglish_context(self):
        self.assertEqual(self.index.search("Pregnancy caffeine with medication?")[0]["id"], "kb-003")
        self.assertEqual(self.index.search("My coffee order never arrived")[0]["id"], "kb-004")
        self.assertEqual(self.index.search("Cold brew khulne ke baad kitne din chalega?")[0]["id"], "kb-001")

    def test_only_context_changes_when_provider_is_shared(self):
        captures = []

        def capture(system, user):
            captures.append((system, user))
            return "fake-test-answer", 123, 5

        question = "What is your cold brew caffeine content?"
        base = baseline.answer(question, capture)
        new = retrieval.answer(question, self.index, capture)
        self.assertEqual(base["input_tokens"], 123)
        self.assertEqual(new["output_tokens"], 5)
        self.assertIn("kb-018", captures[0][0])
        self.assertIn("kb-005", captures[1][0])
        self.assertLess(len(captures[1][0]), len(captures[0][0]))
        self.assertEqual(captures[0][1], captures[1][1])
        self.assertEqual(captures[0][0].split("KNOWLEDGE BASE:")[0],
                         captures[1][0].split("KNOWLEDGE BASE:")[0])


class BenchmarkTests(unittest.TestCase):
    def test_offline_cli_artifacts_with_no_secrets_and_no_metrics(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {}, clear=True):
            out = str(Path(temp) / "smoke")
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(benchmark.main(["run", "--output", out]), 0)
                self.assertEqual(benchmark.main(["report", "--output", out]), 0)
                self.assertEqual(benchmark.main(["run", "--output", out]), 1)
            root = Path(out)
            self.assertIn("no real model", (root / "report.md").read_text())
            for name in benchmark.VARIANTS:
                rows = json.loads((root / f"results_{name}.json").read_text())
                self.assertEqual(len(rows), 15)
                self.assertIsNone(rows[0]["latency_s"])
                self.assertIsNone(rows[0]["input_tokens"])
                self.assertIsNone(rows[0]["output_tokens"])
            with (root / "review.csv").open() as file:
                review = list(csv.DictReader(file))
            self.assertEqual(len(review), 30)
            self.assertEqual(benchmark.manual_scores(root / "review.csv"),
                             {"baseline": None, "retrieval": None})
            for row in review:
                row["good_0_or_1"] = "1" if row["variant"] == "baseline" else "0"
            with (root / "review.csv").open("w", newline="") as file:
                writer = csv.DictWriter(file, benchmark.FIELDS)
                writer.writeheader()
                writer.writerows(review)
            self.assertEqual(benchmark.manual_scores(root / "review.csv"),
                             {"baseline": 15, "retrieval": 0})

    def test_live_requires_credentials(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {}, clear=True):
            out = Path(temp) / "never-created"
            err = io.StringIO()
            with contextlib.redirect_stderr(err):
                self.assertEqual(benchmark.main(["run", "--mode", "live", "--output", str(out)]), 1)
            self.assertIn("require BREW_API_KEY", err.getvalue())
            self.assertFalse(out.exists())

    def test_cost_equation(self):
        self.assertAlmostEqual(benchmark.estimate_1000(200, 50, 30, 100), 11)

    def test_insecure_provider_is_rejected(self):
        env = {"BREW_API_KEY": "not-a-secret", "BREW_MODEL": "sample", "BREW_API_BASE": "http://localhost/v1"}
        with patch.dict(os.environ, env, clear=True), self.assertRaises(provider.ProviderError):
            provider.configuration()


if __name__ == "__main__":
    unittest.main()
