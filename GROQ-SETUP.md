# Run the benchmark with Groq

This uses only fictional Daily Brew knowledge-base entries and test questions. Your key stays in the local benchmark process. Do not send your API key, .env file, or a screenshot that contains it.

1. Create a key at https://console.groq.com/keys. Check that the account offers GPT-OSS 20B and that you are comfortable with your account's quota/billing settings.
2. Open PowerShell (or a regular terminal) in the extracted project folder and run:

   ```sh
   python brewbuddy/benchmark.py run --mode live --groq --prompt-key
   ```

   Paste the key into the **terminal prompt**; it is not echoed. The comparison makes 30 calls. Groq calls are spaced at least 15 seconds apart by default; budget roughly 8 minutes. This wait is excluded from the measured request latency. If you hit a rate limit, wait for it to reset and lower the request rate using a larger `--min-call-spacing` (e.g. 25).
3. To price the comparison in rupees, add both `--input-inr-per-million` and `--output-inr-per-million` to the run command, with actual numeric rates. For the rates see https://console.groq.com/docs/models. Use one documented USD-to-INR assumption for both rates; the estimate isn't an invoice.
4. Score all 30 rows in `brewbuddy/runs/live/review.csv` and run `python brewbuddy/benchmark.py report --mode live`. Share the report or review CSV if you want feedback, never your key. Use `--output` with a new folder on both commands if you want to preserve multiple runs.
