# Shared data for Part 8 (AI in Production); copied from Part 7
All made up. Prices in GBP (a UK shop); say so on screen if a price appears. Shop "today" is 2026-12-24.
- help/ — copy of Part 6's 20 help pages (front matter id/title/updated/audience/status; returns-books-2025 archived; staff-refund-limits audience staff; known-issues has BK-1042/BK-2210 error codes, which are error codes, not orders).
- customers.json — 4 customers C001–C004 (example.com emails).
- orders.json — 7 orders BK-1001…BK-1007 (delivered, dispatched, processing, preorder; BK-1005 has a damaged-cover note; BK-1006 has two items).
- stock.json — 8 books with in_stock counts (Maps of the Sea out of stock, restock 2027-01-08).
- shop.py — reference tool functions: get_order, check_stock, search_help, issue_refund (returns a made-up confirmation only).
Add new files beside these with a new name (e.g. tools_epNN.json) and append one line here.
- Note: BK-1005 was delivered 2026-11-03, so help/damaged.md's reporting window has passed by shop 'today' (2026-12-24); if an episode replaces it, the film must address that (e.g. staff exception or refusal).
- reviews_ep18.py — Production #18: reviews() builds 2,000 made-up book reviews (seed 18; ids R0001–R2000, titles from stock.json, short texts); nothing real.
