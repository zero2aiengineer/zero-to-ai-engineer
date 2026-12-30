---
title: Tokens and context windows
topic: course
updated: 2026-06-10
---
## What a token is
A token is a piece of text the model reads: a word, part of a word or a symbol.

## Context window
The context window is the most tokens a model can take in one request. A prompt longer than that is refused with an error.

## Counting tokens
Each model has its own tokenizer, so count tokens with that model's tool before you send a long prompt.
