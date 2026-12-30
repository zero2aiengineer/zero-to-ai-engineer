# Problem and users (Capstone 1: support assistant)

All data is made up and small: a made-up UK bookshop and its 20 help pages in `../shared/help/`.

## Problem
Customers ask the same questions in chat all day (returns, delivery, gift cards, error codes).
The answers are already in the help centre, but people do not find them, and staff retype them.

## Users
- Customers in the website chat: want a short, correct answer and a link to the page.
- Support staff: want fewer repeat questions and a clean hand-off when the helper cannot answer.

## The job
Answer a customer's question from the public, current help pages only, cite the page id,
and hand off to a person ("I can't answer that from our help pages") when the pages do not say.

## Out of scope (hand off, never guess)
- Anything not in the help pages (other products, recommendations, weather).
- Account actions: order status, refunds, cancellations (need tools and an access check, Part 7 and Part 11).
- Staff-only pages (`audience: staff`) and archived pages (`status: archived`): never shown to customers.

## Success
See `metrics.yaml` (targets), `evalset.jsonl` (30 questions), `risks.yaml`, `budget.md`.
