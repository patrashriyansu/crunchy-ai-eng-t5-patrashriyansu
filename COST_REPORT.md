# Cost and latency

The model runs in the application process. It makes no paid API calls, so the marginal API cost is USD 0 per query and USD 0 per user. Hosting costs depend on the selected deployment plan. Input is limited to 500 characters and 200 word or punctuation tokens. Output is limited to 70 words.

Run `python benchmark.py` to measure 100 queries with eight concurrent workers. The resulting `benchmark.json` records the observed p50 and p95 latency. Cold start and network latency are outside this local measurement.
