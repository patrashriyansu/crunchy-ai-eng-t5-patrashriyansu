# Model card

## Intended use

The reference model helps people locate Python standard-library API documentation. It returns short excerpts from a curated set of public docstrings.

## Out of scope

The application does not execute code, inspect private files, or provide security or medical advice. It cannot answer questions beyond its small reference collection.

## Data and limitations

The corpus contains selected Python 3.14 standard-library docstrings under the Python Software Foundation license. It does not represent every version or every API. The model uses word and bigram similarity, so paraphrases and ambiguous names can retrieve the wrong entry.

## Evaluation

The automated suite checks three reference queries, injection refusal, unknown queries, length limits, rate limits, and 100 concurrent requests. The budget is 1,000 ms p95 for local model calls under eight workers. See the cost report for the measured environment.

## Failure modes and harm

A plausible but irrelevant excerpt can mislead a developer and introduce bugs. The source identifier helps users verify the result against the official documentation. Pattern-based injection checks are incomplete. The model returns stored text and never executes the question. The rate limiter uses the client IP and is process-local, so shared networks and multiple instances affect fairness.
