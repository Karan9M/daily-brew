"""Gutbasket starter: send the complete KB for every question."""
import glob
import json
import time
from pathlib import Path

from provider import call_llm

ROOT = Path(__file__).resolve().parent
SYSTEM_PROMPT = """You are Brew Buddy, the friendly assistant for Daily Brew coffee.
Answer ONLY using the knowledge base below. If the answer is not in it, say you
are not sure and offer to connect the customer to the support team.
Never give medical advice.

KNOWLEDGE BASE:
{kb}
"""


def load_kb():
    return "".join(Path(path).read_text(encoding="utf-8") + "\n"
                   for path in sorted(glob.glob(str(ROOT / "kb" / "*.json"))))


def answer(question, complete=call_llm):
    start = time.perf_counter()
    kb = load_kb()
    text, tok_in, tok_out = complete(SYSTEM_PROMPT.format(kb=kb), question)
    return {"question": question, "answer": text, "input_tokens": tok_in,
            "output_tokens": tok_out, "latency_s": round(time.perf_counter() - start, 4)}


if __name__ == "__main__":
    questions = [line.strip() for line in (ROOT / "eval/questions.txt").read_text(encoding="utf-8").splitlines()
                 if line.strip()]
    results = [answer(q) for q in questions]
    (ROOT / "results_baseline.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n",
                                               encoding="utf-8")
    print("done:", len(results), "questions")
