Shared data for Part 6 (Retrieval and RAG). Do not edit; add new files beside these and append a line here.
- help/*.md: 20 made-up Bookshop Helper help-centre pages, each with front matter (id, title, updated, audience,
  optional status). Facts match the Part 5 policy. Traps on purpose:
  - returns-books-2025 is an archived old policy (14 days, customer pays postage) that contradicts returns-books
    (30 days, free label): for freshness, metadata filters and "answered from last year's page".
  - staff-refund-limits has audience: staff: for access control (must never reach customers).
  - known-issues holds exact codes BK-1042 / BK-2210: keyword search finds them, embeddings may not.
- questions.jsonl: 12 customer questions with the gold page id(s), for recall@k / MRR.
- terms-of-sale.md: a long (~1,000-word) made-up "Terms of sale" page with front matter and 16 "## " sections, facts matching the help pages, plus terms-only rules (signed/personalised copies, lost gift cards, one discount per order); for chunking (RAG #6).
- delivery-prices.pdf: a made-up one-page delivery price sheet (GBP; UK, Europe, Rest of world; prices match delivery-cost and delivery-express) whose table was drawn column by column, with a running header and footer; built by code/ep13/make_inputs.py, for PDF parsing (RAG #13).
- track-order.html: a made-up "Track your order" help page wrapped in clutter (cookie banner, nav, "Popular questions" aside, footer, scripts), for HTML cleaning with BeautifulSoup (RAG #13).
- replies_ep15.json: RAG #15 hand-written examples for q03 (four example replies C/A/B/D, example claim verdicts against the top-2 retrieved pages, example generated questions) for faithfulness and answer relevance.
- extractions_ep18.json: hand-written EXAMPLE entity/relation extractions (name, type, description; source, target, description) for the 18 public, current help pages; for Graph RAG (RAG #18). examples_ep18.json: hand-written EXAMPLE community summaries, partial answers with example helpfulness scores and replies for the same episode. No model wrote either.
