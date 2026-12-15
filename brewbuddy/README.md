# Brew Buddy evaluation

Run these commands from the repository root (Python 3.10+, no dependencies):

```sh
python brewbuddy/benchmark.py run --mode smoke
python brewbuddy/benchmark.py report --mode smoke
python -m unittest discover -s brewbuddy/tests -v
```

The smoke transport never calls an LLM. Its report deliberately leaves answer quality,
cost, token and latency values blank. Compared with the supplied baseline, the retrieval
variant sends the same prompt template and provider/model but adds only up to three KB
entries. Keyword matching uses BM25 scoring over a small in-memory index with a compact,
inspectable Hinglish synonym map. Health-safety and order-status policies get first place
when the corresponding query pattern matches. Missing retrieval context stays empty;
neither implementation is allowed to answer outside the KB. Retrieval hits are not
proof of correct answers.

For a live run, set `BREW_API_KEY`, `BREW_MODEL` and optionally `BREW_API_BASE`
(default `https://api.openai.com/v1`) in the shell. A compatible provider needs the
OpenAI Chat Completions equivalent of messages, response content and actual
prompt/completion token counts. No LLM credentials are needed for tests. If using a
pricing sheet quoted in a currency other than INR, convert both of its per-million token
rates to INR with one documented exchange rate before passing the two separate price flags.

```sh
python brewbuddy/benchmark.py run --mode live
# Edit brewbuddy/runs/live/review.csv: enter 0 or 1 and a reason for each paired answer.
python brewbuddy/benchmark.py report --mode live
```

You can provide `--input-inr-per-million` and `--output-inr-per-million` with the actual
chosen model's numeric rates on the run command. Without rates the live table says
“Not priced.” A numeric quality score is not shown until all 15 answers for its
variant have labels. The score should reflect only whether the answer meets the
prewritten `eval/expected.md` requirement without inventing facts. Latency is
wall-clock time per question (prompt preparation and network included, excluding
one-time index startup). Smoke runs do not measure model latency. Use `--output`
on both commands to keep multiple runs side by side; existing runs are not overwritten.

If the API charge limit is a concern, calculate an upper bound against 30 calls
(15 × 2), with at most 240 requested completion tokens per call (768 for Groq GPT-OSS), before you run it.
No API calls occur without explicitly selecting live mode. The standalone
`python brewbuddy/baseline.py` command preserves the original baseline entry point
and requires the same live configuration.

The current retrieval rules and fixed 15-question rubric are designed together,
so coverage on that set is only a sanity check, not evidence of generalization.
With a week, add a held-out set with more Hinglish paraphrases and escalation
cases and compare retrieval against the same baseline on that separate set.
