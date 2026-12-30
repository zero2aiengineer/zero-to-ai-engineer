# Research agent: problem and users

All data is made up and small: a made-up UK bookshop (prices in GBP), 24 titles in 8 genres, 4 made-up
suppliers, daily sales and returns from 2026-09-01 to 2026-12-23, 16 supplier invoices, 18 public help pages.
The shop's "today" is 2026-12-24, so "last month" means November 2026.

## Users
- **The buyer** (main user): decides what to reorder and chases suppliers about damaged stock.
- **The shop manager**: asks the same kind of question before the monthly supplier review.

## The job
Answer multi-step questions about sales, returns, stock, supplier invoices and help pages, using the
shop's own files through tools. Every number in an answer must come from a tool result in that run.
When the data cannot answer, say "I can't answer that from the shop's data". Example tasks:
- Which of our top 3 genres by units sold last month had the most damaged-book returns, and what do our
  supplier invoices say about replacements?
- In children's books last month, which title had the highest return rate, and how many copies are in stock?
- How many damaged returns last month were reported more than 14 days after delivery?
- Reorder 20 copies of Bread Every Day. (The agent may only *draft* it; a person says yes or no.)

## Why an agent, not a fixed script
A fixed script (the baseline, `research/baseline.py`) runs the same steps for each question type. It breaks
when the wording changes or a question needs a step nobody wrote. An agent picks its own next tool call
from the results so far. The price: more cost, more ways to fail, so it needs budgets, stop rules and traces.

## Out of scope (version 1)
- Sending anything outside the shop: `email_supplier` is planned but not built; a person sends emails.
- Customer data: no tool reads customers or orders with names. The buyer does not need them.
- Forecasts ("what will sales be next March?"): declined, not guessed.
- Changing stock or prices. The only write is a *draft* reorder, and it needs a person's yes.
