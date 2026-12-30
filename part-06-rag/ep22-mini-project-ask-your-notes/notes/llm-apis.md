---
title: Calling an LLM API
topic: course
updated: 2026-07-15
---
## A messages request
Send a model ID, max_tokens and a list of messages; the reply comes back as content blocks.

## Model IDs
Read the model ID from an environment variable and pick a current one from the provider's models page.

## Retries and backoff
When a call fails with a rate limit or a server error, wait and try again, doubling the wait each time, with a little random jitter.
