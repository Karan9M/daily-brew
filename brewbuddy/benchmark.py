"""Run Brew Buddy's paired test and prepare a manual scoring sheet."""
import argparse
import csv
import getpass
import json
import math
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path
from statistics import mean
from urllib.parse import urlsplit

import baseline
import retrieval
from provider import ProviderError, call_llm, configuration, smoke_provider

ROOT = Path(__file__).resolve().parent
VARIANTS = ("baseline", "retrieval")
FIELDS = ("question_id", "variant", "question", "expected", "answer", "good_0_or_1", "reason")


def price_flag(value):
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("rate must be a finite, nonnegative number")
    return number


def load_eval():
    questions = [q.strip() for q in (ROOT / "eval/questions.txt").read_text(encoding="utf-8").splitlines() if q.strip()]
    rubric = json.loads((ROOT / "eval/rubric.json").read_text(encoding="utf-8"))
    if len(questions) != 15 or len(set(questions)) != 15 or len(rubric) != 15:
        raise ValueError("The eval must contain exactly 15 distinct questions and 15 matching rubric rows.")
    return questions, rubric


def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run(args):
    question_list, rubric = load_eval()
    search = retrieval.Search()
    cost_rates = args.input_inr_per_million, args.output_inr_per_million
    if (cost_rates[0] is None) != (cost_rates[1] is None):
        raise ValueError("Enter both input/output prices, or omit both.")
    if args.mode == "smoke" and any(p is not None for p in cost_rates):
        raise ValueError("Offline smoke runs cannot be priced.")
    out = args.output or ROOT / "runs" / args.mode
    if out.exists():
        raise ValueError(f"{out} already exists; choose a new --output path to preserve prior results and reviews.")
    if args.mode == "live":
        if args.groq:
            os.environ["BREW_API_BASE"] = "https://api.groq.com/openai/v1"
            os.environ.setdefault("BREW_MODEL", "openai/gpt-oss-20b")
        if args.prompt_key and not os.environ.get("BREW_API_KEY"):
            if not sys.stdin.isatty():
                raise ValueError("Use --prompt-key in an interactive terminal, or set BREW_API_KEY locally.")
            os.environ["BREW_API_KEY"] = getpass.getpass("API key (hidden, this process only): ").strip()
        _, model, base = configuration()
        host = urlsplit(base).hostname
        spacing = args.min_call_spacing if args.min_call_spacing is not None else (15.0 if host == "api.groq.com" else 0.0)
        complete = call_llm
    else:
        if args.groq or args.prompt_key or args.min_call_spacing is not None:
            raise ValueError("Provider and pacing options are only for live runs.")
        model, complete, host, spacing = None, smoke_provider, None, 0.0
    last_call_started = None
    records = {v: [] for v in VARIANTS}
    answer = {"baseline": lambda q: baseline.answer(q, complete),
              "retrieval": lambda q: retrieval.answer(q, search, complete)}
    for index, question in enumerate(question_list, start=1):
        # Alternate the order so baseline doesn't always get a colder connection.
        for variant in VARIANTS if index % 2 else reversed(VARIANTS):
            if spacing and last_call_started is not None:
                sleep_for = spacing - (time.monotonic() - last_call_started)
                if sleep_for > 0:
                    time.sleep(sleep_for)
            last_call_started = time.monotonic()
            record = answer[variant](question)
            if args.mode == "live":
                print(f"Completed pair {index}/15: {variant}", file=sys.stderr, flush=True)
            record["question_id"] = index
            if args.mode == "smoke":
                record["latency_s"] = None  # A stub's timing is not model latency.
            records[variant].append(record)
    out.parent.mkdir(parents=True, exist_ok=True)
    temp = Path(tempfile.mkdtemp(prefix=".bench-", dir=out.parent))
    try:
        for variant, results in records.items():
            save_json(temp / f"results_{variant}.json", results)
        save_json(temp / "metadata.json", {"mode": args.mode, "model": model,
                  "input_inr_per_million": cost_rates[0], "output_inr_per_million": cost_rates[1],
                  "provider_host": host, "min_call_spacing_s": spacing})
        with (temp / "review.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, FIELDS)
            w.writeheader()
            for index, expected in enumerate(rubric, start=1):
                for variant in VARIANTS:
                    item = records[variant][index - 1]
                    w.writerow({"question_id": index, "variant": variant, "question": item["question"],
                                "expected": expected["expected"], "answer": item["answer"],
                                "good_0_or_1": "", "reason": ""})
        # Atomic rename publishes the run only when all 30 requests and artifacts succeeded.
        temp.rename(out)
    finally:
        if temp.exists():
            shutil.rmtree(temp)
    print(f"{args.mode.upper()}: saved 15 paired questions to {out}")


def estimate_1000(avg_input, avg_output, input_rate, output_rate):
    return (avg_input * input_rate + avg_output * output_rate) * 1000 / 1_000_000


def manual_scores(path):
    valid = {(str(i), variant) for i in range(1, 16) for variant in VARIANTS}
    labels = {}
    seen = set()
    with path.open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            pair = (row["question_id"], row["variant"])
            label = row["good_0_or_1"].strip()
            if pair not in valid or pair in seen or label not in ("", "0", "1"):
                raise ValueError("review.csv contains an invalid label or duplicate/unexpected row.")
            seen.add(pair)
            if label:
                labels[pair] = int(label)
    if seen != valid:
        raise ValueError("review.csv is missing required question/variant rows.")
    return {variant: sum(labels[(str(i), variant)] for i in range(1, 16))
            if all((str(i), variant) in labels for i in range(1, 16)) else None
            for variant in VARIANTS}


def report(args):
    out = args.output or ROOT / "runs" / args.mode
    config = json.loads((out / "metadata.json").read_text(encoding="utf-8"))
    if config["mode"] != args.mode:
        raise ValueError("Requested mode does not match this run's metadata.")
    scores = manual_scores(out / "review.csv") if args.mode == "live" else dict.fromkeys(VARIANTS)
    rates = config["input_inr_per_million"], config["output_inr_per_million"]
    lines = ["# Brew Buddy benchmark", "", f"Mode: **{args.mode.upper()}**.",
             ("Offline fixture: no real model, token usage, model latency, cost, or answer quality was measured."
              if args.mode == "smoke" else f"Model: `{config['model']}`. Both variants used the same 15 questions."),
             "", "| Version | Avg input tokens | Avg output tokens | Est. INR per 1,000 | Avg latency (s) | Good answers |",
             "|---|---:|---:|---:|---:|---:|"]
    for variant in VARIANTS:
        result = json.loads((out / f"results_{variant}.json").read_text(encoding="utf-8"))
        if len(result) != 15 or [r["question_id"] for r in result] != list(range(1, 16)):
            raise ValueError("A result file must contain all 15 paired runs in question order.")
        if args.mode == "live":
            avg_in, avg_out = (mean([r[f"{kind}_tokens"] for r in result]) for kind in ("input", "output"))
            cost = f"{estimate_1000(avg_in, avg_out, *rates):.4f}" if None not in rates else "Not priced"
            rating = f"{scores[variant]}/15" if scores[variant] is not None else "Review pending"
            lines.append(f"| {variant.title()} | {avg_in:.1f} | {avg_out:.1f} | {cost} | "
                         f"{mean(r['latency_s'] for r in result):.3f} | {rating} |")
        else:
            lines.append(f"| {variant.title()} | — | — | — | — | — |")
    lines.extend(("", "Cost formula: (avg input tokens × INR per million input tokens + avg output tokens × "
                  "INR per million output tokens) × 1,000 / 1,000,000."))
    if None not in rates:
        lines.append(f"Rates supplied for this run: INR {rates[0]} per million input, INR {rates[1]} per million output.")
    contents = "\n".join(lines) + "\n"
    (out / "report.md").write_text(contents, encoding="utf-8")
    print(contents, end="")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, handler in (("run", run), ("report", report)):
        command = commands.add_parser(name)
        command.add_argument("--mode", choices=("smoke", "live"), default="smoke")
        command.add_argument("--output", type=Path)
        command.set_defaults(handler=handler)
        if name == "run":
            command.add_argument("--groq", action="store_true", help="Use Groq, defaulting to openai/gpt-oss-20b.")
            command.add_argument("--prompt-key", action="store_true", help="Read a key invisibly in this process only.")
            command.add_argument("--min-call-spacing", type=price_flag, help="Seconds between call starts; Groq defaults to 15.")
            command.add_argument("--input-inr-per-million", type=price_flag)
            command.add_argument("--output-inr-per-million", type=price_flag)
    args = parser.parse_args(argv)
    try:
        args.handler(args)
    except (ValueError, OSError, ProviderError) as e:
        print(f"Benchmark could not complete: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
