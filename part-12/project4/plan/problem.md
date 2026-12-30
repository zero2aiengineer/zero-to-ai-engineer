# Small model replaces large: the problem

All data is made up and small: Bookshop Helper, a made-up UK bookshop's help desk, and its message router
(labels: orders, returns, delivery, stock, account, other; `code/shared/messages.jsonl`, 600 made-up messages).

## Today
Every customer message is sent to a large hosted model with `plan/system_prompt.txt` (label definitions and
six examples). It replies `{"label": "..."}` and the message goes to that queue. It works. In this course the
large model is a local stub with hand-written example replies (`plan/teacher_mistakes.yaml`): no real model.

## Why change it
- **Cost**: one paid call per message, about 319 input tokens each (estimate), every day (results/baseline.json).
- **Latency**: every message waits for a network round trip and a large model, for a six-way choice.
- **Privacy**: every customer message, with names, order ids and sometimes addresses, leaves the shop.
- **Dependence on a provider**: an outage, a price change or a retired model ID stops or changes routing.

## The plan
Distil: use the large model's labels (the teacher) to train a small local model (the student) that runs on
the shop's own CPU server. When the student is unsure, fall back to the large model.

## What must not get worse
- Routing accuracy, on the held-out test set and on the hand-written hard set (within two messages of the large model).
- Every message gets a route: one of the six labels, or the human queue. Nothing dropped, nothing invented.
- Messages the student is unsure about still get the large model's answer (fallback).

## Out of scope (version 1)
- Writing replies to customers: only routing changes.
- Retiring the large model: it stays as the fallback.
