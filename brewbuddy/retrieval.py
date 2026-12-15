"""Small-KB lexical retrieval with a few auditable Hinglish search synonyms."""

import json
import math
import re
import time
from collections import Counter
from pathlib import Path

from baseline import SYSTEM_PROMPT
from provider import call_llm

ROOT = Path(__file__).resolve().parent
ALIASES = {
    "kitne": "how many",
    "kitna": "how much",
    "kitni": "how much",
    "din": "days",
    "chalega": "last storage",
    "chalegi": "last storage",
    "khulne": "opened storage",
    "kholne": "opened storage",
    "kaise": "how",
    "banaye": "brew brewing",
    "banau": "brew brewing",
    "banaun": "brew brewing",
    "ghar": "home",
    "aaya": "arrived",
    "nahi": "not",
    "kab": "when",
    "pahunchega": "arrived delivery",
    "thanda": "cold",
    "farak": "difference",
    "garam": "hot",
    "bottle": "bottle",
}
STOP = set(
    "a an the this that it my your and or of in on to for from is are be been after how many much at too i me we you they do did does if what which can could would should with when please hi post".split()
)
MEDICAL = re.compile(
    r"pregnan\w*|breastfeed\w*|heart|medicin\w*|medicat\w*|doctor|arrhythmia|cardiac|garbh|dawa",
    re.I,
)
ORDER_STATUS = re.compile(
    r"\b(track\w*|arriv\w*|status|late|delay\w*|missing|where)\b|not delivered|nahi aaya|nahi mila",
    re.I,
)


def words(text):
    return [
        w
        for t in re.findall(r"[^\W_]+", text.casefold(), flags=re.UNICODE)
        for w in ALIASES.get(t, t).split()
        if w not in STOP
    ]


class Search:
    def __init__(self, root=ROOT / "kb"):
        self.docs = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in sorted(root.glob("*.json"))
        ]
        if not self.docs:
            raise ValueError("Knowledge base is empty.")
        self.terms = [
            Counter(
                words(
                    d["topic"] + " " + d["text"] + " " + " ".join(d.get("keywords", []))
                )
            )
            for d in self.docs
        ]
        self.length = [sum(terms.values()) for terms in self.terms]
        self.average = sum(self.length) / len(self.docs)
        self.df = Counter(term for terms in self.terms for term in terms)
        self.by_id = {d["id"]: d for d in self.docs}

    def search(self, question, k=3):
        pinned = []
        if MEDICAL.search(question):
            pinned.append(self.by_id["kb-003"])
        if re.search(
            r"\b(order|package|parcel|shipment|courier)\b", question, re.I
        ) and ORDER_STATUS.search(question):
            pinned.append(self.by_id["kb-004"])
        terms = set(words(question))

        def score(index):
            tf = self.terms[index]
            normalization = 1.5 * (0.25 + 0.75 * self.length[index] / self.average)
            return sum(
                math.log(1 + (len(self.docs) - self.df[t] + 0.5) / (self.df[t] + 0.5))
                * tf[t]
                * 2.5
                / (tf[t] + normalization)
                for t in sorted(terms)
                if tf[t]
            )

        order = sorted(
            range(len(self.docs)), key=lambda i: (-score(i), self.docs[i]["id"])
        )
        hits = [
            self.docs[i] for i in order if score(i) > 0 and self.docs[i] not in pinned
        ]
        return (pinned + hits)[:k]


def answer(question, search, complete=call_llm):
    start = time.perf_counter()
    selected = search.search(question)
    # Use only the retrieved KB documents; do not invent missing context.
    kb = "\n".join(json.dumps(d, ensure_ascii=False) for d in selected)
    guidance = (
        "\nFor product storage, include all relevant limits from the KB, "
        "including temperature and time after opening when given. "
        "For medical questions, use the KB's doctor referral and do not "
        "offer store support for medical guidance."
    )
    text, tok_in, tok_out = complete(SYSTEM_PROMPT.format(kb=kb) + guidance, question)
    return {
        "question": question,
        "answer": text,
        "input_tokens": tok_in,
        "output_tokens": tok_out,
        "latency_s": round(time.perf_counter() - start, 4),
        "retrieved_ids": [doc["id"] for doc in selected],
    }
