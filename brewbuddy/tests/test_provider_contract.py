"""Exercise the live HTTP/response/benchmark plumbing without making paid calls."""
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
import benchmark  # noqa: E402
import provider  # noqa: E402


class ProviderContractTest(unittest.TestCase):
    def test_complete_benchmark_with_stubbed_http(self):
        calls = []

        class StubOpener:
            def open(self, request, timeout):
                self_test.assertEqual(request.full_url, "https://example.test/v1/chat/completions")
                payload = json.loads(request.data)
                calls.append(payload)
                return io.BytesIO(json.dumps({
                    "choices": [{"message": {"content": "HTTP fixture only"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 100, "completion_tokens": 10},
                }).encode())

        self_test = self
        with tempfile.TemporaryDirectory() as tmp, \
             patch.dict(os.environ, {"BREW_API_KEY": "unit-test-only", "BREW_MODEL": "fixture-model",
                                     "BREW_API_BASE": "https://example.test/v1"}), \
             patch.object(provider, "build_opener", return_value=StubOpener()):
            dest = str(Path(tmp) / "fixture")
            self.assertEqual(benchmark.main(["run", "--mode", "live", "--output", dest,
                            "--input-inr-per-million", "100", "--output-inr-per-million", "400"]), 0)
            self.assertEqual(len(calls), 30)
            self.assertTrue(all(c["model"] == "fixture-model" for c in calls))
            self.assertGreater(len(calls[0]["messages"][0]["content"]), len(calls[1]["messages"][0]["content"]))
            with (Path(dest) / "review.csv").open(newline="", encoding="utf-8") as source:
                self.assertEqual(len(list(csv.DictReader(source))), 30)
            self.assertEqual(benchmark.main(["report", "--mode", "live", "--output", dest]), 0)
            report = (Path(dest) / "report.md").read_text(encoding="utf-8")
            self.assertIn("14.0000", report)
            self.assertIn("Review pending", report)

    def test_groq_uses_hidden_key_and_spaces_live_calls(self):
        calls = []
        class StubOpener:
            def open(self, request, timeout):
                calls.append((request.full_url, json.loads(request.data)))
                return io.BytesIO(json.dumps({
                    "choices": [{"message": {"content": "Fixture"}, "finish_reason": "stop"}],
                    "usage": {"prompt_tokens": 123, "completion_tokens": 17},
                }).encode())

        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {}, clear=True), \
             patch.object(benchmark.sys.stdin, "isatty", return_value=True), \
             patch.object(benchmark.getpass, "getpass", return_value="unit-test-only") as hidden_input, \
             patch.object(benchmark.time, "monotonic", return_value=42), \
             patch.object(benchmark.time, "sleep") as wait, \
             patch.object(provider, "build_opener", return_value=StubOpener()):
            dest = Path(tmp) / "fixture"
            self.assertEqual(benchmark.main(["run", "--mode", "live", "--groq", "--prompt-key",
                                           "--output", str(dest)]), 0)
            hidden_input.assert_called_once()
            self.assertEqual(len(calls), 30)
            self.assertEqual(wait.call_count, 29)
            self.assertTrue(all(c.args == (15.0,) for c in wait.call_args_list))
            for url, body in calls:
                self.assertEqual(url, "https://api.groq.com/openai/v1/chat/completions")
                self.assertEqual(body["model"], "openai/gpt-oss-20b")
                self.assertEqual(body["reasoning_effort"], "low")
            self.assertNotIn("unit-test-only", (dest / "metadata.json").read_text(encoding="utf-8"))
