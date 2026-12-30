---
title: Python errors
topic: python
updated: 2026-03-10
---
## try and except
Code that may fail goes under try; except ValueError: runs only if that error happens.

## Raising your own
raise ValueError("price must be positive") stops the function with a clear message.

## Reading a traceback
Read the last line first: it names the error type and message. The lines above show which calls led there, most recent call last.
