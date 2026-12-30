---
title: Python dictionaries
topic: python
updated: 2026-03-04
---
## Get with a default
d.get("key", 0) returns 0 when the key is missing, instead of failing.

## KeyError
d["key"] raises KeyError when the key is not in the dictionary. Check with "key" in d, or use get().

## Looping over items
for name, score in d.items() gives each key and its value together.
